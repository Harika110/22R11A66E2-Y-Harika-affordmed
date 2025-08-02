from starlette.middleware.base import BaseHTTPMiddleware
import time

class RequestLoggerMiddleware(BaseHTTPMiddleware):
    """Logs the HTTP method, path, status code, and execution time for each request."""

    async def dispatch(self, request, call_next):
        start_time = time.time()
        response = await call_next(request)
        elapsed_time = round(time.time() - start_time, 4)

        log_msg = f"{request.method} {request.url.path} -> {response.status_code} [{elapsed_time}s]"
        print(log_msg)  # Custom console log
        return response
