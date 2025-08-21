"""
Dependencias de FastAPI
"""
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dependency_injector.wiring import Provide, inject

from src.shared.infrastructure.container import Container
from src.shared.application.buses import InMemoryQueryBus
from src.contexts.auth.domain.services import AuthDomainService
from src.contexts.auth.domain.repositories import AuthSessionRepository
from src.contexts.users.domain.repositories import UserRepository
from src.contexts.users.application.queries import GetUserByIdQuery
from src.config import Settings

security = HTTPBearer()


@inject
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    user_repository: UserRepository = Depends(Provide[Container.user_repository]),
    auth_session_repository: AuthSessionRepository = Depends(Provide[Container.auth_session_repository]),
    settings: Settings = Depends(Provide[Container.config])
):
    """Obtiene el usuario actual desde el token JWT"""
    token = credentials.credentials
    
    # Crear servicio de autenticación
    auth_service = AuthDomainService(
        user_repository=user_repository,
        auth_session_repository=auth_session_repository,
        secret_key=settings.secret_key,
        algorithm=settings.algorithm
    )
    
    # Verificar token
    payload = auth_service.verify_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Verificar que la sesión existe y está activa
    session = await auth_session_repository.find_by_access_token(token)
    if not session or not session.is_active or session.is_expired():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired or invalid",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Obtener usuario
    from uuid import UUID
    user = await user_repository.find_by_id(UUID(user_id))
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user


@inject
async def get_command_bus():
    """Obtiene el bus de comandos"""
    from src.shared.application.buses import InMemoryCommandBus
    return InMemoryCommandBus()


@inject
async def get_query_bus():
    """Obtiene el bus de queries"""
    return InMemoryQueryBus()
