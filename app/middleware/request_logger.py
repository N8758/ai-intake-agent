import time

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

from app.utils.logger import Logger


logger = Logger.get_logger(__name__)


class RequestLoggerMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next):

        start_time = time.perf_counter()

        client = request.client.host if request.client else "Unknown"

        logger.info(
            "Request Started | %s %s | Client=%s",
            request.method,
            request.url.path,
            client,
        )

        try:

            response = await call_next(request)

        except Exception:

            logger.exception(
                "Unhandled exception while processing request."
            )

            raise

        process_time = time.perf_counter() - start_time

        logger.info(
            "Request Completed | %s %s | Status=%s | Time=%.4fs",
            request.method,
            request.url.path,
            response.status_code,
            process_time,
        )

        response.headers["X-Process-Time"] = f"{process_time:.4f}"

        return response