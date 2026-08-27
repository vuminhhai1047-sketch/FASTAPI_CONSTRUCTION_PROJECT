from fastapi import Request
from fastapi.responses import JSONResponse

from app.core.exceptions import AppException
from app.core.response import ErrorResponse


async def app_exception_handler(
    request: Request,
    exc: AppException
):
    response = ErrorResponse(
        status_code=exc.status_code,
        message=exc.message,
        details=exc.details
    )

    return JSONResponse(
        status_code=exc.status_code,
        content=response.model_dump()
    )