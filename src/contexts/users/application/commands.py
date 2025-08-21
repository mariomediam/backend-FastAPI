"""
Comandos del contexto de usuarios
"""
from dataclasses import dataclass
from uuid import UUID

from src.shared.application.cqrs import Command


@dataclass
class CreateUserCommand(Command):
    """Comando para crear un usuario"""
    name: str
    email: str
    password: str


@dataclass
class UpdateUserCommand(Command):
    """Comando para actualizar un usuario"""
    user_id: UUID
    name: str
    email: str


@dataclass
class DeleteUserCommand(Command):
    """Comando para eliminar un usuario"""
    user_id: UUID
