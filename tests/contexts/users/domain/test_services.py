"""
Pruebas para servicios del dominio de usuarios
"""
import pytest
from unittest.mock import AsyncMock, MagicMock

from src.shared.domain.exceptions import AlreadyExistsException
from src.contexts.users.domain.services import UserDomainService
from src.contexts.users.domain.repositories import UserRepository


class TestUserDomainService:
    """Pruebas para UserDomainService"""
    
    @pytest.fixture
    def mock_user_repository(self):
        """Mock del repositorio de usuarios"""
        return AsyncMock(spec=UserRepository)
    
    @pytest.fixture
    def user_domain_service(self, mock_user_repository):
        """Instancia del servicio de dominio"""
        return UserDomainService(mock_user_repository)
    
    @pytest.mark.asyncio
    async def test_ensure_email_is_unique_success(self, user_domain_service, mock_user_repository):
        """Prueba verificación de email único exitosa"""
        mock_user_repository.exists_by_email.return_value = False
        
        # No debe lanzar excepción
        await user_domain_service.ensure_email_is_unique("test@example.com")
        
        mock_user_repository.exists_by_email.assert_called_once_with("test@example.com")
    
    @pytest.mark.asyncio
    async def test_ensure_email_is_unique_fails(self, user_domain_service, mock_user_repository):
        """Prueba verificación de email único falla"""
        mock_user_repository.exists_by_email.return_value = True
        
        with pytest.raises(AlreadyExistsException, match="User with email test@example.com already exists"):
            await user_domain_service.ensure_email_is_unique("test@example.com")
        
        mock_user_repository.exists_by_email.assert_called_once_with("test@example.com")
    
    def test_hash_password(self, user_domain_service):
        """Prueba hash de contraseña"""
        password = "my_secure_password"
        hashed = user_domain_service.hash_password(password)
        
        assert hashed != password
        assert hashed.startswith("$2b$")
        assert len(hashed) > 50  # Los hashes bcrypt son largos
    
    def test_verify_password_correct(self, user_domain_service):
        """Prueba verificación de contraseña correcta"""
        password = "my_secure_password"
        hashed = user_domain_service.hash_password(password)
        
        assert user_domain_service.verify_password(password, hashed) is True
    
    def test_verify_password_incorrect(self, user_domain_service):
        """Prueba verificación de contraseña incorrecta"""
        password = "my_secure_password"
        wrong_password = "wrong_password"
        hashed = user_domain_service.hash_password(password)
        
        assert user_domain_service.verify_password(wrong_password, hashed) is False
    
    def test_hash_same_password_different_hashes(self, user_domain_service):
        """Prueba que la misma contraseña genera hashes diferentes (salt)"""
        password = "my_secure_password"
        hash1 = user_domain_service.hash_password(password)
        hash2 = user_domain_service.hash_password(password)
        
        assert hash1 != hash2
        assert user_domain_service.verify_password(password, hash1) is True
        assert user_domain_service.verify_password(password, hash2) is True
