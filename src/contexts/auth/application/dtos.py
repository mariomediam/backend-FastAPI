"""
DTOs del contexto de autenticación
"""
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass
class AuthTokenDto:
    """DTO para tokens de autenticación"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_at: datetime = None
    user_id: UUID = None


@dataclass
class AuthUserDto:
    """DTO para usuario autenticado"""
    user_id: UUID
    email: str
    name: str
    session_id: UUID
