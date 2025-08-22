"""
Container simplificado de dependencias - Para Junior Developers
"""
from src.shared.infrastructure.database import DatabaseManager
from src.shared.infrastructure.messaging.simple_rabbitmq import SimpleRabbitMQ
from src.contexts.users.infrastructure.repositories.user_repository import SQLAlchemyUserRepository
from src.contexts.users.application.handlers import UserCommandHandlers, UserQueryHandlers
from src.contexts.auth.infrastructure.repositories.auth_repository import SQLAlchemyAuthSessionRepository
from src.contexts.auth.application.handlers import AuthCommandHandlers, AuthQueryHandlers
from src.shared.application.cqrs import SimpleCommandBus, SimpleQueryBus
from src.config import settings


class SimpleContainer:
    """
    Container simple para inyección de dependencias.
    Crea e inicializa todos los componentes del sistema.
    """
    
    def __init__(self):
        # Servicios de infraestructura
        self.database_manager = DatabaseManager(settings.database_url)
        self.rabbitmq = SimpleRabbitMQ(settings.rabbitmq_url)
        
        # Repositorios
        self.user_repository = SQLAlchemyUserRepository(self.database_manager)
        self.auth_repository = SQLAlchemyAuthSessionRepository(self.database_manager)
        
        # Handlers
        self.user_command_handlers = UserCommandHandlers(self.user_repository)
        self.user_query_handlers = UserQueryHandlers(self.user_repository)
        self.auth_command_handlers = AuthCommandHandlers(self.user_repository, self.auth_repository, settings.secret_key)
        self.auth_query_handlers = AuthQueryHandlers(self.auth_repository, settings.secret_key)
        
        # Buses CQRS
        self.command_bus = SimpleCommandBus()
        self.query_bus = SimpleQueryBus()
        
        # Registrar handlers en los buses
        self._register_handlers()
    
    def _register_handlers(self):
        """Registra todos los handlers en los buses correspondientes"""
        # Comandos de usuarios
        self.command_bus.register_handler("create_user", self.user_command_handlers.create_user)
        self.command_bus.register_handler("update_user_name", self.user_command_handlers.update_user_name)
        
        # Queries de usuarios
        self.query_bus.register_handler("get_user_by_id", self.user_query_handlers.get_user_by_id)
        self.query_bus.register_handler("get_user_by_email", self.user_query_handlers.get_user_by_email)
        
        # Comandos de autenticación
        self.command_bus.register_handler("authenticate_user", self.auth_command_handlers.authenticate_user)
        self.command_bus.register_handler("refresh_token", self.auth_command_handlers.refresh_token)
        self.command_bus.register_handler("logout_user", self.auth_command_handlers.logout_user)
        
        # Queries de autenticación
        self.query_bus.register_handler("get_current_user", self.auth_query_handlers.get_current_user)
        self.query_bus.register_handler("get_user_sessions", self.auth_query_handlers.get_user_sessions)
    
    async def initialize(self):
        """Inicializa todos los servicios"""
        # Inicializar base de datos
        await self.database_manager.create_tables()
        
        # Intentar conectar a RabbitMQ con reintentos
        import asyncio
        max_retries = 10
        for attempt in range(max_retries):
            try:
                await self.rabbitmq.connect()
                print("✅ RabbitMQ conectado correctamente")
                break
            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"⏳ Esperando RabbitMQ... intento {attempt + 1}/{max_retries}")
                    await asyncio.sleep(2)
                else:
                    print(f"⚠️  RabbitMQ no disponible después de {max_retries} intentos: {e}")
                    print("⚠️  La aplicación continuará sin RabbitMQ")
    
    async def shutdown(self):
        """Cierra todos los servicios"""
        await self.rabbitmq.disconnect()


# Instancia global del container
container = SimpleContainer()
