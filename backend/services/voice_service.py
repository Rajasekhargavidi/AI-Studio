"""
Voice cloning service.

Backends:
  "xtts"   – Coqui XTTS-v2  (non-commercial; great quality)
  "f5tts"  – F5-TTS          (MIT; install: pip install f5-tts)
  "mock"   – Returns a silent WAV (dev/demo without GPU)

Switch via VOICE_BACKEND env var or config.py.
"""

import os
import subprocess
import logging
from config import settings

logger = logging.getLogger(__name__)


class VoiceService:
    def __init__(self):
        self.backend = settings.voice_backend
        self._tts = None  # lazy-load

    # ------------------------------------------------------------------
    def clone_and_speak(self, voice_sample: str, script: str, output_path: str) -> str:
        """
        Clone the voice from voice_sample and synthesise script into output_path (WAV).
        Returns output_path.
        """
        if self.backend == "xtts":
            return self._run_xtts(voice_sample, script, output_path)
        elif self.backend == "f5tts":
            return self._run_f5tts(voice_sample, script, output_path)
        elif self.backend == "mock":
            return self._run_mock(output_path)
        else:
            raise ValueError(f"Unknown voice backend: {self.backend}")

    # ------------------------------------------------------------------
    # XTTS-v2
    # ------------------------------------------------------------------
    def _run_xtts(self, voice_sample: str, script: str, output_path: str) -> str:
        try:
            from TTS.api import TTS  # pip install TTS
        except ImportError:
            raise RuntimeError("Coqui TTS not installed. Run: pip install TTS")

        if self._tts is None:
            logger.info("Loading XTTS-v2 model (first run may download ~2 GB)…")
            self._tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")

        self._tts.tts_to_file(
            text=script,
            speaker_wav=voice_sample,
            language="en",
            file_path=output_path,
        )
        logger.info("XTTS-v2 synthesis complete → %s", output_path)
        return output_path

    # ------------------------------------------------------------------
    # F5-TTS  (MIT license — preferred for commercial/promotional use)
    # ------------------------------------------------------------------
    def _run_f5tts(self, voice_sample: str, script: str, output_path: str) -> str:
        cmd = [
            "f5-tts_infer-cli",
            "--model", "F5-TTS",
            "--ref_audio", voice_sample,
            "--ref_text", "",        # auto-transcribe reference
            "--gen_text", script,
            "--output_file", output_path,
        ]
        logger.info("Running F5-TTS: %s", " ".join(cmd))
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"F5-TTS failed:\n{result.stderr}")
        return output_path

    # ------------------------------------------------------------------
    # Mock (silent clip — for development without GPU)
    # ------------------------------------------------------------------
    def _run_mock(self, output_path: str) -> str:
        import wave, struct, math
        duration = 5          # seconds
        sample_rate = 44100
        num_samples = duration * sample_rate
        with wave.open(output_path, "w") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            # Very soft sine tone so lipsync still fires
            data = [int(1000 * math.sin(2 * math.pi * 440 * i / sample_rate))
                    for i in range(num_samples)]
            wf.writeframes(struct.pack(f"<{num_samples}h", *data))
        logger.info("Mock voice generated → %s", output_path)
        return output_path
