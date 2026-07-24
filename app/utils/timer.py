import time
from contextlib import ContextDecorator

from app.utils.logger import Logger


logger = Logger.get_logger(__name__)


class Timer(ContextDecorator):

    def __init__(self, name: str):

        self.name = name
        self.start_time = None
        self.end_time = None
        self.elapsed = None

    def __enter__(self):

        self.start_time = time.perf_counter()

        return self

    def __exit__(self, exc_type, exc, tb):

        self.end_time = time.perf_counter()

        self.elapsed = self.end_time - self.start_time

        logger.info(
            "%s completed in %.4f seconds",
            self.name,
            self.elapsed,
        )

        return False


def measure(func):

    def wrapper(*args, **kwargs):

        with Timer(func.__name__):

            return func(*args, **kwargs)

    return wrapper