"""
Consumidores de mensajes de RabbitMQ usando aio-pika
"""
import asyncio
import json
from typing import Dict, Any
import structlog

logger = structlog.get_logger()


class RabbitMQConsumer:
    """Consumidor asíncrono de RabbitMQ usando aio-pika"""
    
    def __init__(self, rabbitmq_manager):
        self.rabbitmq_manager = rabbitmq_manager
    
    async def start_consuming(self):
        """Inicia el consumo de mensajes asíncronos"""
        try:
            # Consumir eventos de usuarios
            await self.rabbitmq_manager.consume_messages(
                queue_name="users_events",
                routing_key="users.*",
                handler=self.handle_user_event
            )
            
            # Consumir eventos de autenticación
            await self.rabbitmq_manager.consume_messages(
                queue_name="auth_events",
                routing_key="auth.*",
                handler=self.handle_auth_event
            )
            
            # Consumir eventos de integración
            await self.rabbitmq_manager.consume_messages(
                queue_name="integration_events",
                routing_key="integration.*",
                handler=self.handle_integration_event
            )
            
            logger.info("RabbitMQ async consumers started successfully")
            
        except Exception as e:
            logger.error("Error starting async consumers", error=str(e))
            raise
    
    async def handle_user_event(self, message: Dict[str, Any]):
        """Maneja eventos de usuarios de forma asíncrona"""
        try:
            event_type = message.get("event_type")
            user_id = message.get("user_id")
            
            logger.info("Processing user event async", event_type=event_type, user_id=user_id)
            
            if event_type == "UserCreated":
                await self._process_user_created_async(message)
            elif event_type == "UserUpdated":
                await self._process_user_updated_async(message)
            
            logger.info("User event processed successfully", event_type=event_type)
            
        except Exception as e:
            logger.error("Error handling user event", error=str(e))
            raise
    
    async def handle_auth_event(self, message: Dict[str, Any]):
        """Maneja eventos de autenticación de forma asíncrona"""
        try:
            event_type = message.get("event_type")
            user_id = message.get("user_id")
            
            logger.info("Processing auth event async", event_type=event_type, user_id=user_id)
            
            if event_type == "UserAuthenticated":
                await self._process_user_authenticated_async(message)
            elif event_type == "TokenRefreshed":
                await self._process_token_refreshed_async(message)
            
            logger.info("Auth event processed successfully", event_type=event_type)
            
        except Exception as e:
            logger.error("Error handling auth event", error=str(e))
            raise
    
    async def handle_integration_event(self, message: Dict[str, Any]):
        """Maneja eventos de integración entre contexts"""
        try:
            event_type = message.get("event_type")
            
            logger.info("Processing integration event", event_type=event_type)
            
            if event_type == "UserCreatedIntegration":
                # Notificar a otros contexts sobre nuevo usuario
                await self._notify_user_created_integration(message)
            
            logger.info("Integration event processed successfully", event_type=event_type)
            
        except Exception as e:
            logger.error("Error handling integration event", error=str(e))
            raise
    
    async def _process_user_created_async(self, message: Dict[str, Any]):
        """Procesa creación de usuario de forma asíncrona"""
        user_id = message.get("user_id")
        name = message.get("name")
        email = message.get("email")
        
        # Simular procesamiento asíncrono
        await asyncio.sleep(0.1)
        
        logger.info("User created processed", user_id=user_id, name=name, email=email)
    
    async def _process_user_updated_async(self, message: Dict[str, Any]):
        """Procesa actualización de usuario de forma asíncrona"""
        user_id = message.get("user_id")
        
        await asyncio.sleep(0.1)
        
        logger.info("User updated processed", user_id=user_id)
    
    async def _process_user_authenticated_async(self, message: Dict[str, Any]):
        """Procesa autenticación de usuario de forma asíncrona"""
        user_id = message.get("user_id")
        email = message.get("email")
        session_id = message.get("session_id")
        
        await asyncio.sleep(0.1)
        
        logger.info("User authentication processed", user_id=user_id, email=email, session_id=session_id)
    
    async def _process_token_refreshed_async(self, message: Dict[str, Any]):
        """Procesa refresco de token de forma asíncrona"""
        user_id = message.get("user_id")
        session_id = message.get("session_id")
        
        await asyncio.sleep(0.1)
        
        logger.info("Token refresh processed", user_id=user_id, session_id=session_id)
    
    async def _notify_user_created_integration(self, message: Dict[str, Any]):
        """Notifica a otros contexts sobre usuario creado"""
        user_id = message.get("user_id")
        
        # Aquí se podría notificar a otros contexts o servicios externos
        await asyncio.sleep(0.1)
        
        logger.info("User creation integration processed", user_id=user_id)
