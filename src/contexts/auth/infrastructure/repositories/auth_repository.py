"""
Implementación del repositorio de autenticación con SQLAlchemy - Versión Simplificada
"""
from typing import Optional, List
from uuid import UUID
from datetime import datetime
from sqlalchemy import select, Column, String, Boolean, DateTime, Table, MetaData, insert, update, delete
from sqlalchemy.dialects.postgresql import UUID as PGUUID

from src.shared.infrastructure.database import DatabaseManager
from src.shared.domain.value_objects import Email
from ...domain.entities import AuthSession
from ...domain.repositories import AuthSessionRepository

# Definición simple de la tabla auth_sessions
metadata = MetaData()
auth_sessions_table = Table(
    'auth_sessions',
    metadata,
    Column('id', PGUUID(as_uuid=True), primary_key=True),
    Column('user_id', PGUUID(as_uuid=True), nullable=False),
    Column('email', String(255), nullable=False),
    Column('access_token', String(500), unique=True, nullable=False),
    Column('refresh_token', String(500), nullable=True),
    Column('expires_at', DateTime, nullable=False),
    Column('is_active', Boolean, default=True),
    Column('created_at', DateTime, default=datetime.utcnow),
    Column('updated_at', DateTime, default=datetime.utcnow, onupdate=datetime.utcnow),
)


class SQLAlchemyAuthSessionRepository(AuthSessionRepository):
    """Implementación simple de AuthSessionRepository con SQLAlchemy"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
    
    async def save(self, session: AuthSession) -> AuthSession:
        """Guarda una sesión en la base de datos"""
        async with self.db_manager.get_session() as db_session:
            # Verificar si la sesión ya existe
            result = await db_session.execute(
                select(auth_sessions_table).where(auth_sessions_table.c.id == session.id)
            )
            existing_session = result.fetchone()
            
            if existing_session:
                # Actualizar sesión existente
                await db_session.execute(
                    update(auth_sessions_table).where(auth_sessions_table.c.id == session.id).values(
                        access_token=session.access_token,
                        refresh_token=session.refresh_token,
                        expires_at=session.expires_at,
                        is_active=session.is_active,
                        updated_at=datetime.utcnow()
                    )
                )
            else:
                # Crear nueva sesión
                await db_session.execute(
                    insert(auth_sessions_table).values(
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
                )
            
            await db_session.commit()
            return session
    
    async def find_by_id(self, session_id: UUID) -> Optional[AuthSession]:
        """Busca una sesión por ID"""
        async with self.db_manager.get_session() as db_session:
            result = await db_session.execute(
                select(auth_sessions_table).where(auth_sessions_table.c.id == session_id)
            )
            row = result.fetchone()
            
            if row:
                return self._row_to_domain_entity(row)
            return None
    
    async def find_by_access_token(self, access_token: str) -> Optional[AuthSession]:
        """Busca una sesión por token de acceso"""
        async with self.db_manager.get_session() as db_session:
            result = await db_session.execute(
                select(auth_sessions_table).where(auth_sessions_table.c.access_token == access_token)
            )
            row = result.fetchone()
            
            if row:
                return self._row_to_domain_entity(row)
            return None
    
    async def find_active_sessions_by_user(self, user_id: UUID) -> List[AuthSession]:
        """Obtiene todas las sesiones activas de un usuario"""
        async with self.db_manager.get_session() as db_session:
            result = await db_session.execute(
                select(auth_sessions_table).where(
                    auth_sessions_table.c.user_id == user_id,
                    auth_sessions_table.c.is_active == True,
                    auth_sessions_table.c.expires_at > datetime.utcnow()
                )
            )
            rows = result.fetchall()
            
            return [self._row_to_domain_entity(row) for row in rows]
    
    async def revoke_all_user_sessions(self, user_id: UUID) -> int:
        """Revoca todas las sesiones de un usuario"""
        async with self.db_manager.get_session() as db_session:
            result = await db_session.execute(
                update(auth_sessions_table).where(
                    auth_sessions_table.c.user_id == user_id,
                    auth_sessions_table.c.is_active == True
                ).values(
                    is_active=False,
                    updated_at=datetime.utcnow()
                )
            )
            await db_session.commit()
            return result.rowcount
    
    async def delete_expired_sessions(self) -> int:
        """Elimina sesiones expiradas"""
        async with self.db_manager.get_session() as db_session:
            result = await db_session.execute(
                delete(auth_sessions_table).where(
                    auth_sessions_table.c.expires_at < datetime.utcnow()
                )
            )
            await db_session.commit()
            return result.rowcount
    
    def _row_to_domain_entity(self, row) -> AuthSession:
        """Convierte una fila de la base de datos a entidad del dominio"""
        # Calcular expires_in basado en expires_at
        expires_in = int((row.expires_at - datetime.utcnow()).total_seconds())
        if expires_in < 0:
            expires_in = 0
        
        session = AuthSession(
            user_id=row.user_id,
            email=Email(row.email),
            access_token=row.access_token,
            refresh_token=row.refresh_token,
            expires_in=expires_in
        )
        
        # Establecer campos de la entidad base
        session.id = row.id
        session.created_at = row.created_at
        session.updated_at = row.updated_at
        session.is_active = row.is_active
        session.expires_at = row.expires_at
        
        return session


