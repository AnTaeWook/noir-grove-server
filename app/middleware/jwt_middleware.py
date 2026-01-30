from fastapi import Request, HTTPException, Depends
from starlette.middleware.base import BaseHTTPMiddleware
from app.utils.jwt import decode_token

class JWTMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path in ["/auth/register", "/auth/login", "/auth/refresh", "/docs", "/openapi.json", "/health"]:
            return await call_next(request)
        
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Missing or invalid token")
        
        token = auth_header.split(" ")[1]
        try:
            payload = decode_token(token)
            request.state.user_id = payload["user_id"]
            request.state.user_type = payload["user_type"]
        except Exception:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        
        return await call_next(request)

def get_current_user(request: Request) -> dict:
    if not hasattr(request.state, 'user_id'):
        raise HTTPException(status_code=401, detail="Authentication required")
    
    return {
        "user_id": request.state.user_id,
        "user_type": request.state.user_type
    }
