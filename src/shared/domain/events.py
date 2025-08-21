"""
Eventos del dominio compartidos entre contexts
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict
from uuid import UUID, uuid4


@dataclass
class DomainEvent(ABC):
    """Evento base del dominio"""
    event_id: UUID = field(default_factory=uuid4)
    occurred_on: datetime = field(default_factory=datetime.utcnow)
    
    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """Convierte el evento a diccionario"""
        pass


@dataclass
class IntegrationEvent(ABC):
    """Evento de integración para comunicación entre contexts"""
    event_id: UUID = field(default_factory=uuid4)
    occurred_on: datetime = field(default_factory=datetime.utcnow)
    
    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """Convierte el evento a diccionario"""
        pass
