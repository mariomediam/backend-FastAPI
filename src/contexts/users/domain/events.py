"""
Eventos del dominio de usuarios
"""
from typing import Any, Dict, Optional
from uuid import UUID

from src.shared.domain.events import DomainEvent, IntegrationEvent


class UserCreatedEvent(DomainEvent):
    """Evento disparado cuando se crea un usuario"""
    
    def __init__(self, user_id: UUID, name: str, email: str):
        super().__init__()
        self.user_id = user_id
        self.name = name
        self.email = email
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "event_id": str(self.event_id),
            "occurred_on": self.occurred_on.isoformat(),
            "user_id": str(self.user_id),
            "name": self.name,
            "email": self.email,
            "event_type": "UserCreated"
        }


class UserUpdatedEvent(DomainEvent):
    """Evento disparado cuando se actualiza un usuario"""
    
    def __init__(
        self, 
        user_id: UUID, 
        old_name: Optional[str] = None,
        new_name: Optional[str] = None,
        old_email: Optional[str] = None,
        new_email: Optional[str] = None
    ):
        super().__init__()
        self.user_id = user_id
        self.old_name = old_name
        self.new_name = new_name
        self.old_email = old_email
        self.new_email = new_email
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "event_id": str(self.event_id),
            "occurred_on": self.occurred_on.isoformat(),
            "user_id": str(self.user_id),
            "old_name": self.old_name,
            "new_name": self.new_name,
            "old_email": self.old_email,
            "new_email": self.new_email,
            "event_type": "UserUpdated"
        }


class UserCreatedIntegrationEvent(IntegrationEvent):
    """Evento de integración para comunicar la creación de usuario a otros contexts"""
    
    def __init__(self, user_id: UUID, name: str, email: str):
        super().__init__()
        self.user_id = user_id
        self.name = name
        self.email = email
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "event_id": str(self.event_id),
            "occurred_on": self.occurred_on.isoformat(),
            "user_id": str(self.user_id),
            "name": self.name,
            "email": self.email,
            "event_type": "UserCreatedIntegration"
        }
