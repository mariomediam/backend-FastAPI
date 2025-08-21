"""
Worker para procesar mensajes usando Pika
"""
import json
import threading
import time
from typing import Dict, Any, Callable
import pika
import structlog
from pika.adapters.blocking_connection import BlockingChannel
from pika.spec import Basic, BasicProperties

logger = structlog.get_logger()


class PikaWorker:
    """Worker que procesa mensajes de RabbitMQ usando Pika"""
    
    def __init__(self, connection_url: str):
        self.connection_url = connection_url
        self.connection = None
        self.channel = None
        self.handlers: Dict[str, Callable] = {}
        self.is_running = False
        
    def connect(self):
        """Establece conexión con RabbitMQ"""
        try:
            parameters = pika.URLParameters(self.connection_url)
            self.connection = pika.BlockingConnection(parameters)
            self.channel = self.connection.channel()
            
            # Declarar exchange
            self.channel.exchange_declare(
                exchange='domain_events',
                exchange_type='topic',
                durable=True
            )
            
            logger.info("Worker conectado a RabbitMQ")
        except Exception as e:
            logger.error("Error conectando worker a RabbitMQ", error=str(e))
            raise
    
    def disconnect(self):
        """Cierra la conexión"""
        self.is_running = False
        if self.connection and not self.connection.is_closed:
            self.connection.close()
            logger.info("Worker desconectado de RabbitMQ")
    
    def register_handler(self, routing_key: str, handler: Callable):
        """Registra un handler para un routing key específico"""
        self.handlers[routing_key] = handler
        logger.info("Handler registrado", routing_key=routing_key)
    
    def _process_message(
        self, 
        channel: BlockingChannel, 
        method: Basic.Deliver, 
        properties: BasicProperties, 
        body: bytes
    ):
        """Procesa un mensaje recibido"""
        try:
            message = json.loads(body.decode('utf-8'))
            routing_key = method.routing_key
            
            logger.info("Procesando mensaje", routing_key=routing_key)
            
            # Buscar handler apropiado
            handler = None
            for pattern, h in self.handlers.items():
                if self._matches_pattern(routing_key, pattern):
                    handler = h
                    break
            
            if handler:
                result = handler(message)
                logger.info("Mensaje procesado exitosamente", routing_key=routing_key, result=result)
                channel.basic_ack(delivery_tag=method.delivery_tag)
            else:
                logger.warning("No se encontró handler para routing key", routing_key=routing_key)
                channel.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                
        except Exception as e:
            logger.error("Error procesando mensaje", error=str(e), routing_key=method.routing_key)
            # Rechazar mensaje y no reencolar para evitar loops infinitos
            channel.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
    
    def _matches_pattern(self, routing_key: str, pattern: str) -> bool:
        """Verifica si un routing key coincide con un patrón"""
        if pattern == routing_key:
            return True
        
        # Soporte básico para wildcards
        if '*' in pattern:
            pattern_parts = pattern.split('.')
            key_parts = routing_key.split('.')
            
            if len(pattern_parts) != len(key_parts):
                return False
            
            for p_part, k_part in zip(pattern_parts, key_parts):
                if p_part != '*' and p_part != k_part:
                    return False
            
            return True
        
        return False
    
    def start_consuming(self, queue_configs: list):
        """
        Inicia el consumo de mensajes
        
        queue_configs: Lista de diccionarios con configuración de colas
        Ejemplo: [
            {'queue': 'users_queue', 'routing_key': 'users.*'},
            {'queue': 'auth_queue', 'routing_key': 'auth.*'}
        ]
        """
        if not self.connection:
            self.connect()
        
        # Declarar y vincular colas
        for config in queue_configs:
            queue_name = config['queue']
            routing_key = config['routing_key']
            
            # Declarar cola
            self.channel.queue_declare(queue=queue_name, durable=True)
            
            # Vincular cola al exchange
            self.channel.queue_bind(
                exchange='domain_events',
                queue=queue_name,
                routing_key=routing_key
            )
            
            logger.info("Cola configurada", queue=queue_name, routing_key=routing_key)
        
        # Configurar QoS
        self.channel.basic_qos(prefetch_count=1)
        
        # Configurar consumo para todas las colas
        for config in queue_configs:
            self.channel.basic_consume(
                queue=config['queue'],
                on_message_callback=self._process_message
            )
        
        self.is_running = True
        logger.info("Worker iniciado, esperando mensajes...")
        
        try:
            self.channel.start_consuming()
        except KeyboardInterrupt:
            logger.info("Deteniendo worker...")
            self.channel.stop_consuming()
            self.disconnect()


class MessageProcessor:
    """Procesador de mensajes específicos"""
    
    @staticmethod
    def process_user_created(message: Dict[str, Any]) -> Dict[str, Any]:
        """Procesa evento de usuario creado"""
        try:
            user_id = message.get('user_id')
            name = message.get('name')
            email = message.get('email')
            
            logger.info("Procesando creación de usuario", user_id=user_id, name=name, email=email)
            
            # Aquí se puede implementar lógica adicional como:
            # - Enviar email de bienvenida
            # - Crear perfil de usuario
            # - Notificar a otros servicios
            
            # Simular procesamiento
            time.sleep(0.1)
            
            return {"status": "success", "user_id": user_id}
            
        except Exception as e:
            logger.error("Error procesando usuario creado", error=str(e))
            raise
    
    @staticmethod
    def process_user_updated(message: Dict[str, Any]) -> Dict[str, Any]:
        """Procesa evento de usuario actualizado"""
        try:
            user_id = message.get('user_id')
            
            logger.info("Procesando actualización de usuario", user_id=user_id)
            
            # Lógica de procesamiento
            time.sleep(0.1)
            
            return {"status": "success", "user_id": user_id}
            
        except Exception as e:
            logger.error("Error procesando usuario actualizado", error=str(e))
            raise
    
    @staticmethod
    def process_user_authenticated(message: Dict[str, Any]) -> Dict[str, Any]:
        """Procesa evento de usuario autenticado"""
        try:
            user_id = message.get('user_id')
            email = message.get('email')
            session_id = message.get('session_id')
            
            logger.info("Procesando autenticación", user_id=user_id, email=email, session_id=session_id)
            
            # Aquí se puede implementar lógica como:
            # - Logging de seguridad
            # - Notificaciones de login
            # - Análisis de patrones de acceso
            
            time.sleep(0.1)
            
            return {"status": "success", "user_id": user_id, "session_id": session_id}
            
        except Exception as e:
            logger.error("Error procesando autenticación", error=str(e))
            raise
    
    @staticmethod
    def process_token_refreshed(message: Dict[str, Any]) -> Dict[str, Any]:
        """Procesa evento de token refrescado"""
        try:
            user_id = message.get('user_id')
            session_id = message.get('session_id')
            
            logger.info("Procesando refresco de token", user_id=user_id, session_id=session_id)
            
            time.sleep(0.1)
            
            return {"status": "success", "user_id": user_id, "session_id": session_id}
            
        except Exception as e:
            logger.error("Error procesando refresco de token", error=str(e))
            raise
