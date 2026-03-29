from __future__ import annotations

import logging
import signal
from pathlib import Path
from queue import Queue
from threading import Event, Thread

from pynput import keyboard

from gspeech_to_text.audio import AudioRecorder
from gspeech_to_text.config import Settings
from gspeech_to_text.hotkey import HoldHotkey
from gspeech_to_text.popup import PopupMenuWindow
from gspeech_to_text.transcription import Transcriber
from gspeech_to_text.tray import TrayIcon
from gspeech_to_text.typing import TextTyper

LOGGER = logging.getLogger(__name__)


class SpeechToTextApp:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.recorder = AudioRecorder(settings)
        self.transcriber = Transcriber(settings)
        self.typer = TextTyper()
        self.jobs: Queue[Path | None] = Queue()
        self.worker = Thread(target=self._worker_loop, daemon=True)
        self.stop_event = Event()
        self.listener: keyboard.Listener | None = None
        self.popup = PopupMenuWindow(self.shutdown) if settings.tray_enabled else None
        self.tray = (
            TrayIcon(self._toggle_popup, self.shutdown) if settings.tray_enabled else None
        )
        self.hotkey = HoldHotkey(
            on_hold_start=self._handle_hold_start,
            on_hold_end=self._handle_hold_end,
        )

    def run(self) -> None:
        self.worker.start()
        self._install_signal_handlers()
        if self.popup is not None:
            self.popup.start()
        if self.tray is not None:
            self.tray.start()
        listener = self.hotkey.create_listener()
        self.listener = listener
        LOGGER.info("Ready. Hold Ctrl+Super to dictate.")
        with listener:
            listener.join()
        self._shutdown_worker()

    def shutdown(self) -> None:
        if self.stop_event.is_set():
            return

        LOGGER.info("Shutting down")
        self.stop_event.set()

        try:
            audio_path = self.recorder.stop()
            if audio_path is not None:
                audio_path.unlink(missing_ok=True)
        except Exception:
            LOGGER.exception("Failed to stop recorder during shutdown")

        if self.listener is not None:
            self.listener.stop()
        if self.tray is not None:
            self.tray.stop()
        if self.popup is not None:
            self.popup.stop()

    def _handle_hold_start(self) -> None:
        if self.stop_event.is_set():
            return
        try:
            if self.tray is not None:
                self.tray.set_state("listening")
            if self.popup is not None:
                self.popup.set_state("listening")
            self.recorder.start()
        except Exception:
            LOGGER.exception("Failed to start recording")

    def _handle_hold_end(self) -> None:
        if self.stop_event.is_set():
            return
        try:
            audio_path = self.recorder.stop()
        except Exception:
            LOGGER.exception("Failed to stop recording")
            return

        if audio_path is not None:
            if self.tray is not None:
                self.tray.set_state("transcribing")
            if self.popup is not None:
                self.popup.set_state("transcribing")
            self.jobs.put(audio_path)
        else:
            if self.tray is not None:
                self.tray.set_state("idle")
            if self.popup is not None:
                self.popup.set_state("idle")

    def _worker_loop(self) -> None:
        while True:
            audio_path = self.jobs.get()
            if audio_path is None:
                self.jobs.task_done()
                return
            try:
                text = self.transcriber.transcribe_file(audio_path)
                if text:
                    LOGGER.info('Transcript: "%s"', text)
                    self.typer.type_text(text)
                else:
                    LOGGER.info("No text recognized")
            except Exception:
                LOGGER.exception("Transcription job failed")
            finally:
                if self.tray is not None:
                    self.tray.set_state("idle")
                if self.popup is not None:
                    self.popup.set_state("idle")
                audio_path.unlink(missing_ok=True)
                self.jobs.task_done()

    def _install_signal_handlers(self) -> None:
        def handle_signal(signum: int, frame: object) -> None:
            del frame
            LOGGER.info("Received signal %s", signal.Signals(signum).name)
            self.shutdown()

        signal.signal(signal.SIGINT, handle_signal)
        signal.signal(signal.SIGTERM, handle_signal)

    def _shutdown_worker(self) -> None:
        if self.worker.is_alive():
            self.jobs.put(None)
            self.worker.join(timeout=2)

    def _toggle_popup(self) -> None:
        if self.popup is not None and not self.stop_event.is_set():
            self.popup.toggle()
