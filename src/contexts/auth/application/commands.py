"""
Comandos del contexto de autenticación
"""
from uuid import UUID

from src.shared.application.cqrs import Command


class AuthenticateUserCommand(Command):
    """Comando para autenticar un usuario"""
    
    def __init__(self, email: str, password: str):
        self.email = email
        self.password = password


class RefreshTokenCommand(Command):
    """Comando para refrescar un token"""
    
    def __init__(self, refresh_token: str):
        self.refresh_token = refresh_token


class LogoutUserCommand(Command):
    """Comando para cerrar sesión de usuario"""
    
    def __init__(self, user_id: UUID, session_id: UUID):
        self.user_id = user_id
        self.session_id = session_id
