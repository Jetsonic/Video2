from fastapi import FastAPI, WebSocket, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import json
import uuid
from pathlib import Path
from typing import Dict

from config import OUTPUT_DIR, ASSETS_DIR
from models import GenerateRequest, JobStatus, Stage, Job, Script, Scene
from comfy_client import ComfyUIClient
from script_generator import ScriptGenerator
from tts_engine import TTSEngine
from video_editor import VideoEditor

app = FastAPI(title="AI Video Generator")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
jobs: Dict[str, Job] = {}
active_connections: Dict[str, list] = {}

# Clients
comfy = ComfyUIClient()
script_gen = ScriptGenerator()
tts = TTSEngine()
video_editor = VideoEditor()


@app.on_event("shutdown")
async def shutdown():
    await comfy.close()
    await script_gen.close()


async def broadcast_status(job_id: str, stage: Stage, progress: int, message: str, data: dict = None):
    """Send WebSocket update to all connected clients for this job"""
    status = JobStatus(
        job_id=job_id,
        stage=stage,
        progress=progress,
        message=message,
        data=data or {}
    )

    if job_id in active_connections:
        for ws in active_connections[job_id]:
            try:
                await ws.send_json(status.model_dump())
            except:
                pass


async def process_job(job: Job):
    """Main pipeline orchestration"""
    job_id = job.job_id

    try:
        # Step 1: Generate script
        await broadcast_status(job_id, Stage.SCRIPT_GEN, 10, "Generating script...")
        script = await script_gen.generate_script(job.prompt, job.style)

        if not script:
            await broadcast_status(job_id, Stage.ERROR, 0, "Failed to generate script")
            return

        job.script = script
        await broadcast_status(job_id, Stage.SCRIPT_GEN, 20, f"Script generated: {script.title}")

        # Step 2: Generate images and audio for each scene
        scenes_data = []
        for i, scene in enumerate(script.scenes):
            progress_base = 20 + (i / len(script.scenes)) * 60

            # Generate image
            await broadcast_status(
                job_id, Stage.SCENE_IMAGE, int(progress_base),
                f"Generating scene {i+1}/{len(script.scenes)} image..."
            )

            image_path = await comfy.generate_image(
                positive_prompt=scene.visual_prompt,
                negative_prompt=scene.negative_prompt,
                scene_id=i
            )

            if not image_path:
                await broadcast_status(job_id, Stage.ERROR, 0, f"Failed to generate image for scene {i+1}")
                return

            scene.image_path = image_path

            # Generate audio
            await broadcast_status(
                job_id, Stage.SCENE_AUDIO, int(progress_base + 2),
                f"Generating scene {i+1}/{len(script.scenes)} audio..."
            )

            audio_path = await tts.generate_audio(scene.narration, job.voice, i)
            if not audio_path:
                await broadcast_status(job_id, Stage.ERROR, 0, f"Failed to generate audio for scene {i+1}")
                return

            scene.audio_path = audio_path

            # Free GPU memory before next iteration
            await comfy.free_memory()

            scenes_data.append({
                "image": image_path,
                "audio": audio_path,
                "duration": scene.duration_sec
            })

        # Step 3: Stitch video
        await broadcast_status(job_id, Stage.ASSEMBLING, 85, "Assembling video...")

        # Get background music (optional)
        music_path = _get_music_for_style(job.style)

        mp4_path = await video_editor.stitch_video(scenes_data, music_path, job_id)
        if not mp4_path:
            await broadcast_status(job_id, Stage.ERROR, 0, "Failed to stitch video")
            return

        job.mp4_path = mp4_path

        # Step 4: Create GIF
        await broadcast_status(job_id, Stage.ASSEMBLING, 95, "Creating GIF preview...")
        gif_path = await video_editor.create_gif(mp4_path, duration=30, job_id=job_id)
        job.gif_path = gif_path

        # Done
        await broadcast_status(
            job_id, Stage.DONE, 100,
            "Video generation complete!",
            {
                "mp4_url": f"/outputs/{Path(mp4_path).name}",
                "gif_url": f"/outputs/{Path(gif_path).name}" if gif_path else None,
                "title": script.title
            }
        )

    except Exception as e:
        print(f"Job processing error: {e}")
        await broadcast_status(job_id, Stage.ERROR, 0, f"Error: {str(e)}")
        job.error = str(e)


def _get_music_for_style(style):
    """Return path to background music for style"""
    music_map = {
        "cinematic": "cinematic.mp3",
        "documentary": "documentary.mp3",
        "animation": "upbeat.mp3",
        "dark": "dark.mp3",
        "upbeat": "upbeat.mp3"
    }
    music_file = music_map.get(style, "cinematic.mp3")
    music_path = ASSETS_DIR / "music" / music_file

    return str(music_path) if music_path.exists() else None


@app.get("/api/voices")
async def get_voices():
    """List available Bark voices"""
    return {"voices": tts.get_voices()}


@app.get("/api/music")
async def get_music():
    """List available music styles"""
    return {"styles": ["cinematic", "documentary", "animation", "dark", "upbeat"]}


@app.post("/api/generate")
async def generate_video(req: GenerateRequest):
    """Start video generation job"""
    job = Job(
        prompt=req.prompt,
        style=req.style,
        voice=req.voice
    )
    jobs[job.job_id] = job

    # Start async job
    asyncio.create_task(process_job(job))

    return {"job_id": job.job_id}


@app.websocket("/ws/{job_id}")
async def websocket_endpoint(websocket: WebSocket, job_id: str):
    """WebSocket for real-time progress"""
    await websocket.accept()

    if job_id not in active_connections:
        active_connections[job_id] = []
    active_connections[job_id].append(websocket)

    try:
        while True:
            # Keep connection alive, receive heartbeat
            await websocket.receive_text()
    except:
        pass
    finally:
        active_connections[job_id].remove(websocket)
        if not active_connections[job_id]:
            del active_connections[job_id]


@app.get("/api/job/{job_id}")
async def get_job_status(job_id: str):
    """REST fallback for job status"""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")

    job = jobs[job_id]
    return {
        "job_id": job.job_id,
        "stage": job.current_stage,
        "progress": job.progress,
        "message": job.status_message,
        "mp4_url": f"/outputs/{Path(job.mp4_path).name}" if job.mp4_path else None,
        "gif_url": f"/outputs/{Path(job.gif_path).name}" if job.gif_path else None,
        "error": job.error
    }


@app.get("/outputs/{filename}")
async def serve_output(filename: str):
    """Serve output files (videos, GIFs, images)"""
    filepath = OUTPUT_DIR / filename

    # Security: only serve from outputs dir
    if not filepath.resolve().is_relative_to(OUTPUT_DIR.resolve()):
        raise HTTPException(status_code=403, detail="Access denied")

    if not filepath.exists():
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(str(filepath))


@app.get("/")
async def root():
    return {"status": "AI Video Generator API running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
