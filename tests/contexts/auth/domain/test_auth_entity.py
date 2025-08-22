"""
Tests para la entidad AuthSession - Versión simplificada para Junior Developers
"""
import pytest
from datetime import datetime, timedelta
from uuid import uuid4

from src.contexts.auth.domain.entities import AuthSession
from src.shared.domain.value_objects import Email
from src.shared.domain.events import EventTypes


class TestAuthSessionEntity:
    """Tests para la entidad AuthSession"""
    
    def test_create_auth_session_with_valid_data(self):
        """Test: Crear sesión de autenticación con datos válidos"""
        # Arrange
        user_id = uuid4()
        email = "test@example.com"
        access_token = "valid_access_token_123456"
        refresh_token = "valid_refresh_token_123456"
        
        # Act
        session = AuthSession.create(user_id, email, access_token, refresh_token)
        
        # Assert
        assert session.user_id == user_id
        assert session.email.value == email
        assert session.access_token == access_token
        assert session.refresh_token == refresh_token
        assert session.is_active is True
        assert isinstance(session.expires_at, datetime)
        assert session.expires_at > datetime.utcnow()
        assert len(session.get_events()) == 1
        
        # Verificar evento
        events = session.get_events()
        event = events[0]
        assert event["type"] == EventTypes.SESSION_CREATED
        assert event["data"]["user_id"] == str(user_id)
        assert event["data"]["email"] == email
    
    def test_create_auth_session_without_refresh_token(self):
        """Test: Crear sesión sin refresh token"""
        # Arrange
        user_id = uuid4()
        email = "test@example.com"
        access_token = "valid_access_token_123456"
        
        # Act
        session = AuthSession.create(user_id, email, access_token)
        
        # Assert
        assert session.refresh_token is None
        assert session.access_token == access_token
    
    def test_create_auth_session_with_invalid_token(self):
        """Test: Error al crear sesión con token inválido"""
        user_id = uuid4()
        
        with pytest.raises(ValueError, match="El token de acceso debe tener al menos 10 caracteres"):
            AuthSession.create(user_id, "test@example.com", "short")
    
    def test_create_auth_session_with_invalid_email(self):
        """Test: Error al crear sesión con email inválido"""
        user_id = uuid4()
        
        with pytest.raises(ValueError, match="Email inválido"):
            AuthSession.create(user_id, "invalid-email", "valid_token_123456")
    
    def test_is_expired_false_for_new_session(self):
        """Test: Nueva sesión no está expirada"""
        # Arrange
        session = AuthSession.create(uuid4(), "test@example.com", "token123456")
        
        # Act & Assert
        assert session.is_expired() is False
    
    def test_is_expired_true_for_old_session(self):
        """Test: Sesión antigua está expirada"""
        # Arrange
        session = AuthSession.create(uuid4(), "test@example.com", "token123456")
        # Simular sesión expirada
        session.expires_at = datetime.utcnow() - timedelta(hours=1)
        
        # Act & Assert
        assert session.is_expired() is True
    
    def test_refresh_session(self):
        """Test: Renovar sesión con nuevo token"""
        # Arrange
        session = AuthSession.create(uuid4(), "test@example.com", "old_token_123456")
        session.clear_events()
        new_token = "new_token_789012"
        old_expires_at = session.expires_at
        
        # Act
        session.refresh_session(new_token)
        
        # Assert
        assert session.access_token == new_token
        assert session.expires_at > old_expires_at
        assert len(session.get_events()) == 1
        
        # Verificar evento
        events = session.get_events()
        event = events[0]
        assert event["type"] == EventTypes.SESSION_CREATED
        assert event["data"]["action"] == "refreshed"
    
    def test_refresh_expired_session_fails(self):
        """Test: Error al renovar sesión expirada"""
        # Arrange
        session = AuthSession.create(uuid4(), "test@example.com", "token123456")
        session.expires_at = datetime.utcnow() - timedelta(hours=1)  # Expirada
        
        # Act & Assert
        with pytest.raises(ValueError, match="No se puede renovar una sesión expirada"):
            session.refresh_session("new_token_123")
    
    def test_revoke_session(self):
        """Test: Revocar sesión (logout)"""
        # Arrange
        session = AuthSession.create(uuid4(), "test@example.com", "token123456")
        session.clear_events()
        
        # Act
        session.revoke()
        
        # Assert
        assert session.is_active is False
        assert len(session.get_events()) == 1
        
        # Verificar evento
        events = session.get_events()
        event = events[0]
        assert event["type"] == "session_revoked"
        assert event["data"]["session_id"] == str(session.id)
    
    def test_to_dict(self):
        """Test: Conversión de sesión a diccionario"""
        # Arrange
        user_id = uuid4()
        session = AuthSession.create(user_id, "test@example.com", "token123456", "refresh123")
        
        # Act
        session_dict = session.to_dict()
        
        # Assert
        expected_keys = [
            "id", "user_id", "email", "access_token", "refresh_token", 
            "expires_at", "is_active", "is_expired", "created_at", "updated_at"
        ]
        for key in expected_keys:
            assert key in session_dict
        
        assert session_dict["user_id"] == str(user_id)
        assert session_dict["email"] == "test@example.com"
        assert session_dict["access_token"] == "token123456"
        assert session_dict["is_active"] is True
        assert session_dict["is_expired"] is False
    
    def test_session_equality(self):
        """Test: Dos sesiones son iguales si tienen el mismo ID"""
        # Arrange
        user_id1 = uuid4()
        user_id2 = uuid4()
        session1 = AuthSession.create(user_id1, "test1@example.com", "token123456")
        session2 = AuthSession.create(user_id2, "test2@example.com", "token789012")
        session3 = AuthSession.create(user_id1, "test1@example.com", "token123456")
        session3.id = session1.id  # Mismo ID
        
        # Act & Assert
        assert session1 != session2  # Diferentes IDs
        assert session1 == session3  # Mismo ID
        assert hash(session1) == hash(session3)  # Mismo hash


