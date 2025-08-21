"""
Aplicación principal de FastAPI
"""
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import structlog

from src.shared.infrastructure.container import Container
from src.shared.infrastructure.messaging.rabbitmq import RabbitMQManager
from src.shared.infrastructure.messaging.consumers import RabbitMQConsumer
from src.shared.domain.exceptions import DomainException
from src.api.middleware import LoggingMiddleware, SecurityHeadersMiddleware
from src.api.routes import users, auth, health
from src.config import settings

# Configurar logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

# Container de dependencias
container = Container()
container.config.database_url.from_value(settings.database_url)
container.config.rabbitmq_url.from_value(settings.rabbitmq_url)
container.config.secret_key.from_value(settings.secret_key)
container.config.algorithm.from_value(settings.algorithm)
container.config.access_token_expire_minutes.from_value(settings.access_token_expire_minutes)
container.wire(modules=[
    "src.contexts.users.infrastructure.repositories.user_repository",
    "src.contexts.auth.infrastructure.repositories.auth_repository",
    "src.contexts.users.application.command_handlers.create_user_handler",
    "src.contexts.users.application.query_handlers.get_user_handler",
    "src.contexts.auth.application.command_handlers.authenticate_handler",
    "src.api.dependencies",
])


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manejo del ciclo de vida de la aplicación"""
    # Startup
    logger.info("Starting application")
    
    # Inicializar base de datos
    try:
        db_manager = container.database_manager()
        await db_manager.create_tables()
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error("Failed to create database tables", error=str(e))
        raise
    
    # Inicializar RabbitMQ
    try:
        rabbitmq_manager = container.rabbitmq_manager()
        await rabbitmq_manager.connect()
        
        # Iniciar consumidores en background
        consumer = RabbitMQConsumer(rabbitmq_manager)
        asyncio.create_task(consumer.start_consuming())
        
        logger.info("RabbitMQ connected and consumers started")
    except Exception as e:
        logger.error("Failed to connect to RabbitMQ", error=str(e))
        # No fallar si RabbitMQ no está disponible
    
    yield
    
    # Shutdown
    logger.info("Shutting down application")
    
    # Cerrar conexiones
    try:
        rabbitmq_manager = container.rabbitmq_manager()
        await rabbitmq_manager.disconnect()
        logger.info("RabbitMQ disconnected")
    except:
        pass


# Crear aplicación FastAPI
app = FastAPI(
    title="Hexagonal Backend",
    description="Backend con Arquitectura Hexagonal y CQRS",
    version="1.0.0",
    lifespan=lifespan
)

# Middlewares
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar orígenes permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(LoggingMiddleware)
app.add_middleware(SecurityHeadersMiddleware)

# Manejadores de excepciones
@app.exception_handler(DomainException)
async def domain_exception_handler(request, exc: DomainException):
    """Maneja excepciones del dominio"""
    return JSONResponse(
        status_code=400,
        content={"error": "Domain error", "detail": str(exc)}
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc: HTTPException):
    """Maneja excepciones HTTP"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": "HTTP error", "detail": exc.detail}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception):
    """Maneja excepciones generales"""
    logger.error("Unhandled exception", error=str(exc), exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": "An unexpected error occurred"}
    )

# Rutas
app.include_router(health.router)
app.include_router(users.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")

@app.get("/")
async def root():
    """Endpoint raíz"""
    return {
        "message": "Hexagonal Backend API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
