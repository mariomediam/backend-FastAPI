"""
Rutas de la API para autenticación
"""
from fastapi import APIRouter, Depends, HTTPException, status

from src.shared.application.buses import CommandBus
from src.shared.domain.exceptions import UnauthorizedException
from src.contexts.auth.application.commands import AuthenticateUserCommand
from src.api.dependencies import get_command_bus
from src.api.schemas import LoginRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
async def login(
    request: LoginRequest,
    command_bus: CommandBus = Depends(get_command_bus)
):
    """Autenticar usuario y obtener token"""
    try:
        command = AuthenticateUserCommand(
            email=request.email,
            password=request.password
        )
        
        token_dto = await command_bus.execute(command)
        
        return TokenResponse(
            access_token=token_dto.access_token,
            refresh_token=token_dto.refresh_token,
            token_type=token_dto.token_type,
            expires_at=token_dto.expires_at,
            user_id=token_dto.user_id
        )
        
    except UnauthorizedException as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"}
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.post("/logout")
async def logout():
    """Cerrar sesión (placeholder)"""
    # En una implementación completa, aquí se invalidaría la sesión
    return {"message": "Logged out successfully"}
