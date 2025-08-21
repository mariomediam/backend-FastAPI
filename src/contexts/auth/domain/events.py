"""
Eventos del dominio de autenticación
"""
from datetime import datetime
from typing import Any, Dict
from uuid import UUID

from src.shared.domain.events import DomainEvent, IntegrationEvent


class UserAuthenticatedEvent(DomainEvent):
    """Evento disparado cuando un usuario se autentica"""
    
    def __init__(self, user_id: UUID, email: str, session_id: UUID):
        super().__init__()
        self.user_id = user_id
        self.email = email
        self.session_id = session_id
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "event_id": str(self.event_id),
            "occurred_on": self.occurred_on.isoformat(),
            "user_id": str(self.user_id),
            "email": self.email,
            "session_id": str(self.session_id),
            "event_type": "UserAuthenticated"
        }


class TokenRefreshedEvent(DomainEvent):
    """Evento disparado cuando se refresca un token"""
    
    def __init__(self, user_id: UUID, session_id: UUID, new_expires_at: datetime):
        super().__init__()
        self.user_id = user_id
        self.session_id = session_id
        self.new_expires_at = new_expires_at
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "event_id": str(self.event_id),
            "occurred_on": self.occurred_on.isoformat(),
            "user_id": str(self.user_id),
            "session_id": str(self.session_id),
            "new_expires_at": self.new_expires_at.isoformat(),
            "event_type": "TokenRefreshed"
        }


class UserLoggedOutEvent(DomainEvent):
    """Evento disparado cuando un usuario cierra sesión"""
    
    def __init__(self, user_id: UUID, session_id: UUID):
        super().__init__()
        self.user_id = user_id
        self.session_id = session_id
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "event_id": str(self.event_id),
            "occurred_on": self.occurred_on.isoformat(),
            "user_id": str(self.user_id),
            "session_id": str(self.session_id),
            "event_type": "UserLoggedOut"
        }
