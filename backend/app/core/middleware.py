import time
import uuid
from typing import Callable

import structlog
from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.exceptions import AccrediFlowException

logger = structlog.get_logger()


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        request_id = str(uuid.uuid4())
        start_time = time.perf_counter()

        request.state.request_id = request_id

        response = await call_next(request)

        duration_ms = round((time.perf_counter() - start_time) * 1000, 2)

        logger.info(
            "http_request",
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_ms=duration_ms,
            client_ip=request.client.host if request.client else "unknown",
        )

        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = str(duration_ms)
        return response


class ExceptionHandlerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        try:
            return await call_next(request)
        except AccrediFlowException as exc:
            logger.warning(
                "app_exception",
                error_code=exc.error_code,
                message=exc.message,
                path=request.url.path,
            )
            status_map = {
                "NOT_FOUND": 404,
                "INVALID_CREDENTIALS": 401,
                "TOKEN_EXPIRED": 401,
                "INVALID_TOKEN": 401,
                "ACCOUNT_LOCKED": 423,
                "INSUFFICIENT_PERMISSIONS": 403,
                "ALREADY_EXISTS": 409,
                "VALIDATION_ERROR": 422,
                "TOKEN_ALREADY_USED": 410,
                "TOKEN_INVALID": 400,
                "CAMPAIGN_CLOSED": 410,
                "CAMPAIGN_NOT_ACTIVE": 400,
                "INTEGRATION_ERROR": 502,
            }
            status_code = status_map.get(exc.error_code, 500)
            return JSONResponse(
                status_code=status_code,
                content={
                    "success": False,
                    "error_code": exc.error_code,
                    "message": exc.message,
                },
            )
        except Exception as exc:
            logger.exception("unhandled_exception", path=request.url.path, error=str(exc))
            return JSONResponse(
                status_code=500,
                content={
                    "success": False,
                    "error_code": "INTERNAL_ERROR",
                    "message": "An unexpected error occurred",
                },
            )
