"""
Rutas simplificadas para autenticación - Para Junior Developers
"""
from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Dict, Any

from src.shared.infrastructure.container import container
from src.shared.application.cqrs import SimpleCommand, SimpleQuery

router = APIRouter(prefix="/auth", tags=["authentication"])
security = HTTPBearer()


# Modelos de request/response simplificados
class LoginRequest(BaseModel):
    email: str
    password: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class AuthResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
    expires_in: int
    user: Dict[str, Any]


class CurrentUserResponse(BaseModel):
    user_id: str
    email: str
    session_id: str
    expires_at: str


@router.post("/login", response_model=AuthResponse)
async def login(request: LoginRequest):
    """
    Autentica un usuario y retorna tokens de acceso.
    Comando que se procesa a través del command bus.
    """
    try:
        # Crear comando de autenticación
        command = SimpleCommand("authenticate_user", {
            "email": request.email,
            "password": request.password
        })
        
        # Ejecutar comando a través del bus
        result = await container.command_bus.execute(command)
        
        # También enviar a RabbitMQ para procesamiento asíncrono (si está disponible)
        try:
            await container.rabbitmq.send_command("user_authenticated", {
                "email": request.email,
                "user_id": result["user"]["id"],
                "session_id": result["session_id"]
            })
        except Exception as e:
            print(f"⚠️  No se pudo enviar evento de autenticación a RabbitMQ: {e}")
        
        return AuthResponse(**result)
        
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        print(f"❌ Error en login: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")


@router.post("/refresh")
async def refresh_token(request: RefreshTokenRequest):
    """
    Renueva un access token usando el refresh token.
    Comando que se procesa a través del command bus.
    """
    try:
        # Crear comando de refresh
        command = SimpleCommand("refresh_token", {
            "refresh_token": request.refresh_token
        })
        
        # Ejecutar comando a través del bus
        result = await container.command_bus.execute(command)
        
        return result
        
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        print(f"❌ Error renovando token: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")


@router.post("/logout")
async def logout(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Cierra la sesión del usuario (logout).
    Comando que se procesa a través del command bus.
    """
    try:
        # Crear comando de logout
        command = SimpleCommand("logout_user", {
            "access_token": credentials.credentials
        })
        
        # Ejecutar comando a través del bus
        result = await container.command_bus.execute(command)
        
        return result
        
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        print(f"❌ Error en logout: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")


@router.get("/me", response_model=CurrentUserResponse)
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Obtiene información del usuario actual basado en su token.
    Query que se ejecuta directamente contra la base de datos.
    """
    try:
        # Crear query
        query = SimpleQuery("get_current_user", {
            "access_token": credentials.credentials
        })
        
        # Ejecutar query a través del bus
        result = await container.query_bus.execute(query)
        
        return CurrentUserResponse(**result)
        
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        print(f"❌ Error obteniendo usuario actual: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")


@router.get("/sessions/{user_id}")
async def get_user_sessions(user_id: str, credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Obtiene todas las sesiones activas de un usuario.
    Query que se ejecuta directamente contra la base de datos.
    """
    try:
        # Primero verificar que el usuario actual puede ver estas sesiones
        current_user_query = SimpleQuery("get_current_user", {
            "access_token": credentials.credentials
        })
        current_user = await container.query_bus.execute(current_user_query)
        
        # Solo permitir ver las propias sesiones
        if current_user["user_id"] != user_id:
            raise HTTPException(status_code=403, detail="No tienes permisos para ver estas sesiones")
        
        # Crear query para sesiones
        query = SimpleQuery("get_user_sessions", {"user_id": user_id})
        
        # Ejecutar query a través del bus
        result = await container.query_bus.execute(query)
        
        return result
        
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error obteniendo sesiones: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")


