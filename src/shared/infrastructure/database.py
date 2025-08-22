"""
Configuración de base de datos compartida
"""
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base, DeclarativeBase
from typing import AsyncGenerator

Base: DeclarativeBase = declarative_base()


class DatabaseManager:
    """Gestor de base de datos"""
    
    def __init__(self, database_url: str):
        self.engine = create_async_engine(
            database_url,
            echo=False,
            pool_pre_ping=True,
            pool_recycle=300
        )
        self.session_factory = async_sessionmaker(
            bind=self.engine,
            class_=AsyncSession,
            expire_on_commit=False
        )
    
    def get_session(self):
        """Obtiene una sesión de base de datos como context manager"""
        return self.session_factory()
    
    async def create_tables(self):
        """Crea las tablas de la base de datos"""
        from src.contexts.users.infrastructure.repositories.user_repository import metadata as users_metadata
        from src.contexts.auth.infrastructure.repositories.auth_repository import metadata as auth_metadata
        async with self.engine.begin() as conn:
            await conn.run_sync(users_metadata.create_all)
            await conn.run_sync(auth_metadata.create_all)
    
    async def drop_tables(self):
        """Elimina las tablas de la base de datos"""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
