from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from app.auth.jwt_handler import authenticate_user, create_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])


class LoginRequest(BaseModel):
    username: str
    password: str

    class Config:
        json_schema_extra = {
            "example": {"username": "demo", "password": "demo123"}
        }


class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in_minutes: int
    username: str


@router.post(
    "/login",
    response_model=LoginResponse,
    summary="Login and get JWT token",
    description="Use credentials to get a Bearer token for API access. Default: demo/demo123",
)
async def login(request: LoginRequest):
    user = authenticate_user(request.username, request.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token({
        "sub": user["username"],
        "role": user["role"],
    })

    return LoginResponse(
        access_token=token,
        token_type="bearer",
        expires_in_minutes=60,
        username=user["username"],
    )


@router.get(
    "/demo-credentials",
    summary="Get demo credentials",
    description="Returns demo login credentials for testing.",
)
async def demo_credentials():
    return {
        "message": "Use these credentials to login and get your JWT token.",
        "credentials": [
            {"username": "demo", "password": "demo123", "role": "user"},
            {"username": "admin", "password": "admin123", "role": "admin"},
        ],
        "usage": "POST /auth/login with the credentials above, then use the token in Authorization: Bearer <token>",
    }
