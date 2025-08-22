"""
Entidades base del dominio - Versión Simplificada para Junior Developers
"""
from datetime import datetime
from typing import List
from uuid import UUID, uuid4


class BaseEntity:
    """
    Entidad base simple con identidad única.
    Todas las entidades del dominio heredan de esta clase.
    """
    
    def __init__(self):
        self.id: UUID = uuid4()  # ID único automático
        self.created_at: datetime = datetime.utcnow()
        self.updated_at: datetime = datetime.utcnow()
    
    def __eq__(self, other) -> bool:
        """Dos entidades son iguales si tienen el mismo ID"""
        if not isinstance(other, BaseEntity):
            return False
        return self.id == other.id
    
    def __hash__(self) -> int:
        """Permite usar entidades en sets y como keys de diccionarios"""
        return hash(self.id)
    
    def update_timestamp(self) -> None:
        """Actualiza el timestamp de modificación"""
        self.updated_at = datetime.utcnow()


class DomainEntity(BaseEntity):
    """
    Entidad del dominio que puede generar eventos.
    Simplificado para ser fácil de entender.
    """
    
    def __init__(self):
        super().__init__()
        self.events: List[dict] = []  # Lista simple de eventos
    
    def add_event(self, event_type: str, event_data: dict) -> None:
        """Añade un evento simple al dominio"""
        event = {
            "type": event_type,
            "data": event_data,
            "occurred_at": datetime.utcnow().isoformat(),
            "entity_id": str(self.id)
        }
        self.events.append(event)
    
    def get_events(self) -> List[dict]:
        """Obtiene todos los eventos pendientes"""
        return self.events.copy()
    
    def clear_events(self) -> None:
        """Limpia los eventos después de procesarlos"""
        self.events.clear()
