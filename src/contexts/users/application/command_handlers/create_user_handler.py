"""
Handler para el comando de crear usuario
"""
from dependency_injector.wiring import Provide, inject

from src.shared.application.cqrs import CommandHandler
from src.shared.infrastructure.container import Container
from src.shared.infrastructure.messaging.rabbitmq import RabbitMQManager
from ..commands import CreateUserCommand
from ..dtos import UserDto
from ...domain.entities import User
from ...domain.repositories import UserRepository
from ...domain.services import UserDomainService
from ...domain.events import UserCreatedIntegrationEvent


class CreateUserCommandHandler(CommandHandler[UserDto]):
    """Handler para crear un usuario"""
    
    @inject
    def __init__(
        self,
        user_repository: UserRepository = Provide[Container.user_repository],
        rabbitmq_manager: RabbitMQManager = Provide[Container.rabbitmq_manager]
    ):
        self.user_repository = user_repository
        self.user_domain_service = UserDomainService(user_repository)
        self.rabbitmq_manager = rabbitmq_manager
    
    async def handle(self, command: CreateUserCommand) -> UserDto:
        """Maneja el comando de crear usuario"""
        # Verificar que el email sea único
        await self.user_domain_service.ensure_email_is_unique(command.email)
        
        # Hashear la contraseña
        hashed_password = self.user_domain_service.hash_password(command.password)
        
        # Crear el usuario
        user = User.create(
            name=command.name,
            email_value=command.email,
            hashed_password=hashed_password
        )
        
        # Guardar en el repositorio
        saved_user = await self.user_repository.save(user)
        
        # Publicar eventos de dominio
        for event in saved_user.get_domain_events():
            await self.rabbitmq_manager.publish_message(
                routing_key=f"users.{event.__class__.__name__}",
                message=event.to_dict()
            )
        
        # Publicar evento de integración
        integration_event = UserCreatedIntegrationEvent(
            user_id=saved_user.id,
            name=saved_user.name,
            email=saved_user.email.value
        )
        
        await self.rabbitmq_manager.publish_message(
            routing_key="integration.users.created",
            message=integration_event.to_dict()
        )
        
        # Limpiar eventos
        saved_user.clear_domain_events()
        
        return UserDto.from_entity(saved_user)
