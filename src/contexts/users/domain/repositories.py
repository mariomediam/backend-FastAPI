"""
Interfaces de repositorios del dominio de usuarios
"""
from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from .entities import User


class UserRepository(ABC):
    """Interfaz del repositorio de usuarios"""
    
    @abstractmethod
    async def save(self, user: User) -> User:
        """Guarda un usuario"""
        pass
    
    @abstractmethod
    async def find_by_id(self, user_id: UUID) -> Optional[User]:
        """Busca un usuario por ID"""
        pass
    
    @abstractmethod
    async def find_by_email(self, email: str) -> Optional[User]:
        """Busca un usuario por email"""
        pass
    
    @abstractmethod
    async def exists_by_email(self, email: str) -> bool:
        """Verifica si existe un usuario con el email dado"""
        pass
    
    @abstractmethod
    async def delete(self, user_id: UUID) -> bool:
        """Elimina un usuario"""
        pass
