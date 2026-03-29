from __future__ import annotations

from dataclasses import dataclass
from os import getenv


@dataclass(frozen=True)
class Settings:
    model_size: str = "base"
    sample_rate: int = 16_000
    channels: int = 1
    language: str | None = None
    min_seconds: float = 0.2
    tray_enabled: bool = True

    @classmethod
    def from_env(cls) -> "Settings":
        language = getenv("GSTT_LANGUAGE") or None
        return cls(
            model_size=getenv("GSTT_MODEL_SIZE", "base"),
            sample_rate=int(getenv("GSTT_SAMPLE_RATE", "16000")),
            channels=int(getenv("GSTT_CHANNELS", "1")),
            language=language,
            min_seconds=float(getenv("GSTT_MIN_SECONDS", "0.2")),
            tray_enabled=getenv("GSTT_TRAY", "1") not in {"0", "false", "False"},
        )
