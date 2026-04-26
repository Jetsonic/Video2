from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum
import uuid


class Style(str, Enum):
    CINEMATIC = "cinematic"
    DOCUMENTARY = "documentary"
    ANIMATION = "animation"
    DARK = "dark"
    UPBEAT = "upbeat"


class Stage(str, Enum):
    SCRIPT_GEN = "script_gen"
    SCENE_IMAGE = "scene_image"
    SCENE_AUDIO = "scene_audio"
    ASSEMBLING = "assembling"
    DONE = "done"
    ERROR = "error"


class Scene(BaseModel):
    id: int
    narration: str
    visual_prompt: str
    negative_prompt: str = ""
    duration_sec: int = 5
    image_path: Optional[str] = None
    audio_path: Optional[str] = None


class Script(BaseModel):
    title: str
    description: str
    style: Style
    scenes: List[Scene]


class GenerateRequest(BaseModel):
    prompt: str
    style: Style = Style.CINEMATIC
    voice: str = "v2"
    music_style: Optional[str] = None


class JobStatus(BaseModel):
    job_id: str
    stage: Stage
    progress: int  # 0-100
    message: str
    data: Optional[dict] = None


class Job(BaseModel):
    job_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    prompt: str
    style: Style
    voice: str
    script: Optional[Script] = None
    current_stage: Stage = Stage.SCRIPT_GEN
    progress: int = 0
    status_message: str = "Initializing..."
    mp4_path: Optional[str] = None
    gif_path: Optional[str] = None
    error: Optional[str] = None
