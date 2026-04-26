import os
import subprocess
from pathlib import Path
from typing import Optional, List
from config import OUTPUT_DIR, TTS_SAMPLE_RATE


class TTSEngine:
    def __init__(self):
        self.voices = self._get_available_voices()
        self.output_dir = OUTPUT_DIR / "audio"
        self.output_dir.mkdir(exist_ok=True)

    def _get_available_voices(self) -> List[str]:
        try:
            import bark
            bark_path = Path(bark.__file__).parent
            prompts_dir = bark_path / "assets" / "prompts"

            if prompts_dir.exists():
                voices = [f.stem for f in prompts_dir.glob("*.npz")]
                return sorted(voices) if voices else ["v2", "v2/en_speaker_0", "v2/en_speaker_1"]
        except:
            pass

        # Fallback default voices
        return [
            "v2/en_speaker_0",
            "v2/en_speaker_1",
            "v2/en_speaker_2",
            "v2/en_speaker_3",
            "v2/en_speaker_4",
            "v2/en_speaker_5",
            "v2/en_speaker_6",
            "v2/en_speaker_7",
            "v2/en_speaker_8",
            "v2/en_speaker_9",
        ]

    def get_voices(self) -> List[str]:
        return self.voices

    async def generate_audio(self, text: str, voice: str, scene_id: int) -> Optional[str]:
        try:
            from bark import generate_audio, preload_models
            from scipy.io import wavfile
            import numpy as np

            # Preload models (cached on subsequent calls)
            preload_models(device="cuda")

            # Generate audio
            audio_array = generate_audio(text, history_prompt=voice, text_temp=0.7, waveform_temp=0.7)

            # Save WAV
            output_path = self.output_dir / f"scene_{scene_id}.wav"
            wavfile.write(str(output_path), TTS_SAMPLE_RATE, audio_array)

            return str(output_path)

        except Exception as e:
            print(f"TTS generation error: {e}")
            return None

    async def trim_silence(self, audio_path: str, threshold: float = 0.01) -> str:
        try:
            import librosa
            import soundfile as sf

            y, sr = librosa.load(audio_path, sr=TTS_SAMPLE_RATE)

            # Detect silence
            S = librosa.feature.melspectrogram(y=y, sr=sr)
            S_db = librosa.power_to_db(S, ref=np.max)
            mean_energy = np.mean(S_db, axis=0)

            # Trim edges
            trimmed, _ = librosa.effects.trim(y, top_db=20)

            output_path = Path(audio_path).with_stem(Path(audio_path).stem + "_trimmed")
            sf.write(str(output_path), trimmed, sr)

            return str(output_path)

        except Exception as e:
            print(f"Trim silence error: {e}, returning original")
            return audio_path
