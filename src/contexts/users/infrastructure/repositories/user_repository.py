"""
Implementación del repositorio de usuarios con SQLAlchemy - Versión Simplificada
"""
from typing import Optional
from uuid import UUID
from datetime import datetime
from sqlalchemy import select, Column, String, Boolean, DateTime, Table, MetaData, insert, update, delete
from sqlalchemy.dialects.postgresql import UUID as PGUUID

from src.shared.infrastructure.database import DatabaseManager
from src.shared.domain.value_objects import Email, HashedPassword
from ...domain.entities import User
from ...domain.repositories import UserRepository

# Definición simple de la tabla users
metadata = MetaData()
users_table = Table(
    'users',
    metadata,
    Column('id', PGUUID(as_uuid=True), primary_key=True),
    Column('name', String(255), nullable=False),
    Column('email', String(255), unique=True, nullable=False),
    Column('password_hash', String(255), nullable=False),
    Column('is_active', Boolean, default=True),
    Column('created_at', DateTime, default=datetime.utcnow),
    Column('updated_at', DateTime, default=datetime.utcnow, onupdate=datetime.utcnow),
)


class SQLAlchemyUserRepository(UserRepository):
    """Implementación simple de UserRepository con SQLAlchemy"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
    
    async def save(self, user: User) -> User:
        """Guarda un usuario en la base de datos"""
        async with self.db_manager.get_session() as session:
            # Verificar si el usuario ya existe
            result = await session.execute(
                select(users_table).where(users_table.c.id == user.id)
            )
            existing_user = result.fetchone()
            
            if existing_user:
                # Actualizar usuario existente
                await session.execute(
                    update(users_table).where(users_table.c.id == user.id).values(
                        name=user.name,
                        email=user.email.value,
                        password_hash=user.password.hashed_value,
                        is_active=user.is_active,
                        updated_at=datetime.utcnow()
                    )
                )
            else:
                # Crear nuevo usuario
                await session.execute(
                    insert(users_table).values(
                        id=user.id,
                        name=user.name,
                        email=user.email.value,
                        password_hash=user.password.hashed_value,
                        is_active=user.is_active,
                        created_at=user.created_at,
                        updated_at=user.updated_at
                    )
                )
            
            await session.commit()
            return user
    
    async def find_by_id(self, user_id: UUID) -> Optional[User]:
        """Busca un usuario por ID"""
        async with self.db_manager.get_session() as session:
            result = await session.execute(
                select(users_table).where(users_table.c.id == user_id)
            )
            row = result.fetchone()
            
            if row:
                return self._row_to_domain_entity(row)
            return None
    
    async def find_by_email(self, email: str) -> Optional[User]:
        """Busca un usuario por email"""
        async with self.db_manager.get_session() as session:
            result = await session.execute(
                select(users_table).where(users_table.c.email == email)
            )
            row = result.fetchone()
            
            if row:
                return self._row_to_domain_entity(row)
            return None
    
    async def delete_by_id(self, user_id: UUID) -> bool:
        """Elimina un usuario por ID"""
        async with self.db_manager.get_session() as session:
            result = await session.execute(
                delete(users_table).where(users_table.c.id == user_id)
            )
            await session.commit()
            return result.rowcount > 0
    
    def _row_to_domain_entity(self, row) -> User:
        """Convierte una fila de la base de datos a entidad del dominio"""
        user = User(
            name=row.name,
            email=Email(row.email),
            password=HashedPassword(row.password_hash),
            is_active=row.is_active
        )
        
        # Establecer campos de la entidad base
        user.id = row.id
        user.created_at = row.created_at
        user.updated_at = row.updated_at
        
        return user