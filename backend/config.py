from pathlib import Path

# URLs
COMFYUI_URL = "http://127.0.0.1:8188"
OLLAMA_URL = "http://localhost:11434"

# Models
OLLAMA_MODEL = "deepseek-r1:8b"
SDXL_MODEL = "sd_xl_base_1.0.safetensors"

# Paths
PROJECT_ROOT = Path(__file__).parent.parent
BACKEND_DIR = PROJECT_ROOT / "backend"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
ASSETS_DIR = PROJECT_ROOT / "assets"
WORKFLOW_DIR = BACKEND_DIR / "workflow_templates"

# Create dirs if missing
OUTPUT_DIR.mkdir(exist_ok=True)
(OUTPUT_DIR / "images").mkdir(exist_ok=True)
(OUTPUT_DIR / "audio").mkdir(exist_ok=True)
(OUTPUT_DIR / "video").mkdir(exist_ok=True)
(OUTPUT_DIR / "gif").mkdir(exist_ok=True)
ASSETS_DIR.mkdir(exist_ok=True)
(ASSETS_DIR / "music").mkdir(exist_ok=True)

# Generation params
SDXL_STEPS = 25
SDXL_CFG = 7.0
IMAGE_WIDTH = 832
IMAGE_HEIGHT = 480
FPS = 25
VIDEO_CODEC = "libx264"
AUDIO_CODEC = "aac"

# Scene defaults
DEFAULT_SCENE_DURATION = 5
MUSIC_VOLUME = 0.15
XFADE_DURATION = 0.5

# Bark TTS
TTS_SAMPLE_RATE = 24000
DEFAULT_VOICE = "v2"

# WebSocket
WS_HEARTBEAT = 30  # seconds
