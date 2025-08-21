"""
Container de inyección de dependencias
"""
from dependency_injector import containers, providers
from dependency_injector.wiring import Provide, inject

from src.shared.infrastructure.database import DatabaseManager
from src.shared.infrastructure.messaging.rabbitmq import RabbitMQManager
from src.contexts.users.infrastructure.repositories.user_repository import SQLAlchemyUserRepository
from src.contexts.auth.infrastructure.repositories.auth_repository import SQLAlchemyAuthSessionRepository
from src.config import Settings


class Container(containers.DeclarativeContainer):
    """Container principal de dependencias"""
    
    # Configuración
    config = providers.Configuration()
    
    # Servicios de infraestructura
    database_manager = providers.Singleton(
        DatabaseManager,
        database_url=config.database_url
    )
    
    rabbitmq_manager = providers.Singleton(
        RabbitMQManager,
        connection_url=config.rabbitmq_url
    )
    
    # Repositorios
    user_repository = providers.Factory(
        SQLAlchemyUserRepository,
        db_manager=database_manager
    )
    
    auth_session_repository = providers.Factory(
        SQLAlchemyAuthSessionRepository,
        db_manager=database_manager
    )
    
    # Wiring para inyección automática
    wiring_config = containers.WiringConfiguration(
        modules=[
            "src.contexts.users.infrastructure.repositories.user_repository",
            "src.contexts.auth.infrastructure.repositories.auth_repository",
            "src.contexts.users.application.command_handlers.create_user_handler",
            "src.contexts.users.application.query_handlers.get_user_handler",
            "src.contexts.auth.application.command_handlers.authenticate_handler",
            "src.main",
        ]
    )
