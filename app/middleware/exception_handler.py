from fastapi import FastAPI
from fastapi import Request
from fastapi import HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from app.utils.logger import Logger
from app.utils.exceptions import AppException


logger = Logger.get_logger(__name__)


class ExceptionHandler:

    @staticmethod
    def register(app: FastAPI):

        @app.exception_handler(AppException)
        async def app_exception_handler(
            request: Request,
            exc: AppException,
        ):

            logger.error(str(exc))

            return JSONResponse(
                status_code=400,
                content={
                    "success": False,
                    "error": {
                        "type": exc.__class__.__name__,
                        "message": str(exc),
                    },
                },
            )

        @app.exception_handler(RequestValidationError)
        async def validation_exception_handler(
            request: Request,
            exc: RequestValidationError,
        ):

            logger.error(str(exc))

            return JSONResponse(
                status_code=422,
                content={
                    "success": False,
                    "error": {
                        "type": "ValidationError",
                        "message": "Request validation failed.",
                        "details": exc.errors(),
                    },
                },
            )

        @app.exception_handler(HTTPException)
        async def http_exception_handler(
            request: Request,
            exc: HTTPException,
        ):

            logger.error(str(exc.detail))

            return JSONResponse(
                status_code=exc.status_code,
                content={
                    "success": False,
                    "error": {
                        "type": "HTTPException",
                        "message": exc.detail,
                    },
                },
            )

        @app.exception_handler(Exception)
        async def global_exception_handler(
            request: Request,
            exc: Exception,
        ):

            logger.exception("Unhandled exception occurred.")

            return JSONResponse(
                status_code=500,
                content={
                    "success": False,
                    "error": {
                        "type": "InternalServerError",
                        "message": "An unexpected error occurred.",
                    },
                },
            )