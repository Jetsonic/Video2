import httpx
import asyncio
import json
import uuid
import random
from pathlib import Path
from typing import Dict, Any, Optional
from config import COMFYUI_URL, WORKFLOW_DIR, OUTPUT_DIR, IMAGE_WIDTH, IMAGE_HEIGHT, SDXL_STEPS, SDXL_CFG


class ComfyUIClient:
    def __init__(self, base_url: str = COMFYUI_URL):
        self.base_url = base_url
        self.client = httpx.AsyncClient(timeout=300.0)
        self.sdxl_workflow = self._load_workflow("sdxl_image.json")
        self.animatediff_workflow = self._load_workflow("animatediff.json")

    def _load_workflow(self, filename: str) -> Dict[str, Any]:
        workflow_path = WORKFLOW_DIR / filename
        if workflow_path.exists():
            with open(workflow_path) as f:
                return json.load(f)
        # Return minimal workflow if file missing
        return self._get_minimal_sdxl()

    def _get_minimal_sdxl(self) -> Dict[str, Any]:
        return {
            "1": {
                "class_type": "CheckpointLoaderSimple",
                "inputs": {"ckpt_name": "sd_xl_base_1.0.safetensors"}
            },
            "2": {
                "class_type": "CLIPTextEncode",
                "inputs": {"text": "", "clip": ["1", 1]}
            },
            "3": {
                "class_type": "CLIPTextEncode",
                "inputs": {"text": "", "clip": ["1", 1]}
            },
            "4": {
                "class_type": "EmptyLatentImage",
                "inputs": {"width": IMAGE_WIDTH, "height": IMAGE_HEIGHT, "batch_size": 1}
            },
            "5": {
                "class_type": "KSampler",
                "inputs": {
                    "seed": 0,
                    "steps": SDXL_STEPS,
                    "cfg": SDXL_CFG,
                    "sampler_name": "euler",
                    "scheduler": "normal",
                    "denoise": 1.0,
                    "model": ["1", 0],
                    "positive": ["2", 0],
                    "negative": ["3", 0],
                    "latent_image": ["4", 0]
                }
            },
            "6": {
                "class_type": "VAEDecode",
                "inputs": {"samples": ["5", 0], "vae": ["1", 2]}
            },
            "7": {
                "class_type": "SaveImage",
                "inputs": {"images": ["6", 0], "filename_prefix": "scene"}
            }
        }

    async def generate_image(self, positive_prompt: str, negative_prompt: str = "", scene_id: int = 0) -> Optional[str]:
        workflow = self._prepare_workflow(positive_prompt, negative_prompt, scene_id)
        try:
            prompt_id = await self._submit_prompt(workflow)
            if not prompt_id:
                return None
            image_path = await self._wait_for_completion(prompt_id, scene_id)
            return image_path
        except Exception as e:
            print(f"ComfyUI generation error: {e}")
            return None

    def _prepare_workflow(self, positive_prompt: str, negative_prompt: str, scene_id: int) -> Dict[str, Any]:
        import copy
        workflow = copy.deepcopy(self.sdxl_workflow)
        # Update prompts (node IDs depend on workflow structure)
        if "2" in workflow:
            workflow["2"]["inputs"]["text"] = positive_prompt
        if "3" in workflow:
            workflow["3"]["inputs"]["text"] = negative_prompt
        if "5" in workflow:
            workflow["5"]["inputs"]["seed"] = random.randint(0, 2**32 - 1)
        return workflow

    async def _submit_prompt(self, workflow: Dict[str, Any]) -> Optional[str]:
        try:
            async with self.client as client:
                resp = await client.post(
                    f"{self.base_url}/prompt",
                    json={"prompt": workflow}
                )
                if resp.status_code == 200:
                    data = resp.json()
                    return data.get("prompt_id")
        except Exception as e:
            print(f"Submit prompt error: {e}")
        return None

    async def _wait_for_completion(self, prompt_id: str, scene_id: int, timeout: int = 300) -> Optional[str]:
        start = asyncio.get_event_loop().time()
        while asyncio.get_event_loop().time() - start < timeout:
            try:
                async with self.client as client:
                    resp = await client.get(f"{self.base_url}/history/{prompt_id}")
                    if resp.status_code == 200:
                        history = resp.json()
                        if prompt_id in history:
                            result = history[prompt_id]
                            if result.get("status", {}).get("completed"):
                                # Extract output filename
                                outputs = result.get("outputs", {})
                                for node_id, output in outputs.items():
                                    if "images" in output:
                                        filename = output["images"][0]["filename"]
                                        return await self._download_image(filename, scene_id)
            except Exception as e:
                print(f"Wait completion error: {e}")
            await asyncio.sleep(2)
        return None

    async def _download_image(self, filename: str, scene_id: int) -> Optional[str]:
        try:
            async with self.client as client:
                resp = await client.get(f"{self.base_url}/view?filename={filename}")
                if resp.status_code == 200:
                    output_path = OUTPUT_DIR / "images" / f"scene_{scene_id}.png"
                    with open(output_path, "wb") as f:
                        f.write(resp.content)
                    return str(output_path)
        except Exception as e:
            print(f"Download error: {e}")
        return None

    async def free_memory(self):
        try:
            async with self.client as client:
                await client.post(f"{self.base_url}/free")
        except Exception:
            pass

    async def close(self):
        await self.client.aclose()
