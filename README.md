# AI Video Generator

Generate AI videos with script generation, image synthesis, voice narration, and automatic video assembly. Fully local inference using ComfyUI, Ollama, and Bark TTS.

## Prerequisites

- **ComfyUI** running on `http://127.0.0.1:8188`
- **Ollama** with deepseek-r1:8b model on `http://localhost:11434`
- **Python 3.10+**
- **Node.js 16+**
- **FFmpeg** installed and in PATH
- **CUDA GPU** (24GB+ recommended)

## Setup

### Backend

```bash
cd backend
pip install -r requirements.txt
```

### Frontend

```bash
cd frontend
npm install
```

## Running

### Terminal 1: Backend API

```bash
cd backend
python app.py
```

Backend runs on `http://localhost:8000`

### Terminal 2: Frontend

```bash
cd frontend
npm run dev
```

Frontend runs on `http://localhost:5173`

## Usage

1. Open `http://localhost:5173` in browser
2. Enter topic/prompt for video
3. Select style (cinematic, documentary, animation, dark, upbeat)
4. Pick voice
5. Click "Generate Video"
6. Watch real-time progress
7. Download MP4 + GIF when done

## Architecture

### Backend (`/backend`)

- **app.py** - FastAPI app with WebSocket progress stream
- **comfy_client.py** - ComfyUI API wrapper for image generation
- **script_generator.py** - Ollama integration for script creation
- **tts_engine.py** - Bark TTS for voice narration
- **video_editor.py** - FFmpeg wrapper for video assembly
- **models.py** - Pydantic data models
- **config.py** - Configuration & paths

### Frontend (`/frontend`)

- **App.jsx** - Main orchestrator
- **components/** - UI components (PromptInput, VoiceSelector, ProgressPanel, VideoOutput)
- **hooks/** - useWebSocket for real-time updates
- **api.js** - API client functions

### Outputs

- `/outputs/images/` - Generated scene images
- `/outputs/audio/` - Generated voice audio
- `/outputs/video/` - Final MP4 videos
- `/outputs/gif/` - Preview GIFs

## Pipeline

1. **Script Generation** - Ollama (deepseek-r1:8b) → JSON structured script (5-8 scenes)
2. **Image Generation** - ComfyUI (SDXL) → scene images
3. **Voice Generation** - Bark TTS → narration audio per scene
4. **Video Assembly** - FFmpeg → Ken Burns zoom effect, xfade transitions, background music mix
5. **GIF Export** - FFmpeg → preview GIF (first 30s)

## Configuration

Edit `backend/config.py` for:

- ComfyUI/Ollama URLs
- Model names (SDXL, deepseek-r1:8b)
- Image resolution (default 832x480)
- Generation steps/CFG (SDXL params)
- Output directories
- Music volume, fade duration, etc.

## Features

- ✅ Local-only inference (no cloud APIs)
- ✅ Real-time WebSocket progress updates
- ✅ Multiple video styles
- ✅ User-selectable voices (Bark)
- ✅ Automatic background music mixing
- ✅ Ken Burns zoom effect on static images
- ✅ Scene xfade transitions
- ✅ MP4 + GIF output
- ⏳ Scene regeneration UI
- ⏳ Subtitle generation (SRT)
- ⏳ Multi-language support
- ⏳ GPU memory monitoring

## GPU Memory

Tested on 24GB VRAM:

- SDXL image gen: ~12GB
- Bark TTS: ~2GB
- Sequential processing prevents OOM

Memory is freed between generation stages.

## Troubleshooting

- **"ComfyUI not responding"** - Ensure ComfyUI is running on port 8188
- **"Ollama not responding"** - Ensure Ollama is running with deepseek-r1:8b pulled
- **"CUDA out of memory"** - Reduce `SDXL_STEPS` in config.py or process fewer scenes
- **FFmpeg not found** - Install FFmpeg and add to PATH
- **No voice options** - Bark model may not be cached; first generation is slower

## Performance

- Script generation: 30-60s (Ollama)
- Per-scene image: 30-45s (SDXL, 25 steps)
- Per-scene audio: 5-10s (Bark)
- Video assembly: 20-40s (FFmpeg)
- **Total for 5-scene video: ~5-10 minutes**

## License

MIT
