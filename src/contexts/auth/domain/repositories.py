"""
Interfaces de repositorios del dominio de autenticación
"""
from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from .entities import AuthSession


class AuthSessionRepository(ABC):
    """Interfaz del repositorio de sesiones de autenticación"""
    
    @abstractmethod
    async def save(self, session: AuthSession) -> AuthSession:
        """Guarda una sesión de autenticación"""
        pass
    
    @abstractmethod
    async def find_by_id(self, session_id: UUID) -> Optional[AuthSession]:
        """Busca una sesión por ID"""
        pass
    
    @abstractmethod
    async def find_by_user_id(self, user_id: UUID) -> Optional[AuthSession]:
        """Busca una sesión activa por ID de usuario"""
        pass
    
    @abstractmethod
    async def find_by_access_token(self, access_token: str) -> Optional[AuthSession]:
        """Busca una sesión por token de acceso"""
        pass
    
    @abstractmethod
    async def invalidate_user_sessions(self, user_id: UUID) -> bool:
        """Invalida todas las sesiones de un usuario"""
        pass
    
    @abstractmethod
    async def delete_expired_sessions(self) -> int:
        """Elimina sesiones expiradas"""
        pass
