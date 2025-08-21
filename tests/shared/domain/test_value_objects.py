"""
Pruebas para Value Objects compartidos
"""
import pytest
from src.shared.domain.value_objects import Email, Password


class TestEmail:
    """Pruebas para el Value Object Email"""
    
    def test_valid_email_creation(self):
        """Prueba creación de email válido"""
        email = Email("test@example.com")
        assert email.value == "test@example.com"
        assert str(email) == "test@example.com"
    
    def test_invalid_email_raises_exception(self):
        """Prueba que email inválido lanza excepción"""
        with pytest.raises(ValueError, match="Invalid email format"):
            Email("invalid-email")
    
    def test_empty_email_raises_exception(self):
        """Prueba que email vacío lanza excepción"""
        with pytest.raises(ValueError, match="Invalid email format"):
            Email("")
    
    def test_email_without_domain_raises_exception(self):
        """Prueba que email sin dominio lanza excepción"""
        with pytest.raises(ValueError, match="Invalid email format"):
            Email("test@")
    
    def test_email_equality(self):
        """Prueba igualdad de emails"""
        email1 = Email("test@example.com")
        email2 = Email("test@example.com")
        email3 = Email("other@example.com")
        
        assert email1 == email2
        assert email1 != email3
    
    def test_email_hash(self):
        """Prueba hash de emails"""
        email1 = Email("test@example.com")
        email2 = Email("test@example.com")
        
        assert hash(email1) == hash(email2)
        assert len({email1, email2}) == 1  # Set con emails iguales


class TestPassword:
    """Pruebas para el Value Object Password"""
    
    def test_valid_password_creation(self):
        """Prueba creación de password válida"""
        password = Password("$2b$12$hashed_password_here")
        assert password.hashed_value == "$2b$12$hashed_password_here"
        assert str(password) == "[PROTECTED]"
    
    def test_empty_password_raises_exception(self):
        """Prueba que password vacía lanza excepción"""
        with pytest.raises(ValueError, match="Password hash cannot be empty"):
            Password("")
    
    def test_password_equality(self):
        """Prueba igualdad de passwords"""
        password1 = Password("$2b$12$hash1")
        password2 = Password("$2b$12$hash1")
        password3 = Password("$2b$12$hash2")
        
        assert password1 == password2
        assert password1 != password3
    
    def test_password_hash(self):
        """Prueba hash de passwords"""
        password1 = Password("$2b$12$hash1")
        password2 = Password("$2b$12$hash1")
        
        assert hash(password1) == hash(password2)
