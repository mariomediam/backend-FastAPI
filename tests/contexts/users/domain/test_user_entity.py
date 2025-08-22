"""
Tests para la entidad User - Versión simplificada para Junior Developers
"""
import pytest
from datetime import datetime
from uuid import uuid4

from src.contexts.users.domain.entities import User
from src.shared.domain.value_objects import Email, HashedPassword
from src.shared.domain.events import EventTypes


class TestUserEntity:
    """Tests para la entidad User"""
    
    def test_create_user_with_valid_data(self):
        """Test: Crear usuario con datos válidos"""
        # Arrange
        name = "Mario García"
        email = "mario@test.com"
        hashed_password = "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj"
        
        # Act
        user = User.create(name, email, hashed_password)
        
        # Assert
        assert user.name == name
        assert user.email.value == email
        assert user.password.hashed_value == hashed_password
        assert user.is_active is True
        assert isinstance(user.created_at, datetime)
        assert isinstance(user.updated_at, datetime)
        assert len(user.get_events()) == 1
        
        # Verificar evento
        events = user.get_events()
        event = events[0]
        assert event["type"] == EventTypes.USER_CREATED
        assert event["data"]["name"] == name
        assert event["data"]["email"] == email
    
    def test_create_user_with_invalid_name(self):
        """Test: Error al crear usuario con nombre inválido"""
        with pytest.raises(ValueError, match="El nombre debe tener al menos 2 caracteres"):
            User.create("A", "test@example.com", "$2b$12$validhash123456")
    
    def test_create_user_with_empty_name(self):
        """Test: Error al crear usuario con nombre vacío"""
        with pytest.raises(ValueError, match="El nombre debe tener al menos 2 caracteres"):
            User.create("", "test@example.com", "$2b$12$validhash123456")
    
    def test_create_user_with_invalid_email(self):
        """Test: Error al crear usuario con email inválido"""
        with pytest.raises(ValueError, match="Email inválido"):
            User.create("Mario García", "invalid-email", "$2b$12$validhash123456")
    
    def test_update_user_name(self):
        """Test: Actualizar nombre de usuario"""
        # Arrange
        user = User.create("Mario García", "mario@test.com", "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj")
        user.clear_events()  # Limpiar eventos de creación
        new_name = "Mario García López"
        
        # Act
        user.update_name(new_name)
        
        # Assert
        assert user.name == new_name
        assert len(user.get_events()) == 1
        
        # Verificar evento
        events = user.get_events()
        event = events[0]
        assert event["type"] == EventTypes.USER_UPDATED
        assert event["data"]["field"] == "name"
        assert event["data"]["old_value"] == "Mario García"
        assert event["data"]["new_value"] == new_name
    
    def test_update_user_name_with_invalid_name(self):
        """Test: Error al actualizar con nombre inválido"""
        user = User.create("Mario García", "mario@test.com", "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj")
        
        with pytest.raises(ValueError, match="El nombre debe tener al menos 2 caracteres"):
            user.update_name("A")
    
    def test_deactivate_user(self):
        """Test: Desactivar usuario"""
        # Arrange
        user = User.create("Mario García", "mario@test.com", "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj")
        user.clear_events()
        
        # Act
        user.deactivate()
        
        # Assert
        assert user.is_active is False
        assert len(user.get_events()) == 1
        
        # Verificar evento
        events = user.get_events()
        event = events[0]
        assert event["type"] == EventTypes.USER_UPDATED
        assert event["data"]["field"] == "is_active"
        assert event["data"]["old_value"] is True
        assert event["data"]["new_value"] is False
    
    def test_activate_user(self):
        """Test: Activar usuario desactivado"""
        # Arrange
        user = User.create("Mario García", "mario@test.com", "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj")
        user.deactivate()
        user.clear_events()
        
        # Act
        user.activate()
        
        # Assert
        assert user.is_active is True
        assert len(user.get_events()) == 1
    
    def test_deactivate_already_inactive_user(self):
        """Test: Desactivar usuario ya inactivo no genera eventos"""
        # Arrange
        user = User.create("Mario García", "mario@test.com", "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj")
        user.deactivate()
        user.clear_events()
        
        # Act
        user.deactivate()
        
        # Assert
        assert user.is_active is False
        assert len(user.get_events()) == 0  # No debe generar evento
    
    def test_to_dict(self):
        """Test: Conversión de usuario a diccionario"""
        # Arrange
        user = User.create("Mario García", "mario@test.com", "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj")
        
        # Act
        user_dict = user.to_dict()
        
        # Assert
        expected_keys = ["id", "name", "email", "is_active", "created_at", "updated_at"]
        for key in expected_keys:
            assert key in user_dict
        
        assert user_dict["name"] == "Mario García"
        assert user_dict["email"] == "mario@test.com"
        assert user_dict["is_active"] is True
    
    def test_user_equality(self):
        """Test: Dos usuarios son iguales si tienen el mismo ID"""
        # Arrange
        user1 = User.create("Mario García", "mario@test.com", "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj")
        user2 = User.create("Ana López", "ana@test.com", "$2b$12$DifferentHashValue123456789012345678")
        user3 = User.create("Mario García", "mario@test.com", "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj")
        user3.id = user1.id  # Mismo ID
        
        # Act & Assert
        assert user1 != user2  # Diferentes IDs
        assert user1 == user3   # Mismo ID
        assert hash(user1) == hash(user3)  # Mismo hash
