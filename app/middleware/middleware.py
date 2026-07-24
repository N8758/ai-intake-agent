from fastapi import FastAPI

from app.middleware.exception_handler import ExceptionHandler
from app.middleware.request_logger import RequestLoggerMiddleware


def setup_middleware(app: FastAPI) -> None:
    """
    Register all application middleware and global exception handlers.
    """

   
    app.add_middleware(RequestLoggerMiddleware)

    
    ExceptionHandler.register(app)