"""
Handler para el comando de autenticación
"""
from datetime import timedelta
from dependency_injector.wiring import Provide, inject

from src.shared.application.cqrs import CommandHandler
from src.shared.domain.exceptions import UnauthorizedException
from src.shared.infrastructure.container import Container
from src.shared.infrastructure.messaging.rabbitmq import RabbitMQManager
from src.config import Settings
from src.contexts.users.domain.repositories import UserRepository
from ..commands import AuthenticateUserCommand
from ..dtos import AuthTokenDto
from ...domain.entities import AuthSession
from ...domain.repositories import AuthSessionRepository
from ...domain.services import AuthDomainService


class AuthenticateUserCommandHandler(CommandHandler[AuthTokenDto]):
    """Handler para autenticar usuario"""
    
    @inject
    def __init__(
        self,
        user_repository: UserRepository = Provide[Container.user_repository],
        auth_session_repository: AuthSessionRepository = Provide[Container.auth_session_repository],
        rabbitmq_manager: RabbitMQManager = Provide[Container.rabbitmq_manager],
        settings: Settings = Provide[Container.config]
    ):
        self.user_repository = user_repository
        self.auth_session_repository = auth_session_repository
        self.rabbitmq_manager = rabbitmq_manager
        self.auth_domain_service = AuthDomainService(
            user_repository=user_repository,
            auth_session_repository=auth_session_repository,
            secret_key=settings.secret_key,
            algorithm=settings.algorithm
        )
        self.settings = settings
    
    async def handle(self, command: AuthenticateUserCommand) -> AuthTokenDto:
        """Maneja el comando de autenticación"""
        # Autenticar usuario
        user_data = await self.auth_domain_service.authenticate_user(
            command.email,
            command.password
        )
        
        if not user_data:
            raise UnauthorizedException("Invalid email or password")
        
        # Crear tokens
        access_token_expires = timedelta(minutes=self.settings.access_token_expire_minutes)
        access_token = self.auth_domain_service.create_access_token(
            data={"sub": str(user_data["user_id"]), "email": user_data["email"]},
            expires_delta=access_token_expires
        )
        
        refresh_token = self.auth_domain_service.create_refresh_token(
            str(user_data["user_id"])
        )
        
        # Invalidar sesiones previas del usuario
        await self.auth_session_repository.invalidate_user_sessions(user_data["user_id"])
        
        # Crear nueva sesión
        auth_session = AuthSession.create(
            user_id=user_data["user_id"],
            email_value=user_data["email"],
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in_minutes=self.settings.access_token_expire_minutes
        )
        
        # Guardar sesión
        saved_session = await self.auth_session_repository.save(auth_session)
        
        # Publicar eventos de dominio
        for event in saved_session.get_domain_events():
            await self.rabbitmq_manager.publish_message(
                routing_key=f"auth.{event.__class__.__name__}",
                message=event.to_dict()
            )
        
        # Limpiar eventos
        saved_session.clear_domain_events()
        
        return AuthTokenDto(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_at=saved_session.expires_at,
            user_id=user_data["user_id"]
        )
