"""
Rutas de la API para usuarios
"""
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status

from src.shared.application.buses import CommandBus, QueryBus
from src.shared.domain.exceptions import AlreadyExistsException, NotFoundException
from src.contexts.users.application.commands import CreateUserCommand
from src.contexts.users.application.queries import GetUserByIdQuery
from src.contexts.users.domain.entities import User
from src.api.dependencies import get_command_bus, get_query_bus, get_current_user
from src.api.schemas import CreateUserRequest, UserResponse, SuccessResponse

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    request: CreateUserRequest,
    command_bus: CommandBus = Depends(get_command_bus)
):
    """Crear un nuevo usuario"""
    try:
        command = CreateUserCommand(
            name=request.name,
            email=request.email,
            password=request.password
        )
        
        user_dto = await command_bus.execute(command)
        
        return UserResponse(
            id=user_dto.id,
            name=user_dto.name,
            email=user_dto.email,
            is_active=user_dto.is_active,
            created_at=user_dto.created_at,
            updated_at=user_dto.updated_at
        )
        
    except AlreadyExistsException as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    query_bus: QueryBus = Depends(get_query_bus),
    current_user: User = Depends(get_current_user)
):
    """Obtener un usuario por ID (requiere autenticación)"""
    try:
        query = GetUserByIdQuery(user_id=user_id)
        user_dto = await query_bus.execute(query)
        
        return UserResponse(
            id=user_dto.id,
            name=user_dto.name,
            email=user_dto.email,
            is_active=user_dto.is_active,
            created_at=user_dto.created_at,
            updated_at=user_dto.updated_at
        )
        
    except NotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """Obtener información del usuario actual"""
    return UserResponse(
        id=current_user.id,
        name=current_user.name,
        email=current_user.email.value,
        is_active=current_user.is_active,
        created_at=current_user.created_at,
        updated_at=current_user.updated_at
    )
