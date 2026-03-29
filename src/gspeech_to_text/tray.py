from __future__ import annotations

import logging
from threading import Thread
from typing import TYPE_CHECKING

from PIL import Image, ImageDraw
from pystray import Icon, Menu, MenuItem

LOGGER = logging.getLogger(__name__)

if TYPE_CHECKING:
    from collections.abc import Callable


class TrayIcon:
    def __init__(self, on_activate: "Callable[[], None]", on_quit: "Callable[[], None]") -> None:
        self.on_activate = on_activate
        self.on_quit = on_quit
        self._icon = Icon(
            "gspeech-to-text",
            icon=self._build_icon("idle"),
            title="gSpeechToText",
            menu=Menu(
                MenuItem("Open Menu", self._handle_activate, default=True, visible=False),
                MenuItem("Quit", self._handle_quit),
            ),
        )
        self._thread = Thread(target=self._run, daemon=True)

    def start(self) -> None:
        LOGGER.info("Starting tray icon")
        self._thread.start()

    def stop(self) -> None:
        LOGGER.info("Stopping tray icon")
        self._icon.stop()

    def set_state(self, state: str) -> None:
        self._icon.icon = self._build_icon(state)
        self._icon.title = f"gSpeechToText ({state})"
        self._icon.update_menu()

    def _run(self) -> None:
        self._icon.run()

    def _handle_activate(self, icon: Icon, item: MenuItem) -> None:
        del icon, item
        self.on_activate()

    def _handle_quit(self, icon: Icon, item: MenuItem) -> None:
        del icon, item
        self.on_quit()

    def _build_icon(self, state: str) -> Image.Image:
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
