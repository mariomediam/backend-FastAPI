"""
Entidades del dominio Auth - Versión simplificada
"""
from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID

from src.shared.domain.entities import DomainEntity
from src.shared.domain.value_objects import Email
from src.shared.domain.events import EventTypes


class AuthSession(DomainEntity):
    """
    Sesión de autenticación simplificada.
    Representa una sesión activa de un usuario autenticado.
    """
    
    def __init__(self, user_id: UUID, email: Email, access_token: str, 
                 refresh_token: Optional[str] = None, expires_in: int = 3600):
        super().__init__()
        
        # Validaciones básicas
        if not access_token or len(access_token) < 10:
            raise ValueError("El token de acceso debe tener al menos 10 caracteres")
        
        self.user_id = user_id
        self.email = email
        self.access_token = access_token
        self.refresh_token = refresh_token
        self.expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
        self.is_active = True
    
    @classmethod
    def create(cls, user_id: UUID, email_value: str, access_token: str, 
               refresh_token: Optional[str] = None) -> 'AuthSession':
        """
        Método factory para crear una sesión de autenticación.
        Crea la sesión y genera un evento automáticamente.
        """
        email = Email(email_value)
        
        session = cls(user_id, email, access_token, refresh_token)
        
        # Añadir evento de sesión creada
        session.add_event(EventTypes.SESSION_CREATED, {
            "session_id": str(session.id),
            "user_id": str(session.user_id),
            "email": session.email.value,
            "expires_at": session.expires_at.isoformat()
        })
        
        return session
    
    def is_expired(self) -> bool:
        """Verifica si la sesión ha expirado"""
        return datetime.utcnow() > self.expires_at
    
    def refresh_session(self, new_access_token: str, expires_in: int = 3600) -> None:
        """Renueva la sesión con un nuevo token"""
        if self.is_expired():
            raise ValueError("No se puede renovar una sesión expirada")
        
        old_token = self.access_token
        self.access_token = new_access_token
        self.expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
        self.update_timestamp()
        
        # Añadir evento de renovación
        self.add_event(EventTypes.SESSION_CREATED, {  # Reutilizamos el mismo tipo
            "session_id": str(self.id),
            "user_id": str(self.user_id),
            "action": "refreshed",
            "old_token_prefix": old_token[:10] + "...",
            "new_expires_at": self.expires_at.isoformat()
        })
    
    def revoke(self) -> None:
        """Revoca la sesión (logout)"""
        self.is_active = False
        self.update_timestamp()
        
        self.add_event("session_revoked", {
            "session_id": str(self.id),
            "user_id": str(self.user_id),
            "revoked_at": datetime.utcnow().isoformat()
        })
    
    def to_dict(self) -> dict:
        """Convierte la sesión a diccionario para APIs"""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "email": self.email.value,
            "access_token": self.access_token,
            "refresh_token": self.refresh_token,
            "expires_at": self.expires_at.isoformat(),
            "is_active": self.is_active,
            "is_expired": self.is_expired(),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }


