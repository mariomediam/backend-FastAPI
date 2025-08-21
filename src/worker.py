"""
Worker principal que procesa mensajes de RabbitMQ usando Pika
"""
import os
import sys
import signal
import structlog

# Añadir el directorio raíz al path para importaciones
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.shared.infrastructure.messaging.pika_worker import PikaWorker, MessageProcessor
from src.config import settings

logger = structlog.get_logger()

# Worker global para manejo de señales
worker = None


def signal_handler(signum, frame):
    """Maneja señales para cierre graceful"""
    logger.info("Recibida señal de cierre", signal=signum)
    if worker:
        worker.disconnect()
    sys.exit(0)


def main():
    """Función principal del worker"""
    global worker
    
    logger.info("Iniciando worker de RabbitMQ con Pika")
    
    # Configurar manejo de señales
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Crear worker
    worker = PikaWorker(settings.rabbitmq_url)
    
    # Registrar handlers para diferentes tipos de eventos
    worker.register_handler('users.UserCreatedEvent', MessageProcessor.process_user_created)
    worker.register_handler('users.UserUpdatedEvent', MessageProcessor.process_user_updated)
    worker.register_handler('auth.UserAuthenticatedEvent', MessageProcessor.process_user_authenticated)
    worker.register_handler('auth.TokenRefreshedEvent', MessageProcessor.process_token_refreshed)
    
    # Configuración de colas
    queue_configs = [
        {
            'queue': 'users_events',
            'routing_key': 'users.*'
        },
        {
            'queue': 'auth_events', 
            'routing_key': 'auth.*'
        },
        {
            'queue': 'integration_events',
            'routing_key': 'integration.*'
        }
    ]
    
    try:
        # Iniciar consumo
        worker.start_consuming(queue_configs)
    except Exception as e:
        logger.error("Error en worker", error=str(e))
        sys.exit(1)


if __name__ == "__main__":
    main()
