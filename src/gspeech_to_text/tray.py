from __future__ import annotations

import logging
from threading import Thread

from PIL import Image, ImageDraw
from pystray import Icon

LOGGER = logging.getLogger(__name__)


class TrayIcon:
    def __init__(self) -> None:
        self._icon = Icon(
            "gspeech-to-text",
            icon=_build_icon_image("idle"),
            title="gSpeechToText",
        )
        self._thread = Thread(target=self._icon.run, daemon=True)

    def start(self) -> None:
        LOGGER.info("Starting tray icon")
        self._thread.start()

    def stop(self) -> None:
        self._icon.stop()

    def set_state(self, state: str) -> None:
        self._icon.icon = _build_icon_image(state)
        self._icon.title = f"gSpeechToText ({state})"


def _build_icon_image(state: str) -> Image.Image:
    size = 64
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    colors = {
        "idle": ((52, 58, 64, 255), (232, 236, 239, 255)),
        "listening": ((13, 110, 253, 255), (255, 255, 255, 255)),
        "transcribing": ((255, 193, 7, 255), (33, 37, 41, 255)),
    }
    bg_color, fg_color = colors.get(state, colors["idle"])

    draw.ellipse((6, 6, 58, 58), fill=bg_color)
    draw.rounded_rectangle((24, 14, 40, 36), radius=8, fill=fg_color)
    draw.rectangle((29, 34, 35, 46), fill=fg_color)
    draw.arc((18, 18, 46, 46), start=205, end=335, fill=fg_color, width=4)
    draw.line((20, 50, 44, 50), fill=fg_color, width=4)

    return image
