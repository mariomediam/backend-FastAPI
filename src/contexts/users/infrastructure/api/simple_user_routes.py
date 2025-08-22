"""
Rutas simplificadas para usuarios - Para Junior Developers
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any

from src.shared.infrastructure.container import container
from src.shared.application.cqrs import SimpleCommand, SimpleQuery

router = APIRouter(prefix="/users", tags=["users"])


# Modelos de request/response simplificados
class CreateUserRequest(BaseModel):
    name: str
    email: str
    password: str


class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    is_active: bool
    created_at: str
    updated_at: str


@router.post("/", response_model=UserResponse)
async def create_user(request: CreateUserRequest):
    """
    Crea un nuevo usuario.
    Comando que se procesa a través del command bus.
    """
    try:
        # Crear comando
        command = SimpleCommand("create_user", {
            "name": request.name,
            "email": request.email,
            "password": request.password
        })
        
        # Ejecutar comando a través del bus
        result = await container.command_bus.execute(command)
        
        # También enviar a RabbitMQ para procesamiento asíncrono (si está disponible)
        try:
            await container.rabbitmq.send_command("create_user", {
                "name": request.name,
                "email": request.email,
                "user_id": result["id"]
            })
        except Exception as e:
            print(f"⚠️  No se pudo enviar comando a RabbitMQ: {e}")
        
        return UserResponse(**result)
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"❌ Error creando usuario: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: str):
    """
    Obtiene un usuario por ID.
    Query que se ejecuta directamente contra la base de datos.
    """
    try:
        # Crear query
        query = SimpleQuery("get_user_by_id", {"user_id": user_id})
        
        # Ejecutar query a través del bus
        result = await container.query_bus.execute(query)
        
        return UserResponse(**result)
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"❌ Error obteniendo usuario: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")


@router.get("/email/{email}", response_model=UserResponse)
async def get_user_by_email(email: str):
    """
    Obtiene un usuario por email.
    Query que se ejecuta directamente contra la base de datos.
    """
    try:
        # Crear query
        query = SimpleQuery("get_user_by_email", {"email": email})
        
        # Ejecutar query a través del bus
        result = await container.query_bus.execute(query)
        
        return UserResponse(**result)
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"❌ Error obteniendo usuario por email: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")


@router.put("/{user_id}/name")
async def update_user_name(user_id: str, new_name: str):
    """
    Actualiza el nombre de un usuario.
    Comando que se procesa a través del command bus.
    """
    try:
        # Crear comando
        command = SimpleCommand("update_user_name", {
            "user_id": user_id,
            "new_name": new_name
        })
        
        # Ejecutar comando a través del bus
        result = await container.command_bus.execute(command)
        
        return {"message": "Nombre actualizado correctamente", "user": result}
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"❌ Error actualizando usuario: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")
