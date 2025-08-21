"""
Comandos del contexto de usuarios
"""
from uuid import UUID

from src.shared.application.cqrs import Command


class CreateUserCommand(Command):
    """Comando para crear un usuario"""
    
    def __init__(self, name: str, email: str, password: str):
        self.name = name
        self.email = email
        self.password = password


class UpdateUserCommand(Command):
    """Comando para actualizar un usuario"""
    
    def __init__(self, user_id: UUID, name: str, email: str):
        self.user_id = user_id
        self.name = name
        self.email = email


class DeleteUserCommand(Command):
    """Comando para eliminar un usuario"""
    
    def __init__(self, user_id: UUID):
        self.user_id = user_id
