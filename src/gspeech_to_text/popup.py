from __future__ import annotations

import logging
import tkinter as tk
from queue import Empty, SimpleQueue
from threading import Thread
from typing import TYPE_CHECKING

LOGGER = logging.getLogger(__name__)

if TYPE_CHECKING:
    from collections.abc import Callable


class PopupMenuWindow:
    def __init__(self, on_quit: "Callable[[], None]") -> None:
        self.on_quit = on_quit
        self._state = "idle"
        self._commands: SimpleQueue[tuple[str, str | None]] = SimpleQueue()
        self._thread = Thread(target=self._run, daemon=True)
        self._root: tk.Tk | None = None
        self._window: tk.Toplevel | None = None
        self._status_var: tk.StringVar | None = None
        self._visible = False

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._commands.put(("stop", None))
        if self._thread.is_alive():
            self._thread.join(timeout=2)

    def toggle(self) -> None:
        self._commands.put(("toggle", None))

    def set_state(self, state: str) -> None:
        self._state = state
        self._commands.put(("state", state))

    def _run(self) -> None:
        root = tk.Tk()
        root.withdraw()
        self._root = root

        window = tk.Toplevel(root)
        window.withdraw()
        window.overrideredirect(True)
        window.attributes("-topmost", True)
        window.configure(bg="#1f2933", padx=1, pady=1)
        window.bind("<FocusOut>", self._hide_window)
        window.bind("<Escape>", self._hide_window)
        self._window = window

        body = tk.Frame(window, bg="#f8fafc", padx=12, pady=12)
        body.pack(fill="both", expand=True)

        title = tk.Label(
            body,
            text="gSpeechToText",
            font=("sans", 11, "bold"),
            bg="#f8fafc",
            fg="#111827",
            anchor="w",
        )
        title.pack(fill="x")

        self._status_var = tk.StringVar(value=self._status_text(self._state))
        status = tk.Label(
            body,
            textvariable=self._status_var,
            font=("sans", 10),
            bg="#f8fafc",
            fg="#334155",
            anchor="w",
            pady=6,
        )
        status.pack(fill="x")

        controls = tk.Frame(body, bg="#f8fafc")
        controls.pack(fill="x")

        close_button = tk.Button(
            controls,
            text="Close",
            command=self._hide_window,
            relief="flat",
            bg="#e2e8f0",
            fg="#0f172a",
            activebackground="#cbd5e1",
            padx=10,
            pady=4,
        )
        close_button.pack(side="left")

        quit_button = tk.Button(
            controls,
            text="Quit",
            command=self._quit,
            relief="flat",
            bg="#dc2626",
            fg="#ffffff",
            activebackground="#b91c1c",
            activeforeground="#ffffff",
            padx=10,
            pady=4,
        )
        quit_button.pack(side="right")

        root.after(50, self._drain_commands)
        root.mainloop()

    def _drain_commands(self) -> None:
        try:
            while True:
                command, payload = self._commands.get_nowait()
                if command == "toggle":
                    self._toggle_window()
                elif command == "state" and payload is not None:
                    self._update_state(payload)
                elif command == "stop":
                    self._stop_ui()
                    return
        except Empty:
            pass

        if self._root is not None:
            self._root.after(50, self._drain_commands)

    def _toggle_window(self) -> None:
        if self._window is None or self._root is None:
            return
        if self._visible:
            self._hide_window()
            return

        x = self._root.winfo_pointerx() - 160
        y = self._root.winfo_pointery() - 110
        self._window.geometry(f"220x110+{max(x, 0)}+{max(y, 0)}")
        self._window.deiconify()
        self._window.lift()
        self._window.focus_force()
        self._visible = True

    def _hide_window(self, event: object | None = None) -> None:
        del event
        if self._window is None:
            return
        self._window.withdraw()
        self._visible = False

    def _update_state(self, state: str) -> None:
        if self._status_var is not None:
            self._status_var.set(self._status_text(state))

    def _quit(self) -> None:
        self._hide_window()
        self.on_quit()

    def _stop_ui(self) -> None:
        if self._window is not None:
            self._window.destroy()
            self._window = None
        if self._root is not None:
            self._root.quit()
            self._root.destroy()
            self._root = None

    @staticmethod
    def _status_text(state: str) -> str:
        names = {
            "idle": "Status: idle",
            "listening": "Status: listening",
            "transcribing": "Status: transcribing",
        }
        return names.get(state, f"Status: {state}")
