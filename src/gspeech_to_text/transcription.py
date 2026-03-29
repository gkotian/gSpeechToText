from __future__ import annotations

import logging
from pathlib import Path

from faster_whisper import WhisperModel

from gspeech_to_text.config import Settings

LOGGER = logging.getLogger(__name__)


class Transcriber:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._model: WhisperModel | None = None

    def transcribe_file(self, audio_path: Path) -> str:
        model = self._load_model()
        segments, info = model.transcribe(
            str(audio_path),
            language=self.settings.language,
            vad_filter=True,
        )
        text = " ".join(segment.text.strip() for segment in segments).strip()
        LOGGER.info(
            "Transcription finished: language=%s duration=%.2fs",
            info.language,
            info.duration,
        )
        return text

    def _load_model(self) -> WhisperModel:
        if self._model is None:
            LOGGER.info("Loading Whisper model: %s", self.settings.model_size)
            self._model = WhisperModel(self.settings.model_size)
        return self._model
