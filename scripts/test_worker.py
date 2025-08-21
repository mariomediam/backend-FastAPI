"""
Script para probar el worker de Pika enviando mensajes de prueba
"""
import json
import sys
import os
import pika
from datetime import datetime
from uuid import uuid4

# Añadir el directorio src al path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from config import settings


def send_test_messages():
    """Envía mensajes de prueba a RabbitMQ"""
    try:
        # Conectar a RabbitMQ
        parameters = pika.URLParameters(settings.rabbitmq_url)
        connection = pika.BlockingConnection(parameters)
        channel = connection.channel()
        
        # Declarar exchange
        channel.exchange_declare(
            exchange='domain_events',
            exchange_type='topic',
            durable=True
        )
        
        # Mensaje de prueba para usuario creado
        user_created_message = {
            "event_id": str(uuid4()),
            "occurred_on": datetime.utcnow().isoformat(),
            "user_id": str(uuid4()),
            "name": "Usuario de Prueba",
            "email": "test@example.com",
            "event_type": "UserCreated"
        }
        
        # Enviar mensaje de usuario creado
        channel.basic_publish(
            exchange='domain_events',
            routing_key='users.UserCreatedEvent',
            body=json.dumps(user_created_message),
            properties=pika.BasicProperties(
                delivery_mode=2,  # Hacer el mensaje persistente
                content_type='application/json'
            )
        )
        
        print(f"✅ Mensaje de usuario creado enviado: {user_created_message['user_id']}")
        
        # Mensaje de prueba para usuario autenticado
        user_auth_message = {
            "event_id": str(uuid4()),
            "occurred_on": datetime.utcnow().isoformat(),
            "user_id": str(uuid4()),
            "email": "auth@example.com",
            "session_id": str(uuid4()),
            "event_type": "UserAuthenticated"
        }
        
        # Enviar mensaje de autenticación
        channel.basic_publish(
            exchange='domain_events',
            routing_key='auth.UserAuthenticatedEvent',
            body=json.dumps(user_auth_message),
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type='application/json'
            )
        )
        
        print(f"✅ Mensaje de autenticación enviado: {user_auth_message['user_id']}")
        
        # Mensaje de integración
        integration_message = {
            "event_id": str(uuid4()),
            "occurred_on": datetime.utcnow().isoformat(),
            "user_id": str(uuid4()),
            "name": "Usuario Integración",
            "email": "integration@example.com",
            "event_type": "UserCreatedIntegration"
        }
        
        # Enviar mensaje de integración
        channel.basic_publish(
            exchange='domain_events',
            routing_key='integration.users.created',
            body=json.dumps(integration_message),
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type='application/json'
            )
        )
        
        print(f"✅ Mensaje de integración enviado: {integration_message['user_id']}")
        
        connection.close()
        print("\n🎉 Todos los mensajes de prueba enviados correctamente!")
        print("Verifica los logs del worker para confirmar el procesamiento.")
        
    except Exception as e:
        print(f"❌ Error enviando mensajes de prueba: {e}")
        sys.exit(1)


if __name__ == "__main__":
    print("🧪 Enviando mensajes de prueba al worker de Pika...")
    send_test_messages()
