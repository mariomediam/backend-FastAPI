"""
Implementación de buses para CQRS
"""
from typing import Any, Dict, Type
from dependency_injector.wiring import Provide, inject

from src.shared.infrastructure.container import Container
from src.shared.infrastructure.messaging.rabbitmq import RabbitMQManager
from .cqrs import Command, Query, CommandHandler, QueryHandler, CommandBus, QueryBus

# Handlers registrados
from src.contexts.users.application.command_handlers.create_user_handler import CreateUserCommandHandler
from src.contexts.users.application.query_handlers.get_user_handler import GetUserByIdQueryHandler, GetUserByEmailQueryHandler
from src.contexts.auth.application.command_handlers.authenticate_handler import AuthenticateUserCommandHandler

from src.contexts.users.application.commands import CreateUserCommand
from src.contexts.users.application.queries import GetUserByIdQuery, GetUserByEmailQuery
from src.contexts.auth.application.commands import AuthenticateUserCommand


class InMemoryCommandBus(CommandBus):
    """Bus de comandos en memoria"""
    
    def __init__(self):
        self._handlers: Dict[Type[Command], CommandHandler] = {}
        self._register_handlers()
    
    def _register_handlers(self):
        """Registra los handlers de comandos"""
        self._handlers[CreateUserCommand] = CreateUserCommandHandler()
        self._handlers[AuthenticateUserCommand] = AuthenticateUserCommandHandler()
    
    async def execute(self, command: Command) -> Any:
        """Ejecuta un comando"""
        handler = self._handlers.get(type(command))
        if not handler:
            raise ValueError(f"No handler registered for command {type(command)}")
        
        return await handler.handle(command)


class InMemoryQueryBus(QueryBus):
    """Bus de queries en memoria"""
    
    def __init__(self):
        self._handlers: Dict[Type[Query], QueryHandler] = {}
        self._register_handlers()
    
    def _register_handlers(self):
        """Registra los handlers de queries"""
        self._handlers[GetUserByIdQuery] = GetUserByIdQueryHandler()
        self._handlers[GetUserByEmailQuery] = GetUserByEmailQueryHandler()
    
    async def execute(self, query: Query) -> Any:
        """Ejecuta una query"""
        handler = self._handlers.get(type(query))
        if not handler:
            raise ValueError(f"No handler registered for query {type(query)}")
        
        return await handler.handle(query)


class RabbitMQCommandBus(CommandBus):
    """Bus de comandos que usa RabbitMQ para procesamiento asíncrono"""
    
    @inject
    def __init__(
        self,
        rabbitmq_manager: RabbitMQManager = Provide[Container.rabbitmq_manager]
    ):
        self.rabbitmq_manager = rabbitmq_manager
        self.sync_bus = InMemoryCommandBus()  # Fallback para comandos síncronos
    
    async def execute(self, command: Command) -> Any:
        """Ejecuta un comando (puede ser síncrono o asíncrono según el tipo)"""
        # Para ciertos comandos críticos, ejecutar de forma síncrona
        if isinstance(command, (CreateUserCommand, AuthenticateUserCommand)):
            return await self.sync_bus.execute(command)
        
        # Para otros comandos, enviar a RabbitMQ
        await self.rabbitmq_manager.publish_message(
            routing_key=f"commands.{command.__class__.__name__}",
            message={
                "command_type": command.__class__.__name__,
                "command_data": command.__dict__,
                "timestamp": command.__dict__.get("timestamp", "")
            }
        )
        
        return {"status": "queued", "command_type": command.__class__.__name__}
