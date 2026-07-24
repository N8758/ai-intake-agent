import time
from functools import wraps


def retry(
    retries: int = 3,
    delay: float = 1.0,
    exceptions=(Exception,),
):

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):

            last_exception = None

            for attempt in range(1, retries + 1):

                try:
                    return func(*args, **kwargs)

                except exceptions as exc:

                    last_exception = exc

                    if attempt < retries:
                        time.sleep(delay)

            raise last_exception

        return wrapper

    return decorator