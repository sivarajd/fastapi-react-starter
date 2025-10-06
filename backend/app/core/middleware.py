import time
import uuid
import logging
from typing import Callable
from fastapi import Request, Response, HTTPException
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.status import HTTP_500_INTERNAL_SERVER_ERROR

logger = logging.getLogger(__name__)

class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        try:
            response = await call_next(request)
            return response
        except HTTPException:
            raise
        except Exception as exc:
            request_id = str(uuid.uuid4())
            logger.error(
                f"Unhandled exception - request_id: {request_id}, path: {request.url.path}, method: {request.method}",
                exc_info=exc,
            )
            return JSONResponse(
                status_code=HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "detail": "Internal server error",
                    "request_id": request_id,
                },
            )

class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()
        request_id = str(uuid.uuid4())
        
        # Add request ID to request state
        request.state.request_id = request_id
        
        logger.info(
            f"Request started - request_id: {request_id}, method: {request.method}, path: {request.url.path}, query_params: {request.query_params}"
        )
        
        response = await call_next(request)
        
        process_time = time.time() - start_time
        logger.info(
            f"Request completed - request_id: {request_id}, method: {request.method}, path: {request.url.path}, status_code: {response.status_code}, process_time: {process_time:.3f}s"
        )
        
        response.headers["X-Request-ID"] = request_id
        return response