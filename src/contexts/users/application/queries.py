"""
Queries del contexto de usuarios
"""
from uuid import UUID

from src.shared.application.cqrs import Query


class GetUserByIdQuery(Query):
    """Query para obtener un usuario por ID"""
    
    def __init__(self, user_id: UUID):
        self.user_id = user_id


class GetUserByEmailQuery(Query):
    """Query para obtener un usuario por email"""
    
    def __init__(self, email: str):
        self.email = email
