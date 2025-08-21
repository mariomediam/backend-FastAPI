"""
Comandos del contexto de autenticación
"""
from dataclasses import dataclass
from uuid import UUID

from src.shared.application.cqrs import Command


@dataclass
class AuthenticateUserCommand(Command):
    """Comando para autenticar un usuario"""
    email: str
    password: str


@dataclass
class RefreshTokenCommand(Command):
    """Comando para refrescar un token"""
    refresh_token: str


@dataclass
class LogoutUserCommand(Command):
    """Comando para cerrar sesión de usuario"""
    user_id: UUID
    session_id: UUID
