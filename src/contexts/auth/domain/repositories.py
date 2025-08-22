"""
Repositorio de autenticación simplificado - Para Junior Developers
"""
from typing import Optional, List
from uuid import UUID
from .entities import AuthSession


class AuthSessionRepository:
    """
    Interfaz simple del repositorio de sesiones de autenticación.
    Define qué operaciones podemos hacer con sesiones en la base de datos.
    """
    
    async def save(self, session: AuthSession) -> AuthSession:
        """
        Guarda una sesión en la base de datos.
        Si es nueva, la crea. Si existe, la actualiza.
        """
        raise NotImplementedError("Debe ser implementado por la clase hija")
    
    async def find_by_id(self, session_id: UUID) -> Optional[AuthSession]:
        """Busca una sesión por su ID único"""
        raise NotImplementedError("Debe ser implementado por la clase hija")
    
    async def find_by_access_token(self, access_token: str) -> Optional[AuthSession]:
        """Busca una sesión por su token de acceso"""
        raise NotImplementedError("Debe ser implementado por la clase hija")
    
    async def find_active_sessions_by_user(self, user_id: UUID) -> List[AuthSession]:
        """Obtiene todas las sesiones activas de un usuario"""
        raise NotImplementedError("Debe ser implementado por la clase hija")
    
    async def revoke_all_user_sessions(self, user_id: UUID) -> int:
        """Revoca todas las sesiones de un usuario (logout global)"""
        raise NotImplementedError("Debe ser implementado por la clase hija")
    
    async def delete_expired_sessions(self) -> int:
        """Elimina sesiones expiradas (limpieza automática)"""
        raise NotImplementedError("Debe ser implementado por la clase hija")


