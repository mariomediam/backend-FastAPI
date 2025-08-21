# Sistema de Mensajería con RabbitMQ y Pika

Este documento explica cómo funciona el sistema de mensajería del proyecto utilizando RabbitMQ con Pika en lugar de Celery.

## 🏗️ Arquitectura de Mensajería

### Componentes Principales

1. **RabbitMQ Manager** (`src/shared/infrastructure/messaging/rabbitmq.py`)
   - Gestiona conexiones asíncronas con RabbitMQ usando aio-pika
   - Publica mensajes a exchanges
   - Configura colas y bindings

2. **Pika Worker** (`src/shared/infrastructure/messaging/pika_worker.py`)
   - Worker síncrono que procesa mensajes usando pika
   - Maneja múltiples colas simultáneamente
   - Procesamiento robusto con manejo de errores

3. **Consumer Asíncrono** (`src/shared/infrastructure/messaging/consumers.py`)
   - Consumidor asíncrono para la aplicación principal
   - Integrado con el ciclo de vida de FastAPI

## 🔄 Flujo de Mensajes

### 1. Publicación de Eventos (Asíncrono)
```python
# Desde un command handler
await self.rabbitmq_manager.publish_message(
    routing_key="users.UserCreatedEvent",
    message=event.to_dict()
)
```

### 2. Procesamiento por Worker (Síncrono)
```python
# Worker de Pika procesa el mensaje
def process_user_created(message: Dict[str, Any]) -> Dict[str, Any]:
    # Lógica de procesamiento
    return {"status": "success"}
```

## 📋 Configuración de Colas

### Exchange Principal
- **Nombre**: `domain_events`
- **Tipo**: `topic`
- **Durable**: `true`

### Colas Configuradas

| Cola | Routing Key | Propósito |
|------|-------------|-----------|
| `users_events` | `users.*` | Eventos del contexto de usuarios |
| `auth_events` | `auth.*` | Eventos del contexto de autenticación |
| `integration_events` | `integration.*` | Eventos de integración entre contexts |

## 🚀 Ejecutar el Worker

### Con Docker (Recomendado)
```bash
# El worker se inicia automáticamente con docker-compose
docker-compose up -d

# Ver logs del worker
docker-compose logs -f worker
```

### Localmente
```bash
# Desde el directorio raíz del proyecto
python src/worker.py
```

## 🧪 Probar el Sistema

### Script de Prueba
```bash
# Enviar mensajes de prueba
python scripts/test_worker.py
```

### Mensajes de Ejemplo

#### Evento de Usuario Creado
```json
{
    "event_id": "uuid",
    "occurred_on": "2024-01-15T10:30:00",
    "user_id": "uuid",
    "name": "Juan Pérez",
    "email": "juan@example.com",
    "event_type": "UserCreated"
}
```

#### Evento de Autenticación
```json
{
    "event_id": "uuid",
    "occurred_on": "2024-01-15T10:30:00",
    "user_id": "uuid",
    "email": "juan@example.com",
    "session_id": "uuid",
    "event_type": "UserAuthenticated"
}
```

## 🔧 Configuración

### Variables de Entorno
```env
RABBITMQ_URL=amqp://guest:guest@localhost:5672/
```

### Configuración del Worker
```python
# Registrar handlers
worker.register_handler('users.UserCreatedEvent', MessageProcessor.process_user_created)
worker.register_handler('auth.*', MessageProcessor.process_auth_event)

# Configurar colas
queue_configs = [
    {'queue': 'users_events', 'routing_key': 'users.*'},
    {'queue': 'auth_events', 'routing_key': 'auth.*'}
]
```

## 📊 Monitoreo

### Logs del Worker
```bash
# Ver logs en tiempo real
docker-compose logs -f worker

# Logs específicos de un servicio
docker-compose logs worker | grep "ERROR"
```

### RabbitMQ Management UI
- **URL**: http://localhost:15672
- **Usuario**: guest
- **Contraseña**: guest

### Métricas Importantes
- Mensajes en cola
- Tasa de procesamiento
- Errores de procesamiento
- Conexiones activas

## 🛠️ Desarrollo

### Añadir Nuevo Tipo de Evento

1. **Crear el procesador**:
```python
@staticmethod
def process_new_event(message: Dict[str, Any]) -> Dict[str, Any]:
    # Lógica de procesamiento
    return {"status": "success"}
```

2. **Registrar el handler**:
```python
worker.register_handler('context.NewEvent', MessageProcessor.process_new_event)
```

3. **Configurar la cola** (si es necesaria):
```python
{'queue': 'new_events', 'routing_key': 'context.*'}
```

### Patrones de Routing Key

- `users.*` - Todos los eventos de usuarios
- `users.UserCreatedEvent` - Evento específico
- `auth.UserAuthenticatedEvent` - Evento de autenticación
- `integration.*` - Eventos de integración

## 🚨 Manejo de Errores

### Estrategias Implementadas

1. **Acknowledgment Manual**: Los mensajes se confirman solo después del procesamiento exitoso
2. **No Requeue en Error**: Mensajes con error no se reencolan para evitar loops
3. **Logging Detallado**: Todos los errores se registran con contexto
4. **Graceful Shutdown**: El worker se cierra correctamente con señales del sistema

### Ejemplo de Manejo de Error
```python
try:
    result = handler(message)
    channel.basic_ack(delivery_tag=method.delivery_tag)
except Exception as e:
    logger.error("Error procesando mensaje", error=str(e))
    channel.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
```

## 🔄 Comparación con Celery

| Aspecto | Pika | Celery |
|---------|------|--------|
| **Complejidad** | Menor | Mayor |
| **Control** | Más directo | Más abstracto |
| **Dependencias** | Solo RabbitMQ | Redis/RabbitMQ + Celery |
| **Flexibilidad** | Alta | Media |
| **Curva de aprendizaje** | Menor | Mayor |

## 🎯 Ventajas de Usar Pika

1. **Control Directo**: Manejo directo de la conexión y mensajes
2. **Menos Dependencias**: Solo necesita pika y RabbitMQ
3. **Flexibilidad**: Fácil personalización del comportamiento
4. **Rendimiento**: Menor overhead comparado con Celery
5. **Simplicidad**: Lógica más directa y comprensible

## 📝 Notas Importantes

- El worker usa conexiones síncronas (pika) para procesamiento robusto
- La aplicación principal usa conexiones asíncronas (aio-pika)
- Los mensajes son persistentes por defecto
- Se usa QoS para controlar la carga del worker
- El worker soporta múltiples colas simultáneamente
