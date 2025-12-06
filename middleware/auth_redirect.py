from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import RedirectResponse

class AuthRedirectMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        protected_paths = ["/dashboard"]
        token = request.cookies.get("access_token") or request.headers.get("Authorization")

        if any(request.url.path.startswith(p) for p in protected_paths) and not token:
            return RedirectResponse(url="/login")
        return await call_next(request)
