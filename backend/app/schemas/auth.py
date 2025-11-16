from datetime import datetime

from pydantic import BaseModel

from .user import UserRead


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class AuthResponse(BaseModel):
    user: UserRead
    token: TokenResponse


class RefreshTokenRequest(BaseModel):
    refresh_token: str
    device_id: str | None = None


class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    user: UserRead


class HealthResponse(BaseModel):
    status: str
    version: str
    uptime_seconds: float
    device: str | None = None


class SessionCreate(BaseModel):
    token: str
    expires_at: datetime
