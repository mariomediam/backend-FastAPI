"""
DTOs (Data Transfer Objects) del contexto de usuarios
"""
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass
class UserDto:
    """DTO para representar un usuario"""
    id: UUID
    name: str
    email: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    @classmethod
    def from_entity(cls, user) -> 'UserDto':
        """Crea un DTO desde una entidad User"""
        return cls(
            id=user.id,
            name=user.name,
            email=user.email.value,
            is_active=user.is_active,
            created_at=user.created_at,
            updated_at=user.updated_at
        )


@dataclass
class CreateUserDto:
    """DTO para crear un usuario"""
    name: str
    email: str
    password: str
