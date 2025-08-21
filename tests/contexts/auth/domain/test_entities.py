"""
Pruebas para entidades del dominio de autenticación
"""
import pytest
from datetime import datetime, timedelta
from uuid import uuid4

from src.shared.domain.value_objects import Email
from src.contexts.auth.domain.entities import AuthSession
from src.contexts.auth.domain.events import UserAuthenticatedEvent, TokenRefreshedEvent


class TestAuthSession:
    """Pruebas para la entidad AuthSession"""
    
    def test_auth_session_create_factory_method(self):
        """Prueba el factory method create"""
        user_id = uuid4()
        session = AuthSession.create(
            user_id=user_id,
            email_value="test@example.com",
            access_token="sample_token",
            refresh_token="sample_refresh",
            expires_in_minutes=30
        )
        
        assert session.user_id == user_id
        assert session.email.value == "test@example.com"
        assert session.access_token == "sample_token"
        assert session.refresh_token == "sample_refresh"
        assert session.is_active is True
        assert session.expires_at > datetime.utcnow()
        
        # Verificar que se generó el evento
        events = session.get_domain_events()
        assert len(events) == 1
        assert isinstance(events[0], UserAuthenticatedEvent)
        assert events[0].user_id == user_id
        assert events[0].email == "test@example.com"
        assert events[0].session_id == session.id
    
    def test_auth_session_direct_creation(self):
        """Prueba creación directa de sesión"""
        user_id = uuid4()
        email = Email("test@example.com")
        expires_at = datetime.utcnow() + timedelta(minutes=30)
        
        session = AuthSession(
            user_id=user_id,
            email=email,
            access_token="sample_token",
            expires_at=expires_at
        )
        
        assert session.user_id == user_id
        assert session.email == email
        assert session.access_token == "sample_token"
        assert session.expires_at == expires_at
        assert session.is_active is True
    
    def test_auth_session_empty_token_validation(self):
        """Prueba validación de token vacío"""
        with pytest.raises(ValueError, match="Access token cannot be empty"):
            AuthSession(
                user_id=uuid4(),
                email=Email("test@example.com"),
                access_token="",
            )
    
    def test_auth_session_default_expiration(self):
        """Prueba expiración por defecto"""
        session = AuthSession(
            user_id=uuid4(),
            email=Email("test@example.com"),
            access_token="sample_token"
        )
        
        # Debe expirar en aproximadamente 30 minutos
        expected_expiry = datetime.utcnow() + timedelta(minutes=30)
        time_diff = abs((session.expires_at - expected_expiry).total_seconds())
        assert time_diff < 5  # Menos de 5 segundos de diferencia
    
    def test_is_expired_false_for_future_expiration(self):
        """Prueba que no está expirada si expira en el futuro"""
        session = AuthSession(
            user_id=uuid4(),
            email=Email("test@example.com"),
            access_token="sample_token",
            expires_at=datetime.utcnow() + timedelta(minutes=10)
        )
        
        assert session.is_expired() is False
    
    def test_is_expired_true_for_past_expiration(self):
        """Prueba que está expirada si expiró en el pasado"""
        session = AuthSession(
            user_id=uuid4(),
            email=Email("test@example.com"),
            access_token="sample_token",
            expires_at=datetime.utcnow() - timedelta(minutes=10)
        )
        
        assert session.is_expired() is True
    
    def test_refresh_session_success(self):
        """Prueba refresco exitoso de sesión"""
        session = AuthSession.create(
            user_id=uuid4(),
            email_value="test@example.com",
            access_token="old_token",
            expires_in_minutes=30
        )
        session.clear_domain_events()  # Limpiar eventos de creación
        
        old_expires_at = session.expires_at
        session.refresh_session("new_token", 60)
        
        assert session.access_token == "new_token"
        assert session.expires_at > old_expires_at
        
        # Verificar evento generado
        events = session.get_domain_events()
        assert len(events) == 1
        assert isinstance(events[0], TokenRefreshedEvent)
        assert events[0].user_id == session.user_id
        assert events[0].session_id == session.id
    
    def test_refresh_session_fails_if_expired(self):
        """Prueba que el refresco falla si la sesión está expirada"""
        session = AuthSession(
            user_id=uuid4(),
            email=Email("test@example.com"),
            access_token="old_token",
            expires_at=datetime.utcnow() - timedelta(minutes=10)  # Expirada
        )
        
        with pytest.raises(ValueError, match="Cannot refresh expired session"):
            session.refresh_session("new_token")
    
    def test_invalidate_session(self):
        """Prueba invalidación de sesión"""
        session = AuthSession.create(
            user_id=uuid4(),
            email_value="test@example.com",
            access_token="sample_token"
        )
        
        assert session.is_active is True
        session.invalidate()
        assert session.is_active is False
    
    def test_create_with_custom_expiration(self):
        """Prueba creación con expiración personalizada"""
        session = AuthSession.create(
            user_id=uuid4(),
            email_value="test@example.com",
            access_token="sample_token",
            expires_in_minutes=120  # 2 horas
        )
        
        expected_expiry = datetime.utcnow() + timedelta(minutes=120)
        time_diff = abs((session.expires_at - expected_expiry).total_seconds())
        assert time_diff < 5  # Menos de 5 segundos de diferencia
