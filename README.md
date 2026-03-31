# gSpeechToText

This is a Linux-first starter project for push-to-talk speech-to-text that types into the currently focused app.

Current behavior:

- Hold `Ctrl` + `Super` to start listening.
- Release either key to stop listening.
- Audio is transcribed locally with `faster-whisper`.
- The recognized text is typed into the active application.

This is the smallest practical baseline for a Wispr Flow-style local tool. It is not production-ready yet, but it gives you the core loop and a place to extend from.

## Why this shape

The project is intentionally local-first:

- No cloud API is required.
- The activator is push-to-talk rather than wake-word driven.
- Transcription happens only after you release the hotkey.
- Output is synthetic typing, so it works in most places where keyboard input works.

## Platform notes

This first version targets Linux desktop sessions.

- `pynput` can work well on X11.
- On Wayland, global key capture and synthetic typing can be restricted by the compositor.
- If you use GNOME/KDE on Wayland, you may eventually want a backend using desktop-specific APIs or tools such as `ydotool`/`wtype`.
- On i3/X11, the app can show a tray icon in the i3bar system tray while it is running.

## Recommended Python version

The project currently does not pin a specific Python version. Use whatever system Python is active. If dependency compatibility becomes a problem, we can pin it later.

## Using uv

This project is set up to work well with `uv`, so you do not need to manage a virtualenv manually.

Install dependencies into uv's managed environment:

```bash
uv sync
```

Run the app:

```bash
uv run gspeech-to-text
```

If you prefer a one-shot command without syncing first:

```bash
uv run gspeech-to-text
```

If you want to add dev tools later:

```bash
uv sync --extra dev
```

## System packages

You will usually need PortAudio for microphone capture.

Arch Linux:

```bash
yay -S portaudio
```

Debian/Ubuntu:

```bash
sudo apt install libportaudio2 portaudio19-dev
```

## Run

```bash
uv run gspeech-to-text
```

You should see log output when recording starts and when transcription finishes.

On i3/X11, a tray icon should also appear in the i3bar:

- dark icon: idle
- blue icon: listening
- yellow icon: transcribing
- click behavior is intentionally undefined for now; the tray icon is currently visual status only

## Configuration

Configuration is environment-variable driven for now.

- `GSTT_MODEL_SIZE`
  Default: `base`
- `GSTT_SAMPLE_RATE`
  Default: `16000`
- `GSTT_CHANNELS`
  Default: `1`
- `GSTT_LANGUAGE`
  Default: unset, which lets Whisper auto-detect
- `GSTT_MIN_SECONDS`
  Default: `0.2`
- `GSTT_TRAY`
  Default: `1`

## Next steps

Useful follow-up improvements:

1. Add a tray icon and desktop autostart integration.
2. Make the activator keys configurable from a file or GUI.
3. Add a text post-processing pipeline for punctuation and command handling.
4. Add Wayland-specific typing backends.
5. Stream partial transcripts instead of waiting for key release.
6. Add a noise gate or VAD before transcription.

## Important caveats

- The first model load can take a moment.
- Global input hooks may require accessibility/input permissions depending on your desktop setup.
- Synthetic typing can interfere with apps that capture keys in nonstandard ways.
