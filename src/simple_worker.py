"""
Worker simplificado para procesar comandos de RabbitMQ - Para Junior Developers
"""
import sys
import os
import asyncio

# Añadir src al path para imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.shared.infrastructure.container import container


async def process_command(message_data):
    """
    Procesa un comando recibido de RabbitMQ.
    Esta función se llama por cada mensaje que llega.
    """
    command_type = message_data["type"]
    data = message_data["data"]
    
    print(f"📝 Procesando comando: {command_type}")
    
    try:
        if command_type == "create_user":
            # Procesar creación de usuario (ej: enviar email de bienvenida)
            print(f"👋 Enviando email de bienvenida a: {data.get('email')}")
            await asyncio.sleep(1)  # Simular procesamiento
            print(f"✅ Email enviado correctamente")
            
        elif command_type == "update_user":
            # Procesar actualización de usuario
            print(f"🔄 Procesando actualización de usuario: {data.get('user_id')}")
            await asyncio.sleep(0.5)  # Simular procesamiento
            print(f"✅ Actualización procesada")
            
        else:
            print(f"⚠️  Tipo de comando desconocido: {command_type}")
    
    except Exception as e:
        print(f"❌ Error procesando comando {command_type}: {e}")
        raise


async def main():
    """Función principal del worker"""
    print("🚀 Iniciando Worker Simplificado...")
    
    try:
        # Inicializar container
        await container.initialize()
        
        # Iniciar consumidor
        await container.rabbitmq.start_consumer(process_command)
        
        # Mantener el worker corriendo
        print("🎧 Worker esperando mensajes... (Ctrl+C para detener)")
        while True:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        print("\n⏹️  Deteniendo worker...")
    except Exception as e:
        print(f"❌ Error en worker: {e}")
    finally:
        await container.shutdown()
        print("👋 Worker detenido")


if __name__ == "__main__":
    asyncio.run(main())

