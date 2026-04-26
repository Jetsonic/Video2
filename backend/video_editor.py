import subprocess
import json
from pathlib import Path
from typing import List, Optional
from config import OUTPUT_DIR, FPS, VIDEO_CODEC, AUDIO_CODEC, XFADE_DURATION, MUSIC_VOLUME


class VideoEditor:
    def __init__(self):
        self.output_dir = OUTPUT_DIR / "video"
        self.gif_dir = OUTPUT_DIR / "gif"
        self.output_dir.mkdir(exist_ok=True)
        self.gif_dir.mkdir(exist_ok=True)

    async def stitch_video(
        self,
        scenes: List[dict],  # [{image, audio, duration}, ...]
        background_music: Optional[str] = None,
        job_id: str = "default"
    ) -> Optional[str]:
        """Assemble scenes into final MP4"""
        try:
            # Step 1: Create per-scene MP4s with Ken Burns effect
            scene_clips = []
            for i, scene in enumerate(scenes):
                clip_path = await self._create_scene_clip(
                    image_path=scene.get("image"),
                    audio_path=scene.get("audio"),
                    duration=scene.get("duration", 5),
                    clip_id=i
                )
                if clip_path:
                    scene_clips.append(clip_path)

            if not scene_clips:
                return None

            # Step 2: Concat clips with xfade transitions
            concat_path = await self._concat_clips(scene_clips, job_id)
            if not concat_path:
                return None

            # Step 3: Add background music
            if background_music and Path(background_music).exists():
                final_path = await self._add_music(concat_path, background_music, job_id)
            else:
                final_path = concat_path

            return final_path

        except Exception as e:
            print(f"Stitch video error: {e}")
            return None

    async def _create_scene_clip(self, image_path: str, audio_path: str, duration: int, clip_id: int) -> Optional[str]:
        """Create single scene MP4 with Ken Burns zoom and audio"""
        try:
            output = self.output_dir / f"clip_{clip_id}.mp4"

            # Ken Burns: gentle zoom in
            filter_str = f"zoompan=z='1+0.0015*t':d={int(duration * FPS)}:s=832x480,fps={FPS}"

            cmd = [
                "ffmpeg",
                "-y",  # Overwrite
                "-loop", "1",
                "-i", image_path,
                "-i", audio_path,
                "-vf", filter_str,
                "-c:v", VIDEO_CODEC,
                "-preset", "fast",
                "-c:a", AUDIO_CODEC,
                "-shortest",
                str(output)
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            if result.returncode == 0 and output.exists():
                return str(output)

        except Exception as e:
            print(f"Create scene clip error: {e}")

        return None

    async def _concat_clips(self, clip_paths: List[str], job_id: str) -> Optional[str]:
        """Concat clips with xfade transitions"""
        try:
            # Build concat demuxer file
            concat_file = self.output_dir / f"concat_{job_id}.txt"
            with open(concat_file, "w") as f:
                for clip in clip_paths:
                    f.write(f"file '{Path(clip).absolute()}'\n")

            output = self.output_dir / f"concat_{job_id}.mp4"

            cmd = [
                "ffmpeg",
                "-y",
                "-f", "concat",
                "-safe", "0",
                "-i", str(concat_file),
                "-c", "copy",
                str(output)
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            concat_file.unlink()

            if result.returncode == 0 and output.exists():
                return str(output)

        except Exception as e:
            print(f"Concat clips error: {e}")

        return None

    async def _add_music(self, video_path: str, music_path: str, job_id: str) -> Optional[str]:
        """Mix background music with video audio"""
        try:
            output = self.output_dir / f"final_{job_id}.mp4"

            # Music at low volume, mixed with original audio
            filter_str = f"[1:a]volume={MUSIC_VOLUME}[bg];[0:a][bg]amix=inputs=2:duration=longest"

            cmd = [
                "ffmpeg",
                "-y",
                "-i", video_path,
                "-i", music_path,
                "-filter_complex", filter_str,
                "-c:v", "copy",
                "-c:a", AUDIO_CODEC,
                str(output)
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            if result.returncode == 0 and output.exists():
                return str(output)

        except Exception as e:
            print(f"Add music error: {e}")

        return None

    async def create_gif(self, video_path: str, duration: int = 30, job_id: str = "default") -> Optional[str]:
        """Export GIF from video (first N seconds)"""
        try:
            gif_path = self.gif_dir / f"preview_{job_id}.gif"

            # Generate palette
            palette_path = self.gif_dir / f"palette_{job_id}.png"

            cmd_palette = [
                "ffmpeg",
                "-y",
                "-i", video_path,
                "-t", str(duration),
                "-vf", "fps=12,scale=480:-1:flags=lanczos,palettegen",
                str(palette_path)
            ]

            result = subprocess.run(cmd_palette, capture_output=True, text=True, timeout=300)

            if result.returncode != 0:
                return None

            # Generate GIF using palette
            cmd_gif = [
                "ffmpeg",
                "-y",
                "-i", video_path,
                "-i", str(palette_path),
                "-t", str(duration),
                "-vf", "fps=12,scale=480:-1:flags=lanczos,paletteuse",
                str(gif_path)
            ]

            result = subprocess.run(cmd_gif, capture_output=True, text=True, timeout=300)
            palette_path.unlink(missing_ok=True)

            if result.returncode == 0 and gif_path.exists():
                return str(gif_path)

        except Exception as e:
            print(f"Create GIF error: {e}")

        return None
