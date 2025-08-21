"""
Eventos del dominio de autenticación
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict
from uuid import UUID

from src.shared.domain.events import DomainEvent, IntegrationEvent


@dataclass
class UserAuthenticatedEvent(DomainEvent):
    """Evento disparado cuando un usuario se autentica"""
    user_id: UUID
    email: str
    session_id: UUID
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "event_id": str(self.event_id),
            "occurred_on": self.occurred_on.isoformat(),
            "user_id": str(self.user_id),
            "email": self.email,
            "session_id": str(self.session_id),
            "event_type": "UserAuthenticated"
        }


@dataclass
class TokenRefreshedEvent(DomainEvent):
    """Evento disparado cuando se refresca un token"""
    user_id: UUID
    session_id: UUID
    new_expires_at: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "event_id": str(self.event_id),
            "occurred_on": self.occurred_on.isoformat(),
            "user_id": str(self.user_id),
            "session_id": str(self.session_id),
            "new_expires_at": self.new_expires_at.isoformat(),
            "event_type": "TokenRefreshed"
        }


@dataclass
class UserLoggedOutEvent(DomainEvent):
    """Evento disparado cuando un usuario cierra sesión"""
    user_id: UUID
    session_id: UUID
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "event_id": str(self.event_id),
            "occurred_on": self.occurred_on.isoformat(),
            "user_id": str(self.user_id),
            "session_id": str(self.session_id),
            "event_type": "UserLoggedOut"
        }
