"""
Tests completos para Value Objects - Versión simplificada para Junior Developers
"""
import pytest

from src.shared.domain.value_objects import Email, HashedPassword


class TestEmail:
    """Tests para el Value Object Email"""
    
    def test_create_valid_email(self):
        """Test: Crear email con formato válido"""
        # Arrange & Act
        email = Email("test@example.com")
        
        # Assert
        assert email.value == "test@example.com"
        assert str(email) == "test@example.com"
    
    def test_create_email_with_subdomain(self):
        """Test: Email con subdominio es válido"""
        email = Email("user@mail.example.com")
        assert email.value == "user@mail.example.com"
    
    def test_create_email_with_numbers(self):
        """Test: Email con números es válido"""
        email = Email("user123@example123.com")
        assert email.value == "user123@example123.com"
    
    def test_create_email_with_special_chars(self):
        """Test: Email con caracteres especiales válidos"""
        email = Email("user.name+tag@example-site.co.uk")
        assert email.value == "user.name+tag@example-site.co.uk"
    
    def test_invalid_email_without_at(self):
        """Test: Error con email sin @"""
        with pytest.raises(ValueError, match="Email inválido"):
            Email("testexample.com")
    
    def test_invalid_email_without_domain(self):
        """Test: Error con email sin dominio"""
        with pytest.raises(ValueError, match="Email inválido"):
            Email("test@")
    
    def test_invalid_email_without_extension(self):
        """Test: Error con email sin extensión"""
        with pytest.raises(ValueError, match="Email inválido"):
            Email("test@example")
    
    def test_invalid_email_with_spaces(self):
        """Test: Error con email con espacios"""
        with pytest.raises(ValueError, match="Email inválido"):
            Email("test @example.com")
    
    def test_email_equality(self):
        """Test: Dos emails con el mismo valor son iguales"""
        email1 = Email("test@example.com")
        email2 = Email("test@example.com")
        email3 = Email("other@example.com")
        
        assert email1 == email2
        assert email1 != email3
        assert hash(email1) == hash(email2)
        assert hash(email1) != hash(email3)
    
    def test_email_case_sensitivity(self):
        """Test: Emails son case-sensitive"""
        email1 = Email("Test@Example.com")
        email2 = Email("test@example.com")
        
        # Los emails mantienen el case original
        assert email1.value == "Test@Example.com"
        assert email2.value == "test@example.com"
        assert email1 != email2


class TestHashedPassword:
    """Tests para el Value Object HashedPassword"""
    
    def test_create_valid_hashed_password(self):
        """Test: Crear password hasheado válido"""
        # Arrange
        hashed_value = "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj"
        
        # Act
        password = HashedPassword(hashed_value)
        
        # Assert
        assert password.hashed_value == hashed_value
        assert str(password) == "[CONTRASEÑA PROTEGIDA]"
    
    def test_create_password_with_minimum_length(self):
        """Test: Password con longitud mínima válida"""
        password = HashedPassword("1234567890")  # 10 caracteres
        assert password.hashed_value == "1234567890"
    
    def test_invalid_password_too_short(self):
        """Test: Error con password muy corto"""
        with pytest.raises(ValueError, match="Hash de contraseña inválido"):
            HashedPassword("123")
    
    def test_invalid_password_empty(self):
        """Test: Error con password vacío"""
        with pytest.raises(ValueError, match="Hash de contraseña inválido"):
            HashedPassword("")
    
    def test_invalid_password_none(self):
        """Test: Error con password None"""
        with pytest.raises(ValueError, match="Hash de contraseña inválido"):
            HashedPassword(None)
    
    def test_password_equality(self):
        """Test: Dos passwords con el mismo hash son iguales"""
        hash_value = "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj"
        password1 = HashedPassword(hash_value)
        password2 = HashedPassword(hash_value)
        password3 = HashedPassword("$2b$12$DifferentHashValue123456789")
        
        assert password1 == password2
        assert password1 != password3
        assert hash(password1) == hash(password2)
        assert hash(password1) != hash(password3)
    
    def test_password_string_representation_security(self):
        """Test: La representación string no expone el hash"""
        password = HashedPassword("$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj")
        
        # El string no debe contener el hash real
        password_str = str(password)
        assert "$2b$12$" not in password_str
        assert "CONTRASEÑA PROTEGIDA" in password_str


