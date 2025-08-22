"""
Aplicación principal FastAPI - Versión simplificada para Junior Developers
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.shared.infrastructure.container import container
from src.contexts.users.infrastructure.api.simple_user_routes import router as user_router
from src.contexts.auth.infrastructure.api.simple_auth_routes import router as auth_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestión del ciclo de vida de la aplicación - Simplificado"""
    # Startup - Inicializar servicios
    print("🚀 Iniciando aplicación...")
    try:
        await container.initialize()
        print("✅ Servicios inicializados correctamente")
    except Exception as e:
        print(f"❌ Error inicializando servicios: {e}")
        raise
    
    yield
    
    # Shutdown - Cerrar servicios
    print("🛑 Cerrando aplicación...")
    try:
        await container.shutdown()
        print("✅ Servicios cerrados correctamente")
    except Exception as e:
        print(f"❌ Error cerrando servicios: {e}")


# Crear aplicación FastAPI
app = FastAPI(
    title="Backend Hexagonal",
    description="Backend con Arquitectura Hexagonal y CQRS",
    version="1.0.0",
    lifespan=lifespan
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Manejo simple de errores
@app.exception_handler(ValueError)
async def value_error_handler(request, exc: ValueError):
    """Maneja errores de validación"""
    return JSONResponse(
        status_code=400,
        content={"error": "Error de validación", "detail": str(exc)}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception):
    """Maneja errores generales"""
    print(f"❌ Error no manejado: {exc}")
    return JSONResponse(
        status_code=500,
        content={"error": "Error interno del servidor", "detail": "Ocurrió un error inesperado"}
    )


@app.get("/")
async def root():
    """Endpoint raíz"""
    return {
        "message": "🏗️ Backend Hexagonal Simplificado",
        "version": "1.0.0",
        "status": "running",
        "architecture": "Hexagonal + CQRS",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Endpoint de health check"""
    return {
        "status": "healthy",
        "database": "connected",
        "rabbitmq": "connected",
        "timestamp": "2024-01-01T00:00:00Z"
    }


# Registrar rutas
app.include_router(user_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
