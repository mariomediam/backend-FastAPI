"""
Pruebas para entidades base
"""
import pytest
from datetime import datetime
from uuid import uuid4

from src.shared.domain.entities import Entity, AggregateRoot
from src.shared.domain.events import DomainEvent


class TestDomainEvent(DomainEvent):
    """Evento de prueba"""
    message: str
    
    def to_dict(self):
        return {"message": self.message}


class TestEntity(Entity):
    """Entidad de prueba"""
    name: str


class TestAggregateRoot(AggregateRoot):
    """Aggregate Root de prueba"""
    name: str


class TestEntityClass:
    """Pruebas para la clase Entity"""
    
    def test_entity_creation_with_auto_id(self):
        """Prueba creación de entidad con ID automático"""
        entity = TestEntity(name="Test Entity")
        assert entity.id is not None
        assert entity.name == "Test Entity"
    
    def test_entity_creation_with_custom_id(self):
        """Prueba creación de entidad con ID personalizado"""
        custom_id = uuid4()
        entity = TestEntity(id=custom_id, name="Test Entity")
        assert entity.id == custom_id
    
    def test_entity_equality_by_id(self):
        """Prueba igualdad de entidades por ID"""
        id1 = uuid4()
        entity1 = TestEntity(id=id1, name="Entity 1")
        entity2 = TestEntity(id=id1, name="Entity 2")  # Diferente nombre, mismo ID
        entity3 = TestEntity(id=uuid4(), name="Entity 1")  # Mismo nombre, diferente ID
        
        assert entity1 == entity2  # Mismo ID
        assert entity1 != entity3  # Diferente ID
    
    def test_entity_hash_by_id(self):
        """Prueba hash de entidades por ID"""
        id1 = uuid4()
        entity1 = TestEntity(id=id1, name="Entity 1")
        entity2 = TestEntity(id=id1, name="Entity 2")
        
        assert hash(entity1) == hash(entity2)
        assert len({entity1, entity2}) == 1  # Set con entidades iguales


class TestAggregateRootClass:
    """Pruebas para la clase AggregateRoot"""
    
    def test_aggregate_root_creation(self):
        """Prueba creación de aggregate root"""
        aggregate = TestAggregateRoot(name="Test Aggregate")
        assert aggregate.id is not None
        assert aggregate.name == "Test Aggregate"
        assert isinstance(aggregate.created_at, datetime)
        assert isinstance(aggregate.updated_at, datetime)
        assert len(aggregate.get_domain_events()) == 0
    
    def test_add_domain_event(self):
        """Prueba añadir evento de dominio"""
        aggregate = TestAggregateRoot(name="Test Aggregate")
        event = TestDomainEvent(message="Test event")
        
        aggregate.add_domain_event(event)
        
        events = aggregate.get_domain_events()
        assert len(events) == 1
        assert events[0] == event
    
    def test_clear_domain_events(self):
        """Prueba limpiar eventos de dominio"""
        aggregate = TestAggregateRoot(name="Test Aggregate")
        event1 = TestDomainEvent(message="Event 1")
        event2 = TestDomainEvent(message="Event 2")
        
        aggregate.add_domain_event(event1)
        aggregate.add_domain_event(event2)
        assert len(aggregate.get_domain_events()) == 2
        
        aggregate.clear_domain_events()
        assert len(aggregate.get_domain_events()) == 0
    
    def test_mark_as_updated(self):
        """Prueba marcar como actualizado"""
        aggregate = TestAggregateRoot(name="Test Aggregate")
        original_updated_at = aggregate.updated_at
        
        # Esperar un poco para que el timestamp sea diferente
        import time
        time.sleep(0.01)
        
        aggregate.mark_as_updated()
        assert aggregate.updated_at > original_updated_at
    
    def test_get_domain_events_returns_copy(self):
        """Prueba que get_domain_events retorna una copia"""
        aggregate = TestAggregateRoot(name="Test Aggregate")
        event = TestDomainEvent(message="Test event")
        
        aggregate.add_domain_event(event)
        events = aggregate.get_domain_events()
        events.clear()  # Modificar la copia
        
        # El original no debe verse afectado
        assert len(aggregate.get_domain_events()) == 1
