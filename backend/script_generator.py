import httpx
import json
from typing import Optional
from models import Script, Scene, Style
from config import OLLAMA_URL, OLLAMA_MODEL


class ScriptGenerator:
    def __init__(self, base_url: str = OLLAMA_URL, model: str = OLLAMA_MODEL):
        self.base_url = base_url
        self.model = model
        self.client = httpx.AsyncClient(timeout=600.0)

    async def generate_script(self, prompt: str, style: Style) -> Optional[Script]:
        system_prompt = f"""You are a creative video script writer. Generate a structured JSON response for a {style} video.

RESPONSE FORMAT (valid JSON only):
{{
    "title": "Video Title",
    "description": "Brief description",
    "style": "{style}",
    "scenes": [
        {{
            "id": 1,
            "narration": "Narration text (2-3 sentences)",
            "visual_prompt": "Detailed visual description for image generation",
            "negative_prompt": "What to avoid in the image",
            "duration_sec": 5
        }}
    ]
}

Generate 5-8 scenes. Each scene duration should be 4-6 seconds. Narration should be concise and natural."""

        user_message = f"Create a {style} video script about: {prompt}"

        try:
            async with self.client as client:
                resp = await client.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": user_message,
                        "system": system_prompt,
                        "stream": False,
                    }
                )

            if resp.status_code == 200:
                result = resp.json()
                response_text = result.get("response", "").strip()

                # Extract JSON from response
                json_start = response_text.find("{")
                json_end = response_text.rfind("}") + 1

                if json_start >= 0 and json_end > json_start:
                    json_str = response_text[json_start:json_end]
                    script_data = json.loads(json_str)

                    # Parse into Script model
                    scenes = [
                        Scene(**scene_data)
                        for scene_data in script_data.get("scenes", [])
                    ]

                    return Script(
                        title=script_data.get("title", "Untitled"),
                        description=script_data.get("description", ""),
                        style=Style(script_data.get("style", style)),
                        scenes=scenes
                    )
        except Exception as e:
            print(f"Script generation error: {e}")

        return None

    async def close(self):
        await self.client.aclose()
