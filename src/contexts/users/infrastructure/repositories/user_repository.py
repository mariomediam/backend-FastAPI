"""
Implementación del repositorio de usuarios con SQLAlchemy
"""
from typing import Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from dependency_injector.wiring import Provide, inject

from src.shared.infrastructure.container import Container
from src.shared.infrastructure.database import DatabaseManager
from src.shared.domain.value_objects import Email, Password
from ...domain.entities import User
from ...domain.repositories import UserRepository
from ..models import UserModel


class SQLAlchemyUserRepository(UserRepository):
    """Implementación de UserRepository con SQLAlchemy"""
    
    @inject
    def __init__(
        self,
        db_manager: DatabaseManager = Provide[Container.database_manager]
    ):
        self.db_manager = db_manager
    
    async def save(self, user: User) -> User:
        """Guarda un usuario en la base de datos"""
        async for session in self.db_manager.get_session():
            # Verificar si el usuario ya existe
            existing = await session.get(UserModel, user.id)
            
            if existing:
                # Actualizar usuario existente
                existing.name = user.name
                existing.email = user.email.value
                existing.password_hash = user.password.hashed_value
                existing.is_active = user.is_active
                existing.updated_at = user.updated_at
                session.add(existing)
            else:
                # Crear nuevo usuario
                user_model = UserModel(
                    id=user.id,
                    name=user.name,
                    email=user.email.value,
                    password_hash=user.password.hashed_value,
                    is_active=user.is_active,
                    created_at=user.created_at,
                    updated_at=user.updated_at
                )
                session.add(user_model)
            
            await session.flush()
            return user
    
    async def find_by_id(self, user_id: UUID) -> Optional[User]:
        """Busca un usuario por ID"""
        async for session in self.db_manager.get_session():
            result = await session.execute(
                select(UserModel).where(UserModel.id == user_id)
            )
            user_model = result.scalar_one_or_none()
            
            if not user_model:
                return None
            
            return self._to_domain_entity(user_model)
    
    async def find_by_email(self, email: str) -> Optional[User]:
        """Busca un usuario por email"""
        async for session in self.db_manager.get_session():
            result = await session.execute(
                select(UserModel).where(UserModel.email == email)
            )
            user_model = result.scalar_one_or_none()
            
            if not user_model:
                return None
            
            return self._to_domain_entity(user_model)
    
    async def exists_by_email(self, email: str) -> bool:
        """Verifica si existe un usuario con el email dado"""
        async for session in self.db_manager.get_session():
            result = await session.execute(
                select(UserModel.id).where(UserModel.email == email)
            )
            return result.scalar_one_or_none() is not None
    
    async def delete(self, user_id: UUID) -> bool:
        """Elimina un usuario"""
        async for session in self.db_manager.get_session():
            user_model = await session.get(UserModel, user_id)
            if user_model:
                await session.delete(user_model)
                return True
            return False
    
    def _to_domain_entity(self, user_model: UserModel) -> User:
        """Convierte un modelo de SQLAlchemy a entidad del dominio"""
        user = User(
            name=user_model.name,
            email=Email(user_model.email),
            password=Password(user_model.password_hash),
            is_active=user_model.is_active
        )
        
        # Establecer campos de la entidad base
        user.id = user_model.id
        user.created_at = user_model.created_at
        user.updated_at = user_model.updated_at
        
        return user
