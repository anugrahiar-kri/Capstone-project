"""
Request-ID middleware for correlation tracking.
Binds a unique request ID to each HTTP request and returns it in response headers.
"""
import uuid
from typing import Callable, Coroutine, Any
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from starlette.types import ASGIApp, Receive, Scope, Send
import structlog
from contextvars import ContextVar

# Context variable to store request ID
request_id_var: ContextVar[str] = ContextVar("request_id", default="")

logger = structlog.get_logger("app.middleware")


class RequestIDMiddleware(BaseHTTPMiddleware):
    """
    Middleware to generate and propagate request IDs.
    
    - Checks for X-Request-ID header
    - Generates a UUID if not provided
    - Binds to structlog context
    - Returns X-Request-ID in response
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Get or generate request ID
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        
        # Store in context variable
        request_id_var.set(request_id)
        
        # Bind to structlog context
        structlog.contextvars.bind_contextvars(request_id=request_id)
        
        logger.info(
            "request_started",
            method=request.method,
            path=request.url.path,
            client=request.client[0] if request.client else "unknown",
        )
        
        try:
            response = await call_next(request)
        finally:
            # Clear context after request
            structlog.contextvars.clear_contextvars()
        
        # Add X-Request-ID to response headers
        response.headers["X-Request-ID"] = request_id
        
        return response
