"""
Entidades del dominio de autenticación
"""
from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID

from src.shared.domain.entities import AggregateRoot
from src.shared.domain.value_objects import Email
from .events import UserAuthenticatedEvent, TokenRefreshedEvent


class AuthSession(AggregateRoot):
    """Entidad para manejar sesiones de autenticación"""
    
    def __init__(
        self, 
        user_id: UUID, 
        email: Email, 
        access_token: str,
        refresh_token: Optional[str] = None,
        expires_at: Optional[datetime] = None,
        is_active: bool = True
    ):
        super().__init__()
        if not access_token:
            raise ValueError("Access token cannot be empty")
        
        self.user_id = user_id
        self.email = email
        self.access_token = access_token
        self.refresh_token = refresh_token
        self.is_active = is_active
        
        if not expires_at:
            # Por defecto, expira en 30 minutos
            self.expires_at = datetime.utcnow() + timedelta(minutes=30)
        else:
            self.expires_at = expires_at
    
    @classmethod
    def create(
        cls,
        user_id: UUID,
        email_value: str,
        access_token: str,
        refresh_token: Optional[str] = None,
        expires_in_minutes: int = 30
    ) -> 'AuthSession':
        """Factory method para crear una sesión de autenticación"""
        email = Email(email_value)
        expires_at = datetime.utcnow() + timedelta(minutes=expires_in_minutes)
        
        session = cls(
            user_id=user_id,
            email=email,
            access_token=access_token,
            refresh_token=refresh_token,
            expires_at=expires_at
        )
        
        # Añadir evento de dominio
        session.add_domain_event(UserAuthenticatedEvent(
            user_id=user_id,
            email=email_value,
            session_id=session.id
        ))
        
        return session
    
    def is_expired(self) -> bool:
        """Verifica si la sesión ha expirado"""
        return datetime.utcnow() > self.expires_at
    
    def refresh_session(self, new_access_token: str, expires_in_minutes: int = 30) -> None:
        """Refresca la sesión con un nuevo token"""
        if self.is_expired():
            raise ValueError("Cannot refresh expired session")
        
        self.access_token = new_access_token
        self.expires_at = datetime.utcnow() + timedelta(minutes=expires_in_minutes)
        self.mark_as_updated()
        
        # Añadir evento de dominio
        self.add_domain_event(TokenRefreshedEvent(
            user_id=self.user_id,
            session_id=self.id,
            new_expires_at=self.expires_at
        ))
    
    def invalidate(self) -> None:
        """Invalida la sesión"""
        self.is_active = False
        self.mark_as_updated()
