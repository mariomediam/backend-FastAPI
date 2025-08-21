"""
Implementación del repositorio de autenticación con SQLAlchemy
"""
from datetime import datetime
from typing import Optional
from uuid import UUID
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from dependency_injector.wiring import Provide, inject

from src.shared.infrastructure.container import Container
from src.shared.infrastructure.database import DatabaseManager
from src.shared.domain.value_objects import Email
from ...domain.entities import AuthSession
from ...domain.repositories import AuthSessionRepository
from ..models import AuthSessionModel


class SQLAlchemyAuthSessionRepository(AuthSessionRepository):
    """Implementación de AuthSessionRepository con SQLAlchemy"""
    
    @inject
    def __init__(
        self,
        db_manager: DatabaseManager = Provide[Container.database_manager]
    ):
        self.db_manager = db_manager
    
    async def save(self, session: AuthSession) -> AuthSession:
        """Guarda una sesión de autenticación"""
        async for db_session in self.db_manager.get_session():
            # Verificar si la sesión ya existe
            existing = await db_session.get(AuthSessionModel, session.id)
            
            if existing:
                # Actualizar sesión existente
                existing.user_id = session.user_id
                existing.email = session.email.value
                existing.access_token = session.access_token
                existing.refresh_token = session.refresh_token
                existing.expires_at = session.expires_at
                existing.is_active = session.is_active
                existing.updated_at = session.updated_at
                db_session.add(existing)
            else:
                # Crear nueva sesión
                session_model = AuthSessionModel(
                    id=session.id,
                    user_id=session.user_id,
                    email=session.email.value,
                    access_token=session.access_token,
                    refresh_token=session.refresh_token,
                    expires_at=session.expires_at,
                    is_active=session.is_active,
                    created_at=session.created_at,
                    updated_at=session.updated_at
                )
                db_session.add(session_model)
            
            await db_session.flush()
            return session
    
    async def find_by_id(self, session_id: UUID) -> Optional[AuthSession]:
        """Busca una sesión por ID"""
        async for db_session in self.db_manager.get_session():
            result = await db_session.execute(
                select(AuthSessionModel).where(AuthSessionModel.id == session_id)
            )
            session_model = result.scalar_one_or_none()
            
            if not session_model:
                return None
            
            return self._to_domain_entity(session_model)
    
    async def find_by_user_id(self, user_id: UUID) -> Optional[AuthSession]:
        """Busca una sesión activa por ID de usuario"""
        async for db_session in self.db_manager.get_session():
            result = await db_session.execute(
                select(AuthSessionModel).where(
                    AuthSessionModel.user_id == user_id,
                    AuthSessionModel.is_active == True,
                    AuthSessionModel.expires_at > datetime.utcnow()
                ).order_by(AuthSessionModel.created_at.desc())
            )
            session_model = result.first()
            
            if not session_model:
                return None
            
            return self._to_domain_entity(session_model[0])
    
    async def find_by_access_token(self, access_token: str) -> Optional[AuthSession]:
        """Busca una sesión por token de acceso"""
        async for db_session in self.db_manager.get_session():
            result = await db_session.execute(
                select(AuthSessionModel).where(
                    AuthSessionModel.access_token == access_token,
                    AuthSessionModel.is_active == True
                )
            )
            session_model = result.scalar_one_or_none()
            
            if not session_model:
                return None
            
            return self._to_domain_entity(session_model)
    
    async def invalidate_user_sessions(self, user_id: UUID) -> bool:
        """Invalida todas las sesiones de un usuario"""
        async for db_session in self.db_manager.get_session():
            result = await db_session.execute(
                update(AuthSessionModel)
                .where(AuthSessionModel.user_id == user_id)
                .values(is_active=False, updated_at=datetime.utcnow())
            )
            return result.rowcount > 0
    
    async def delete_expired_sessions(self) -> int:
        """Elimina sesiones expiradas"""
        async for db_session in self.db_manager.get_session():
            result = await db_session.execute(
                delete(AuthSessionModel).where(
                    AuthSessionModel.expires_at < datetime.utcnow()
                )
            )
            return result.rowcount
    
    def _to_domain_entity(self, session_model: AuthSessionModel) -> AuthSession:
        """Convierte un modelo de SQLAlchemy a entidad del dominio"""
        session = AuthSession(
            user_id=session_model.user_id,
            email=Email(session_model.email),
            access_token=session_model.access_token,
            refresh_token=session_model.refresh_token,
            expires_at=session_model.expires_at,
            is_active=session_model.is_active
        )
        
        # Establecer campos de la entidad base
        session.id = session_model.id
        session.created_at = session_model.created_at
        session.updated_at = session_model.updated_at
        
        return session
