from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.logging import logger
from app.core.config import settings


async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        headers=exc.headers,
        content={
            "success": False,
            "status_code": exc.status_code,
            "detail": exc.detail if exc.status_code < 500 else "An internal server error occurred.",
            "path": request.url.path
        }
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # Pydantic's raw errors can include passwords, tokens and request payloads.
    fields = [" -> ".join(str(loc) for loc in err.get("loc", [])) for err in exc.errors()]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"success": False, "status_code": 422,
                 "detail": "Invalid request fields: " + ", ".join(dict.fromkeys(fields))}
    )


async def general_exception_handler(request: Request, exc: Exception):
    logger.error("Unhandled API exception: %s", type(exc).__name__)
    
    # In production, never expose internal stack traces or secrets
    msg = "An internal server error occurred. Please try again."
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "status_code": 500,
            "detail": msg,
            "path": request.url.path
        }
    )
