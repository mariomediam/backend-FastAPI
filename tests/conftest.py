"""
Configuración de pytest
"""
import pytest
import asyncio
from typing import AsyncGenerator
from uuid import uuid4

from src.shared.domain.value_objects import Email, HashedPassword
from src.contexts.users.domain.entities import User
from src.contexts.auth.domain.entities import AuthSession


@pytest.fixture(scope="session")
def event_loop():
    """Fixture para el event loop de asyncio"""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def sample_user_data():
    """Datos de muestra para usuario"""
    return {
        "name": "Juan Pérez",
        "email": "juan@example.com",
        "password": "password123"
    }


@pytest.fixture
def sample_user(sample_user_data):
    """Usuario de muestra"""
    return User.create(
        name=sample_user_data["name"],
        email_value=sample_user_data["email"],
        hashed_password="$2b$12$hashed_password_here"
    )


@pytest.fixture
def sample_auth_session():
    """Sesión de autenticación de muestra"""
    return AuthSession.create(
        user_id=uuid4(),
        email_value="test@example.com",
        access_token="sample_access_token",
        refresh_token="sample_refresh_token"
    )
