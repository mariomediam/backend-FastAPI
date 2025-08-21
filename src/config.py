"""
Configuración de la aplicación
"""
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Configuración de la aplicación usando Pydantic Settings"""
    
    # Base de datos
    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/hexagonal_db",
        description="URL de conexión a la base de datos"
    )
    
    # RabbitMQ
    rabbitmq_url: str = Field(
        default="amqp://guest:guest@localhost:5672/",
        description="URL de conexión a RabbitMQ"
    )
    
    # Seguridad
    secret_key: str = Field(
        default="your-secret-key-here-change-in-production",
        description="Clave secreta para JWT"
    )
    algorithm: str = Field(
        default="HS256",
        description="Algoritmo para JWT"
    )
    access_token_expire_minutes: int = Field(
        default=30,
        description="Tiempo de expiración del token en minutos"
    )
    
    # Aplicación
    debug: bool = Field(
        default=True,
        description="Modo debug"
    )
    log_level: str = Field(
        default="INFO",
        description="Nivel de logging"
    )
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Instancia global de configuración
settings = Settings()
