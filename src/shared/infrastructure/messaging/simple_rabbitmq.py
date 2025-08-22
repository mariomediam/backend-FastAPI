"""
RabbitMQ simplificado - Para Junior Developers
"""
import json
import asyncio
from typing import Dict, Any
import aio_pika
from aio_pika import connect, Message


class SimpleRabbitMQ:
    """
    Cliente RabbitMQ simplificado.
    Maneja conexiones y envío de mensajes de forma fácil de entender.
    """
    
    def __init__(self, connection_url: str):
        self.connection_url = connection_url
        self.connection = None
        self.channel = None
        self.queue = None
    
    async def connect(self):
        """Conecta a RabbitMQ y prepara el canal"""
        try:
            self.connection = await connect(self.connection_url)
            self.channel = await self.connection.channel()
            
            # Crear cola para comandos
            self.queue = await self.channel.declare_queue(
                "commands",
                durable=True  # La cola persiste si RabbitMQ se reinicia
            )
            
            print("✅ Conectado a RabbitMQ")
        except Exception as e:
            print(f"❌ Error conectando a RabbitMQ: {e}")
            raise
    
    async def send_command(self, command_type: str, data: Dict[str, Any]):
        """
        Envía un comando a la cola de RabbitMQ.
        Los comandos se procesan de forma asíncrona.
        """
        if not self.channel:
            raise RuntimeError("No hay conexión a RabbitMQ")
        
        # Crear mensaje
        message_data = {
            "type": command_type,
            "data": data,
            "timestamp": asyncio.get_event_loop().time()
        }
        
        message = Message(
            json.dumps(message_data).encode(),
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT  # Mensaje persiste en disco
        )
        
        # Enviar mensaje
        await self.channel.default_exchange.publish(
            message,
            routing_key="commands"
        )
        
        print(f"📤 Comando enviado: {command_type}")
    
    async def start_consumer(self, handler_function):
        """
        Inicia un consumidor que procesa mensajes de la cola.
        handler_function: función que procesa cada mensaje
        """
        if not self.queue:
            raise RuntimeError("No hay cola configurada")
        
        async def process_message(message: aio_pika.IncomingMessage):
            """Procesa un mensaje individual"""
            try:
                # Decodificar mensaje
                message_data = json.loads(message.body.decode())
                
                print(f"📥 Procesando comando: {message_data['type']}")
                
                # Procesar con el handler
                await handler_function(message_data)
                
                # Confirmar que el mensaje fue procesado
                message.ack()
                
                print(f"✅ Comando procesado: {message_data['type']}")
                
            except Exception as e:
                print(f"❌ Error procesando mensaje: {e}")
                # Rechazar mensaje (va a dead letter queue si está configurada)
                message.reject(requeue=False)
        
        # Configurar consumidor
        await self.queue.consume(process_message)
        print("🎧 Consumidor iniciado, esperando mensajes...")
    
    async def disconnect(self):
        """Cierra la conexión a RabbitMQ"""
        if self.connection:
            await self.connection.close()
            print("👋 Desconectado de RabbitMQ")

