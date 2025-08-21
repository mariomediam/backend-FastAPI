# Backend con Arquitectura Hexagonal y CQRS

Este proyecto implementa un backend robusto utilizando **Arquitectura Hexagonal** y **CQRS** (Command Query Responsibility Segregation) con **Bundle-contexts** para una organización modular y escalable.

## 🏗️ Arquitectura

### Arquitectura Hexagonal
- **Dominio independiente**: El núcleo del negocio no depende de frameworks externos
- **Puertos y Adaptadores**: Interfaces claras entre capas
- **Inversión de dependencias**: Las dependencias apuntan hacia el dominio

### CQRS (Command Query Responsibility Segregation)
- **Comandos**: Operaciones de escritura procesadas por RabbitMQ
- **Queries**: Operaciones de lectura ejecutadas directamente
- **Separación clara**: Diferentes modelos para lectura y escritura

### Bundle-contexts
- **Users Context**: Gestión de usuarios
- **Auth Context**: Autenticación y autorización
- **Shared Kernel**: Componentes compartidos entre contexts

## 🚀 Tecnologías Utilizadas

- **Python 3.11+**
- **FastAPI**: Framework web moderno y rápido
- **SQLAlchemy**: ORM para base de datos
- **PostgreSQL**: Base de datos principal
- **RabbitMQ**: Cola de mensajes para comandos
- **Pika**: Cliente Python para RabbitMQ
- **JWT**: Autenticación basada en tokens
- **Docker**: Containerización
- **Pytest**: Testing framework

## 📁 Estructura del Proyecto

```
project-backend/
├── src/
│   ├── shared/                     # Shared Kernel
│   │   ├── domain/                 # Entidades y VO compartidos
│   │   ├── application/            # CQRS base
│   │   └── infrastructure/         # DB, messaging, container
│   ├── contexts/                   # Bundle-contexts
│   │   ├── users/                  # Context de usuarios
│   │   │   ├── domain/             # Entidades, eventos, servicios
│   │   │   ├── application/        # Commands, queries, handlers
│   │   │   └── infrastructure/     # Repositorios, modelos
│   │   └── auth/                   # Context de autenticación
│   │       ├── domain/
│   │       ├── application/
│   │       └── infrastructure/
│   ├── api/                        # Capa de presentación
│   │   ├── routes/                 # Endpoints REST
│   │   ├── schemas.py              # Esquemas Pydantic
│   │   └── dependencies.py         # Dependencias FastAPI
│   ├── config.py                   # Configuración
│   └── main.py                     # Aplicación principal
├── tests/                          # Pruebas unitarias
├── docker-compose.yml              # Servicios Docker
├── Dockerfile                      # Imagen de la aplicación
├── requirements.txt                # Dependencias Python
└── README.md
```

## 🛠️ Instalación y Configuración

### Prerrequisitos
- Docker y Docker Compose
- Python 3.11+ (para desarrollo local)

### 1. Clonar el Repositorio
```bash
git clone <repository-url>
cd project-backend
```

### 2. Configurar Variables de Entorno
```bash
cp env.example .env
# Editar .env con tus configuraciones
```

### 3. Ejecutar con Docker
```bash
# Iniciar todos los servicios
docker-compose up -d

# Ver logs
docker-compose logs -f app
```

### 4. Desarrollo Local (Opcional)
```bash
# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# o
venv\Scripts\activate     # Windows

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar aplicación
uvicorn src.main:app --reload
```

## 🔧 Servicios Disponibles

| Servicio | Puerto | Descripción |
|----------|--------|-------------|
| API | 8000 | Aplicación FastAPI |
| PostgreSQL | 5432 | Base de datos |
| RabbitMQ | 5672 | Cola de mensajes |
| RabbitMQ Management | 15672 | UI de RabbitMQ |

## 📚 API Endpoints

### Autenticación
- `POST /api/v1/auth/login` - Iniciar sesión
- `POST /api/v1/auth/logout` - Cerrar sesión

### Usuarios
- `POST /api/v1/users/` - Crear usuario
- `GET /api/v1/users/{id}` - Obtener usuario por ID
- `GET /api/v1/users/me` - Obtener usuario actual

### Salud
- `GET /health` - Estado de la aplicación
- `GET /health/ready` - Readiness check

### Documentación
- `GET /docs` - Swagger UI
- `GET /redoc` - ReDoc

## 🧪 Pruebas

### Ejecutar Todas las Pruebas
```bash
# Con Docker
docker-compose exec app pytest

# Local
pytest
```

### Ejecutar con Cobertura
```bash
pytest --cov=src --cov-report=html --cov-report=term-missing
```

### Ver Reporte de Cobertura
```bash
# Abrir coverage_html/index.html en el navegador
open htmlcov/index.html
```

## 📊 Cobertura de Pruebas

El proyecto mantiene una cobertura de pruebas superior al **80%** enfocándose en:
- Entidades del dominio
- Value Objects
- Servicios de dominio
- Casos de uso
- Eventos de dominio

## 🏛️ Decisiones Arquitectónicas

### 1. Arquitectura Hexagonal
**¿Por qué?**
- **Independencia del dominio**: El core business no depende de tecnologías externas
- **Testabilidad**: Fácil testing al poder mockear adaptadores
- **Flexibilidad**: Cambiar tecnologías sin afectar el dominio

**Implementación:**
- **Dominio**: Entidades, Value Objects, Servicios de Dominio
- **Puertos**: Interfaces (repositorios, servicios externos)
- **Adaptadores**: Implementaciones concretas (SQLAlchemy, RabbitMQ)

### 2. CQRS
**¿Por qué?**
- **Separación de responsabilidades**: Comandos vs Queries
- **Escalabilidad**: Diferentes optimizaciones para lectura/escritura
- **Procesamiento asíncrono**: Comandos procesados por workers

**Implementación:**
- **Command Bus**: Enruta comandos a sus handlers
- **Query Bus**: Enruta queries a sus handlers
- **RabbitMQ + Pika**: Procesamiento asíncrono de comandos

### 3. Bundle-contexts
**¿Por qué?**
- **Modularidad**: Cada context es independiente
- **Escalabilidad**: Fácil añadir nuevos contexts
- **Mantenibilidad**: Código organizado por dominio de negocio

**Implementación:**
- **Users Context**: Gestión completa de usuarios
- **Auth Context**: Autenticación y sesiones
- **Shared Kernel**: Componentes compartidos

### 4. Inyección de Dependencias
**¿Por qué?**
- **Bajo acoplamiento**: Componentes no dependen de implementaciones concretas
- **Testabilidad**: Fácil mockear dependencias
- **Configuración centralizada**: Un solo lugar para configurar dependencias

**Implementación:**
- **dependency-injector**: Container de DI
- **Providers**: Configuración de dependencias
- **Wiring**: Inyección automática

### 5. Event-Driven Architecture
**¿Por qué?**
- **Desacoplamiento**: Contexts comunican via eventos
- **Auditabilidad**: Registro de todos los cambios
- **Integración**: Fácil integración con sistemas externos

**Implementación:**
- **Domain Events**: Eventos del dominio
- **Integration Events**: Eventos entre contexts
- **RabbitMQ**: Transporte de eventos

## 🔒 Seguridad

### Autenticación
- **JWT Tokens**: Autenticación stateless
- **Refresh Tokens**: Renovación segura de tokens
- **Session Management**: Control de sesiones activas

### Autorización
- **Bearer Token**: Protección de endpoints
- **User Context**: Verificación de usuario actual

### Seguridad General
- **Password Hashing**: bcrypt para contraseñas
- **Security Headers**: Headers de seguridad HTTP
- **Input Validation**: Validación con Pydantic

## 📈 Monitoreo y Logging

### Logging Estructurado
- **structlog**: Logging JSON estructurado
- **Request Logging**: Log de todas las peticiones
- **Error Tracking**: Captura y log de errores

### Métricas
- **Health Checks**: Endpoints de salud
- **Readiness Checks**: Verificación de dependencias

## 🚀 Despliegue

### Docker
```bash
# Construir imagen
docker build -t hexagonal-backend .

# Ejecutar contenedor
docker run -p 8000:8000 hexagonal-backend
```

### Docker Compose (Recomendado)
```bash
# Producción
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

## 🔄 Flujo de Desarrollo

### Añadir Nuevo Context
1. Crear estructura de directorios: `src/contexts/nuevo_context/`
2. Implementar dominio: entidades, eventos, servicios
3. Implementar aplicación: comandos, queries, handlers
4. Implementar infraestructura: repositorios, modelos
5. Registrar en el container de DI
6. Añadir rutas API
7. Escribir pruebas

### Añadir Nueva Funcionalidad
1. Definir en el dominio (entidades, eventos)
2. Crear comando/query
3. Implementar handler
4. Añadir endpoint API
5. Escribir pruebas
6. Documentar

## 🤝 Contribución

1. Fork el proyecto
2. Crear branch de feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit cambios (`git commit -m 'Añadir nueva funcionalidad'`)
4. Push al branch (`git push origin feature/nueva-funcionalidad`)
5. Crear Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para detalles.

## 📞 Soporte

Para soporte y preguntas:
- Crear issue en GitHub
- Revisar documentación en `/docs`
- Consultar logs de la aplicación

## 📚 Documentación Adicional

- [Sistema de Mensajería con Pika](docs/PIKA_MESSAGING.md) - Guía detallada del sistema de mensajería

---

## 🎯 Próximos Pasos

- [ ] Implementar cache con Redis
- [ ] Añadir métricas con Prometheus
- [ ] Implementar rate limiting
- [ ] Añadir más contexts de negocio
- [ ] Implementar Event Sourcing
- [ ] Añadir integración continua
- [ ] Documentación de API con OpenAPI 3.0
