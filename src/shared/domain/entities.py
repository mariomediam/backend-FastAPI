"""
Entidades base del dominio
"""
from abc import ABC
from dataclasses import dataclass, field
from datetime import datetime
from typing import List
from uuid import UUID, uuid4

from .events import DomainEvent


@dataclass
class Entity(ABC):
    """Entidad base con identidad única"""
    id: UUID = field(default_factory=uuid4)
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Entity):
            return False
        return self.id == other.id
    
    def __hash__(self) -> int:
        return hash(self.id)


@dataclass
class AggregateRoot(Entity):
    """Raíz de agregado que maneja eventos del dominio"""
    _domain_events: List[DomainEvent] = field(default_factory=list, init=False)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    
    def add_domain_event(self, event: DomainEvent) -> None:
        """Añade un evento del dominio"""
        self._domain_events.append(event)
    
    def clear_domain_events(self) -> None:
        """Limpia los eventos del dominio"""
        self._domain_events.clear()
    
    def get_domain_events(self) -> List[DomainEvent]:
        """Obtiene los eventos del dominio"""
        return self._domain_events.copy()
    
    def mark_as_updated(self) -> None:
        """Marca la entidad como actualizada"""
        self.updated_at = datetime.utcnow()
