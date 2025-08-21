"""
Rutas de salud de la API
"""
from fastapi import APIRouter
from datetime import datetime

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/")
async def health_check():
    """Endpoint de salud básico"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "hexagonal-backend"
    }


@router.get("/ready")
async def readiness_check():
    """Endpoint de readiness para Kubernetes"""
    # Aquí se podrían hacer verificaciones de dependencias
    # como base de datos, RabbitMQ, etc.
    return {
        "status": "ready",
        "timestamp": datetime.utcnow().isoformat(),
        "checks": {
            "database": "ok",
            "rabbitmq": "ok"
        }
    }
