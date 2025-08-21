"""
Pruebas para entidades del dominio de usuarios
"""
import pytest
from uuid import uuid4

from src.shared.domain.value_objects import Email, Password
from src.contexts.users.domain.entities import User
from src.contexts.users.domain.events import UserCreatedEvent, UserUpdatedEvent


class TestUser:
    """Pruebas para la entidad User"""
    
    def test_user_create_factory_method(self):
        """Prueba el factory method create"""
        user = User.create(
            name="Juan Pérez",
            email_value="juan@example.com",
            hashed_password="$2b$12$hashed_password"
        )
        
        assert user.name == "Juan Pérez"
        assert user.email.value == "juan@example.com"
        assert user.password.hashed_value == "$2b$12$hashed_password"
        assert user.is_active is True
        assert user.id is not None
        
        # Verificar que se generó el evento
        events = user.get_domain_events()
        assert len(events) == 1
        assert isinstance(events[0], UserCreatedEvent)
        assert events[0].user_id == user.id
        assert events[0].name == user.name
        assert events[0].email == user.email.value
    
    def test_user_direct_creation(self):
        """Prueba creación directa de usuario"""
        email = Email("test@example.com")
        password = Password("$2b$12$hashed_password")
        
        user = User(
            name="Test User",
            email=email,
            password=password
        )
        
        assert user.name == "Test User"
        assert user.email == email
        assert user.password == password
        assert user.is_active is True
    
    def test_user_name_validation_too_short(self):
        """Prueba validación de nombre muy corto"""
        with pytest.raises(ValueError, match="User name must be at least 2 characters long"):
            User.create(
                name="A",
                email_value="test@example.com",
                hashed_password="$2b$12$hashed_password"
            )
    
    def test_user_name_validation_empty(self):
        """Prueba validación de nombre vacío"""
        with pytest.raises(ValueError, match="User name must be at least 2 characters long"):
            User.create(
                name="",
                email_value="test@example.com",
                hashed_password="$2b$12$hashed_password"
            )
    
    def test_user_name_validation_whitespace_only(self):
        """Prueba validación de nombre solo con espacios"""
        with pytest.raises(ValueError, match="User name must be at least 2 characters long"):
            User.create(
                name="   ",
                email_value="test@example.com",
                hashed_password="$2b$12$hashed_password"
            )
    
    def test_update_name_success(self):
        """Prueba actualización exitosa de nombre"""
        user = User.create(
            name="Juan Pérez",
            email_value="juan@example.com",
            hashed_password="$2b$12$hashed_password"
        )
        user.clear_domain_events()  # Limpiar eventos de creación
        
        user.update_name("Juan Carlos Pérez")
        
        assert user.name == "Juan Carlos Pérez"
        
        # Verificar evento generado
        events = user.get_domain_events()
        assert len(events) == 1
        assert isinstance(events[0], UserUpdatedEvent)
        assert events[0].old_name == "Juan Pérez"
        assert events[0].new_name == "Juan Carlos Pérez"
    
    def test_update_name_validation_error(self):
        """Prueba error de validación al actualizar nombre"""
        user = User.create(
            name="Juan Pérez",
            email_value="juan@example.com",
            hashed_password="$2b$12$hashed_password"
        )
        
        with pytest.raises(ValueError, match="User name must be at least 2 characters long"):
            user.update_name("A")
    
    def test_update_email_success(self):
        """Prueba actualización exitosa de email"""
        user = User.create(
            name="Juan Pérez",
            email_value="juan@example.com",
            hashed_password="$2b$12$hashed_password"
        )
        user.clear_domain_events()  # Limpiar eventos de creación
        
        user.update_email("juan.perez@newdomain.com")
        
        assert user.email.value == "juan.perez@newdomain.com"
        
        # Verificar evento generado
        events = user.get_domain_events()
        assert len(events) == 1
        assert isinstance(events[0], UserUpdatedEvent)
        assert events[0].old_email == "juan@example.com"
        assert events[0].new_email == "juan.perez@newdomain.com"
    
    def test_update_email_validation_error(self):
        """Prueba error de validación al actualizar email"""
        user = User.create(
            name="Juan Pérez",
            email_value="juan@example.com",
            hashed_password="$2b$12$hashed_password"
        )
        
        with pytest.raises(ValueError, match="Invalid email format"):
            user.update_email("invalid-email")
    
    def test_deactivate_user(self):
        """Prueba desactivación de usuario"""
        user = User.create(
            name="Juan Pérez",
            email_value="juan@example.com",
            hashed_password="$2b$12$hashed_password"
        )
        
        assert user.is_active is True
        user.deactivate()
        assert user.is_active is False
    
    def test_activate_user(self):
        """Prueba activación de usuario"""
        user = User.create(
            name="Juan Pérez",
            email_value="juan@example.com",
            hashed_password="$2b$12$hashed_password"
        )
        
        user.deactivate()
        assert user.is_active is False
        
        user.activate()
        assert user.is_active is True
    
    def test_user_name_trimming(self):
        """Prueba que se eliminan espacios en blanco del nombre"""
        user = User.create(
            name="  Juan Pérez  ",
            email_value="juan@example.com",
            hashed_password="$2b$12$hashed_password"
        )
        
        assert user.name == "Juan Pérez"
