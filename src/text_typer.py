from __future__ import annotations

import logging

from pynput.keyboard import Controller

LOGGER = logging.getLogger(__name__)


class TextTyper:
    def __init__(self) -> None:
        self._keyboard = Controller()

    def type_text(self, text: str) -> None:
        if not text:
            return

        LOGGER.info("Typing %d characters into active window", len(text))
        self._keyboard.type(text)
