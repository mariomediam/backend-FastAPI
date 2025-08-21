"""
Esquemas de Pydantic para la API
"""
from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field


# Esquemas para usuarios
class CreateUserRequest(BaseModel):
    """Esquema para crear usuario"""
    name: str = Field(..., min_length=2, max_length=255)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


class UserResponse(BaseModel):
    """Esquema para respuesta de usuario"""
    id: UUID
    name: str
    email: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Esquemas para autenticación
class LoginRequest(BaseModel):
    """Esquema para login"""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Esquema para respuesta de token"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_at: datetime
    user_id: UUID


class RefreshTokenRequest(BaseModel):
    """Esquema para refrescar token"""
    refresh_token: str


# Esquemas generales
class SuccessResponse(BaseModel):
    """Esquema para respuesta exitosa"""
    message: str
    data: Optional[dict] = None


class ErrorResponse(BaseModel):
    """Esquema para respuesta de error"""
    error: str
    detail: Optional[str] = None
    status_code: int
