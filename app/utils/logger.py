import logging
import sys

from app.settings import settings


class Logger:

    _configured = False

    @classmethod
    def configure(cls):

        if cls._configured:
            return

        logging.basicConfig(
            level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
            format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            handlers=[
                logging.StreamHandler(sys.stdout),
            ],
        )

        cls._configured = True

    @classmethod
    def get_logger(cls, name: str):

        cls.configure()

        return logging.getLogger(name)