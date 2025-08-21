"""
Configuración de RabbitMQ para mensajería
"""
import json
import asyncio
from typing import Callable, Dict, Any
from aio_pika import connect_robust, Message, ExchangeType
from aio_pika.abc import AbstractConnection, AbstractChannel, AbstractExchange, AbstractQueue
import structlog

logger = structlog.get_logger()


class RabbitMQManager:
    """Gestor de RabbitMQ para mensajería asíncrona"""
    
    def __init__(self, connection_url: str):
        self.connection_url = connection_url
        self.connection: AbstractConnection | None = None
        self.channel: AbstractChannel | None = None
        self.exchange: AbstractExchange | None = None
        self.consumers: Dict[str, Callable] = {}
    
    async def connect(self):
        """Establece conexión con RabbitMQ"""
        try:
            self.connection = await connect_robust(self.connection_url)
            self.channel = await self.connection.channel()
            await self.channel.set_qos(prefetch_count=10)
            
            # Crear exchange principal
            self.exchange = await self.channel.declare_exchange(
                "domain_events",
                ExchangeType.TOPIC,
                durable=True
            )
            
            logger.info("Connected to RabbitMQ successfully")
        except Exception as e:
            logger.error("Failed to connect to RabbitMQ", error=str(e))
            raise
    
    async def disconnect(self):
        """Cierra la conexión con RabbitMQ"""
        if self.connection and not self.connection.is_closed:
            await self.connection.close()
            logger.info("Disconnected from RabbitMQ")
    
    async def publish_message(self, routing_key: str, message: Dict[str, Any]):
        """Publica un mensaje en RabbitMQ"""
        if not self.exchange:
            raise RuntimeError("RabbitMQ not connected")
        
        try:
            message_body = json.dumps(message, default=str)
            await self.exchange.publish(
                Message(
                    message_body.encode(),
                    content_type="application/json",
                    delivery_mode=2  # Persistente
                ),
                routing_key=routing_key
            )
            logger.info("Message published", routing_key=routing_key)
        except Exception as e:
            logger.error("Failed to publish message", error=str(e), routing_key=routing_key)
            raise
    
    async def declare_queue(self, queue_name: str, routing_key: str) -> AbstractQueue:
        """Declara una cola y la vincula al exchange"""
        if not self.channel or not self.exchange:
            raise RuntimeError("RabbitMQ not connected")
        
        queue = await self.channel.declare_queue(
            queue_name,
            durable=True
        )
        
        await queue.bind(self.exchange, routing_key)
        logger.info("Queue declared and bound", queue=queue_name, routing_key=routing_key)
        return queue
    
    async def consume_messages(self, queue_name: str, routing_key: str, handler: Callable):
        """Consume mensajes de una cola"""
        queue = await self.declare_queue(queue_name, routing_key)
        
        async def message_handler(message):
            async with message.process():
                try:
                    body = json.loads(message.body.decode())
                    await handler(body)
                    logger.info("Message processed successfully", queue=queue_name)
                except Exception as e:
                    logger.error("Failed to process message", error=str(e), queue=queue_name)
                    raise
        
        await queue.consume(message_handler)
        self.consumers[queue_name] = handler
        logger.info("Started consuming messages", queue=queue_name)
