"""
Eventos del dominio compartidos entre contexts
"""
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict
from uuid import UUID, uuid4


class DomainEvent(ABC):
    """Evento base del dominio"""
    
    def __init__(self, event_id: UUID = None, occurred_on: datetime = None):
        self.event_id = event_id or uuid4()
        self.occurred_on = occurred_on or datetime.utcnow()
    
    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """Convierte el evento a diccionario"""
        pass


class IntegrationEvent(ABC):
    """Evento de integración para comunicación entre contexts"""
    
    def __init__(self, event_id: UUID = None, occurred_on: datetime = None):
        self.event_id = event_id or uuid4()
        self.occurred_on = occurred_on or datetime.utcnow()
    
    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """Convierte el evento a diccionario"""
        pass
