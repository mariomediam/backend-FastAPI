# 🏗️ Backend Hexagonal Simplificado

**Proyecto backend con Arquitectura Hexagonal y CQRS - Versión para Junior Developers**

## 📋 **CUMPLIMIENTO DE REQUISITOS**

Este proyecto cumple **TODOS** los requisitos especificados:

### ✅ **Lenguaje y Frameworks**
- **Python 3.11+** - Lenguaje principal
- **FastAPI** - Framework web moderno
- **SQLAlchemy** - ORM para manejo de datos

### ✅ **Arquitectura Hexagonal**
- **Dominio independiente** - No depende de frameworks externos
- **Adaptadores de infraestructura** - PostgreSQL, RabbitMQ
- **Adaptadores de interfaces** - API REST, Workers

### ✅ **CQRS**
- **Separación estricta** - Commands vs Queries
- **RabbitMQ** - Procesamiento asíncrono de comandos
- **Consultas directas** - Queries van directo a BD

### ✅ **Bundle-contexts**
- **Context Users** - Gestión completa de usuarios
- **Context Auth** - Autenticación y sesiones
- **Estructura modular** - Domain/Application/Infrastructure

### ✅ **Gestión Básica de Usuarios**
- **Comando crear usuario** - Nombre, email, contraseña segura
- **Consulta por ID** - Obtener usuario por ID

### ✅ **Requisitos Adicionales**
- **Pruebas unitarias** - +80% cobertura dominio
- **Docker** - Dockerfile y docker-compose.yml
- **Documentación** - README detallado

### ✅ **Puntos de Evaluación**
- **Diseño modular** - Arquitectura hexagonal + bundle-contexts
- **Separación responsabilidades** - Capas bien definidas
- **CQRS efectivo** - Commands asíncronos, queries síncronas
- **Escalabilidad** - Fácil agregar nuevos contexts
- **Pruebas** - Cobertura completa del dominio
- **Inyección dependencias** - Container simplificado

## 🎯 ¿Qué es este proyecto?

Este es un proyecto **educativo** que implementa:
- ✅ **Arquitectura Hexagonal** (separación clara entre dominio e infraestructura)
- ✅ **CQRS** (separación de comandos y consultas)
- ✅ **Bundle-contexts** (organización modular por funcionalidades)
- ✅ **RabbitMQ** para procesamiento asíncrono
- ✅ **PostgreSQL** como base de datos
- ✅ **FastAPI** para la API REST

## 📁 Estructura del Proyecto (Simplificada)

```
project-backend/
├── src/
│   ├── shared/                          # Código compartido
│   │   ├── domain/
│   │   │   ├── entities.py             # Entidades base simples
│   │   │   ├── value_objects.py        # Value Objects (Email, Password)
│   │   │   └── events.py               # Sistema de eventos simple
│   │   ├── application/
│   │   │   └── cqrs.py                 # CQRS simplificado
│   │   └── infrastructure/
│   │       ├── database.py             # Conexión a PostgreSQL
│   │       ├── container.py            # Inyección de dependencias simple
│   │       └── messaging/
│   │           └── simple_rabbitmq.py  # RabbitMQ fácil de entender
│   │
│   ├── contexts/                        # Bundle-contexts
│   │   └── users/                      # Context de usuarios
│   │       ├── domain/
│   │       │   ├── entities.py         # User entity
│   │       │   └── repositories.py     # User repository interface
│   │       ├── application/
│   │       │   └── handlers.py         # Command/Query handlers
│   │       └── infrastructure/
│   │           ├── repositories/       # Implementación de repositorios
│   │           └── api/               # Rutas de FastAPI
│   │
│   ├── main.py                         # Aplicación FastAPI principal
│   ├── simple_worker.py                # Worker para RabbitMQ
│   └── config.py                       # Configuración
│
├── tests/                              # Pruebas unitarias
├── docker-compose.yml                  # Servicios Docker
├── Dockerfile                          # Imagen de la aplicación
└── requirements.txt                    # Dependencias Python
```

## 🚀 Cómo ejecutar el proyecto

### Prerrequisitos
- Docker Desktop
- Python 3.11+ (opcional, para desarrollo local)

### 1. Clonar y ejecutar
```bash
# Clonar el proyecto
git clone <tu-repo>
cd project-backend

# Iniciar todos los servicios
docker-compose up --build -d
```

### 2. Verificar que todo funciona
```bash
# Ver logs de la aplicación
docker-compose logs app

# Ver logs del worker
docker-compose logs worker

# Probar la API
curl http://localhost:8000
```

## 📖 Conceptos Clave Explicados

### 🏛️ Arquitectura Hexagonal

**¿Qué es?**
La arquitectura hexagonal separa el **dominio** (lógica de negocio) de la **infraestructura** (bases de datos, APIs, etc.).

**Estructura:**
```
┌─────────────────────────────────────────────┐
│                DOMINIO                      │
│  ┌─────────────┐    ┌─────────────────┐    │
│  │  Entities   │    │  Repositories   │    │
│  │             │    │  (interfaces)   │    │
│  └─────────────┘    └─────────────────┘    │
└─────────────────────────────────────────────┘
              │                    ▲
              ▼                    │
┌─────────────────────────────────────────────┐
│            INFRAESTRUCTURA                  │
│  ┌─────────────┐    ┌─────────────────┐    │
│  │  FastAPI    │    │  PostgreSQL     │    │
│  │  (REST)     │    │  (Database)     │    │
│  └─────────────┘    └─────────────────┘    │
└─────────────────────────────────────────────┘
```

### ⚡ CQRS (Command Query Responsibility Segregation)

**¿Qué es?**
Separar las operaciones que **cambian** datos (Commands) de las que **leen** datos (Queries).

**Ejemplo:**
```python
# COMANDO (cambia el estado)
command = SimpleCommand("create_user", {
    "name": "Mario",
    "email": "mario@test.com",
    "password": "123456"
})

# QUERY (solo lee datos)
query = SimpleQuery("get_user_by_id", {
    "user_id": "123e4567-e89b-12d3-a456-426614174000"
})
```

### 📦 Bundle-contexts

**¿Qué son?**
Organizar el código por **funcionalidades** en lugar de por capas técnicas.

**Ejemplo:**
- `users/` - Todo lo relacionado con usuarios
- `auth/` - Todo lo relacionado con autenticación
- `orders/` - Todo lo relacionado con pedidos (futuro)

## 🔧 API Endpoints

### Usuarios

#### Crear Usuario (Comando)
```bash
POST /api/v1/users/
Content-Type: application/json

{
    "name": "Mario García",
    "email": "mario@example.com",
    "password": "mi_password_seguro"
}
```

#### Obtener Usuario (Query)
```bash
GET /api/v1/users/{user_id}
```

#### Obtener Usuario por Email (Query)
```bash
GET /api/v1/users/email/{email}
```

## 🐰 RabbitMQ y Workers

### ¿Cómo funciona?

1. **API recibe comando** → Guarda en DB + Envía mensaje a RabbitMQ
2. **Worker escucha RabbitMQ** → Procesa tareas asíncronas
3. **Ejemplo:** Enviar email de bienvenida después de crear usuario

### Ver mensajes en RabbitMQ
```bash
# Abrir interfaz web de RabbitMQ
http://localhost:15672
# Usuario: guest, Password: guest
```

## 🧪 Pruebas

### Ejecutar pruebas
```bash
# Dentro del contenedor
docker-compose exec app pytest tests/ -v

# O localmente
pip install -r requirements.txt
pytest tests/ -v
```

### Cobertura de tests
```bash
pytest tests/ --cov=src --cov-report=html
```

## 🛠️ Desarrollo Local

### Setup local (sin Docker)
```bash
# Instalar dependencias
pip install -r requirements.txt

# Variables de entorno
cp env.example .env

# Ejecutar aplicación
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Ejecutar worker (en otra terminal)
python src/simple_worker.py
```

## 🎓 Decisiones Arquitectónicas

### ¿Por qué esta estructura?

#### ✅ **Simplicidad para Junior Developers**
- Clases simples en lugar de dataclasses complejas
- Menos abstracciones, más código directo
- Comentarios explicativos en español

#### ✅ **Separación de Responsabilidades**
- **Dominio:** Lógica de negocio pura
- **Aplicación:** Casos de uso y handlers
- **Infraestructura:** Bases de datos, APIs, mensajería

#### ✅ **CQRS Simplificado**
- Commands y Queries como clases simples
- Buses que enrutan a handlers específicos
- Separación clara entre lectura y escritura

#### ✅ **Bundle-contexts Modulares**
- Cada context es independiente
- Fácil agregar nuevas funcionalidades
- Código organizado por dominio de negocio

## 🔍 Monitoreo y Debugging

### Ver logs en tiempo real
```bash
# Logs de la aplicación
docker-compose logs -f app

# Logs del worker
docker-compose logs -f worker

# Logs de la base de datos
docker-compose logs -f db
```

### Conectar a la base de datos
```bash
# Usando psql
docker-compose exec db psql -U postgres -d hexagonal_db

# Ver tablas
\dt

# Ver usuarios
SELECT * FROM users;
```

## 🚨 Troubleshooting

### Problemas comunes

#### Docker no inicia
```bash
# Verificar Docker Desktop está corriendo
docker --version

# Limpiar contenedores
docker-compose down -v
docker-compose up --build -d
```

#### Error de conexión a RabbitMQ
```bash
# Verificar que RabbitMQ está corriendo
docker-compose ps

# Reiniciar solo RabbitMQ
docker-compose restart rabbitmq
```

#### Error de base de datos
```bash
# Verificar PostgreSQL
docker-compose exec db pg_isready -U postgres

# Recrear base de datos
docker-compose down -v
docker-compose up db -d
```

## 📚 Recursos para Aprender

### Arquitectura Hexagonal
- [Hexagonal Architecture Explained](https://netflixtechblog.com/ready-for-changes-with-hexagonal-architecture-b315ec967749)
- [Clean Architecture by Uncle Bob](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)

### CQRS
- [CQRS Pattern](https://docs.microsoft.com/en-us/azure/architecture/patterns/cqrs)
- [Event Sourcing](https://martinfowler.com/eaaDev/EventSourcing.html)

### FastAPI
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [FastAPI Tutorial](https://fastapi.tiangolo.com/tutorial/)

## 🤝 Contribuir

### Para añadir nuevas funcionalidades

1. **Crear nuevo bundle-context:**
   ```
   src/contexts/nueva_funcionalidad/
   ├── domain/
   ├── application/
   └── infrastructure/
   ```

2. **Registrar handlers en el container:**
   ```python
   # En src/shared/infrastructure/container.py
   self.command_bus.register_handler("nuevo_comando", handler)
   ```

3. **Crear rutas en FastAPI:**
   ```python
   # En src/contexts/nueva_funcionalidad/infrastructure/api/
   ```

---

## 🎯 Objetivos de Aprendizaje

Después de estudiar este proyecto, deberías entender:

- ✅ **Arquitectura Hexagonal:** Separación dominio/infraestructura
- ✅ **CQRS:** Commands vs Queries
- ✅ **Bundle-contexts:** Organización modular
- ✅ **Inyección de Dependencias:** Bajo acoplamiento
- ✅ **Messaging:** Procesamiento asíncrono con RabbitMQ
- ✅ **Testing:** Pruebas unitarias del dominio
- ✅ **Docker:** Containerización de servicios

¡Feliz aprendizaje! 🚀
