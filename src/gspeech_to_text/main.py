from __future__ import annotations

import logging

from gspeech_to_text.app import SpeechToTextApp
from gspeech_to_text.config import Settings


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )


def main() -> None:
    configure_logging()
    settings = Settings.from_env()
    app = SpeechToTextApp(settings)
    app.run()


if __name__ == "__main__":
    main()
