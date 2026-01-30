from fastapi import APIRouter
from app.schemas.auth_schemas import UserRegisterRequest, UserLoginRequest, TokenResponse, RefreshTokenRequest
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=TokenResponse)
def register(request: UserRegisterRequest):
    result = AuthService.register_user(request.email, request.password, request.username, request.user_type)
    return TokenResponse(access_token=result["access_token"], refresh_token=result["refresh_token"])

@router.post("/login", response_model=TokenResponse)
def login(request: UserLoginRequest):
    result = AuthService.login_user(request.email, request.password)
    return TokenResponse(access_token=result["access_token"], refresh_token=result["refresh_token"])

@router.post("/refresh", response_model=dict)
def refresh(request: RefreshTokenRequest):
    return AuthService.refresh_token(request.refresh_token)
