from __future__ import annotations

from collections.abc import Callable

from pynput import keyboard


KeyName = str


class HoldHotkey:
    def __init__(
        self,
        on_hold_start: Callable[[], None],
        on_hold_end: Callable[[], None],
    ) -> None:
        self.on_hold_start = on_hold_start
        self.on_hold_end = on_hold_end
        self._pressed: set[KeyName] = set()
        self._active = False

    def create_listener(self) -> keyboard.Listener:
        return keyboard.Listener(on_press=self._on_press, on_release=self._on_release)

    def _on_press(self, key: keyboard.Key | keyboard.KeyCode) -> None:
        key_name = self._normalize(key)
        if key_name is None:
            return
        self._pressed.add(key_name)
        self._sync_state()

    def _on_release(self, key: keyboard.Key | keyboard.KeyCode) -> None:
        key_name = self._normalize(key)
        if key_name is None:
            return
        self._pressed.discard(key_name)
        self._sync_state()

    def _sync_state(self) -> None:
        should_be_active = "ctrl" in self._pressed and "super" in self._pressed
        if should_be_active and not self._active:
            self._active = True
            self.on_hold_start()
        elif not should_be_active and self._active:
            self._active = False
            self.on_hold_end()

    @staticmethod
    def _normalize(key: keyboard.Key | keyboard.KeyCode) -> KeyName | None:
        if key in {keyboard.Key.ctrl, keyboard.Key.ctrl_l, keyboard.Key.ctrl_r}:
            return "ctrl"
        if key in {keyboard.Key.cmd, keyboard.Key.cmd_l, keyboard.Key.cmd_r}:
            return "super"
        return None
