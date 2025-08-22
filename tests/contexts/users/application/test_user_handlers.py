"""
Tests para User Handlers - Versión simplificada para Junior Developers
"""
import pytest
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

from src.contexts.users.application.handlers import UserCommandHandlers, UserQueryHandlers
from src.contexts.users.domain.entities import User


class TestUserCommandHandlers:
    """Tests para UserCommandHandlers"""
    
    @pytest.fixture
    def mock_user_repository(self):
        """Mock del repositorio de usuarios"""
        return AsyncMock()
    
    @pytest.fixture
    def command_handlers(self, mock_user_repository):
        """Instancia de UserCommandHandlers con mocks"""
        return UserCommandHandlers(mock_user_repository)
    
    @pytest.mark.asyncio
    async def test_create_user_success(self, command_handlers, mock_user_repository):
        """Test: Crear usuario exitosamente"""
        # Arrange
        data = {
            "name": "Mario García",
            "email": "mario@test.com",
            "password": "password123"
        }
        
        # Mock: email no existe
        mock_user_repository.email_exists.return_value = False
        
        # Mock: save retorna el usuario
        mock_saved_user = Mock()
        mock_saved_user.to_dict.return_value = {
            "id": str(uuid4()),
            "name": "Mario García",
            "email": "mario@test.com",
            "is_active": True
        }
        mock_user_repository.save.return_value = mock_saved_user
        
        # Act
        result = await command_handlers.create_user(data)
        
        # Assert
        assert result["name"] == "Mario García"
        assert result["email"] == "mario@test.com"
        mock_user_repository.email_exists.assert_called_once_with("mario@test.com")
        mock_user_repository.save.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_user_email_already_exists(self, command_handlers, mock_user_repository):
        """Test: Error al crear usuario con email existente"""
        # Arrange
        data = {
            "name": "Mario García",
            "email": "mario@test.com",
            "password": "password123"
        }
        
        # Mock: email ya existe
        mock_user_repository.email_exists.return_value = True
        
        # Act & Assert
        with pytest.raises(ValueError, match="Ya existe un usuario con el email"):
            await command_handlers.create_user(data)
        
        # Verificar que no se llamó save
        mock_user_repository.save.assert_not_called()
    
    @pytest.mark.asyncio
    async def test_update_user_name_success(self, command_handlers, mock_user_repository):
        """Test: Actualizar nombre de usuario exitosamente"""
        # Arrange
        user_id = uuid4()
        data = {
            "user_id": str(user_id),
            "new_name": "Mario García López"
        }
        
        # Mock: usuario existe
        mock_user = Mock()
        mock_user.update_name = Mock()
        mock_user.to_dict.return_value = {
            "id": str(user_id),
            "name": "Mario García López",
            "email": "mario@test.com"
        }
        mock_user_repository.find_by_id.return_value = mock_user
        mock_user_repository.save.return_value = mock_user
        
        # Act
        result = await command_handlers.update_user_name(data)
        
        # Assert
        assert result["name"] == "Mario García López"
        mock_user_repository.find_by_id.assert_called_once_with(user_id)
        mock_user.update_name.assert_called_once_with("Mario García López")
        mock_user_repository.save.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_user_name_user_not_found(self, command_handlers, mock_user_repository):
        """Test: Error al actualizar nombre de usuario inexistente"""
        # Arrange
        user_id = uuid4()
        data = {
            "user_id": str(user_id),
            "new_name": "Mario García López"
        }
        
        # Mock: usuario no existe
        mock_user_repository.find_by_id.return_value = None
        
        # Act & Assert
        with pytest.raises(ValueError, match="Usuario no encontrado"):
            await command_handlers.update_user_name(data)


class TestUserQueryHandlers:
    """Tests para UserQueryHandlers"""
    
    @pytest.fixture
    def mock_user_repository(self):
        """Mock del repositorio de usuarios"""
        return AsyncMock()
    
    @pytest.fixture
    def query_handlers(self, mock_user_repository):
        """Instancia de UserQueryHandlers con mocks"""
        return UserQueryHandlers(mock_user_repository)
    
    @pytest.mark.asyncio
    async def test_get_user_by_id_success(self, query_handlers, mock_user_repository):
        """Test: Obtener usuario por ID exitosamente"""
        # Arrange
        user_id = uuid4()
        params = {"user_id": str(user_id)}
        
        # Mock: usuario existe
        mock_user = Mock()
        mock_user.to_dict.return_value = {
            "id": str(user_id),
            "name": "Mario García",
            "email": "mario@test.com",
            "is_active": True
        }
        mock_user_repository.find_by_id.return_value = mock_user
        
        # Act
        result = await query_handlers.get_user_by_id(params)
        
        # Assert
        assert result["id"] == str(user_id)
        assert result["name"] == "Mario García"
        mock_user_repository.find_by_id.assert_called_once_with(user_id)
    
    @pytest.mark.asyncio
    async def test_get_user_by_id_not_found(self, query_handlers, mock_user_repository):
        """Test: Error al obtener usuario inexistente por ID"""
        # Arrange
        user_id = uuid4()
        params = {"user_id": str(user_id)}
        
        # Mock: usuario no existe
        mock_user_repository.find_by_id.return_value = None
        
        # Act & Assert
        with pytest.raises(ValueError, match="Usuario no encontrado"):
            await query_handlers.get_user_by_id(params)
    
    @pytest.mark.asyncio
    async def test_get_user_by_email_success(self, query_handlers, mock_user_repository):
        """Test: Obtener usuario por email exitosamente"""
        # Arrange
        email = "mario@test.com"
        params = {"email": email}
        
        # Mock: usuario existe
        mock_user = Mock()
        mock_user.to_dict.return_value = {
            "id": str(uuid4()),
            "name": "Mario García",
            "email": email,
            "is_active": True
        }
        mock_user_repository.find_by_email.return_value = mock_user
        
        # Act
        result = await query_handlers.get_user_by_email(params)
        
        # Assert
        assert result["email"] == email
        assert result["name"] == "Mario García"
        mock_user_repository.find_by_email.assert_called_once_with(email)
    
    @pytest.mark.asyncio
    async def test_get_user_by_email_not_found(self, query_handlers, mock_user_repository):
        """Test: Error al obtener usuario inexistente por email"""
        # Arrange
        email = "nonexistent@test.com"
        params = {"email": email}
        
        # Mock: usuario no existe
        mock_user_repository.find_by_email.return_value = None
        
        # Act & Assert
        with pytest.raises(ValueError, match="Usuario no encontrado con email"):
            await query_handlers.get_user_by_email(params)


