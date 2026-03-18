from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from app.auth.jwt_handler import authenticate_user, create_access_token

router = APIRouter(prefix="/auth", tags=["Auth"])

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in_minutes: int
    username: str

@router.post("/login", response_model=LoginResponse)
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

@router.get("/demo-credentials")
async def demo_credentials():
    return {
        "username": "demo",
        "password": "demo123",
    }