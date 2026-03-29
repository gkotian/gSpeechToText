from __future__ import annotations

import logging
import os
import tempfile
import wave
from pathlib import Path
from threading import Lock

import numpy as np
import sounddevice as sd

from gspeech_to_text.config import Settings

LOGGER = logging.getLogger(__name__)


class AudioRecorder:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._frames: list[np.ndarray] = []
        self._lock = Lock()
        self._stream: sd.InputStream | None = None

    @property
    def is_recording(self) -> bool:
        return self._stream is not None

    def start(self) -> None:
        if self._stream is not None:
            return

        self._frames.clear()
        self._stream = sd.InputStream(
            samplerate=self.settings.sample_rate,
            channels=self.settings.channels,
            dtype="int16",
            callback=self._callback,
        )
        self._stream.start()
        LOGGER.info("Recording started")

    def stop(self) -> Path | None:
        stream = self._stream
        if stream is None:
            return None

        self._stream = None
        stream.stop()
        stream.close()
        LOGGER.info("Recording stopped")

        with self._lock:
            if not self._frames:
                return None
            audio = np.concatenate(self._frames, axis=0)

        duration_seconds = len(audio) / self.settings.sample_rate
        if duration_seconds < self.settings.min_seconds:
            LOGGER.info("Discarding short capture: %.2fs", duration_seconds)
            return None

        return self._write_wav(audio)

    def _callback(self, indata: np.ndarray, frames: int, time: object, status: sd.CallbackFlags) -> None:
        del frames, time
        if status:
            LOGGER.warning("Audio callback status: %s", status)

        with self._lock:
            self._frames.append(indata.copy())

    def _write_wav(self, audio: np.ndarray) -> Path:
        fd, raw_path = tempfile.mkstemp(prefix="gstt_", suffix=".wav")
        os.close(fd)
        Path(raw_path).unlink(missing_ok=True)
        path = Path(raw_path)

        with wave.open(str(path), "wb") as wav_file:
            wav_file.setnchannels(self.settings.channels)
            wav_file.setsampwidth(2)
            wav_file.setframerate(self.settings.sample_rate)
            wav_file.writeframes(audio.tobytes())

        return path
