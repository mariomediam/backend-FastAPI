"""
Queries del contexto de usuarios
"""
from dataclasses import dataclass
from uuid import UUID

from src.shared.application.cqrs import Query


@dataclass
class GetUserByIdQuery(Query):
    """Query para obtener un usuario por ID"""
    user_id: UUID


@dataclass
class GetUserByEmailQuery(Query):
    """Query para obtener un usuario por email"""
    email: str
