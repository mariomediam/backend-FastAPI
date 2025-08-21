"""
Handler para queries de usuarios
"""
from typing import Optional
from dependency_injector.wiring import Provide, inject

from src.shared.application.cqrs import QueryHandler
from src.shared.domain.exceptions import NotFoundException
from src.shared.infrastructure.container import Container
from ..queries import GetUserByIdQuery, GetUserByEmailQuery
from ..dtos import UserDto
from ...domain.repositories import UserRepository


class GetUserByIdQueryHandler(QueryHandler[Optional[UserDto]]):
    """Handler para obtener un usuario por ID"""
    
    @inject
    def __init__(
        self,
        user_repository: UserRepository = Provide[Container.user_repository]
    ):
        self.user_repository = user_repository
    
    async def handle(self, query: GetUserByIdQuery) -> UserDto:
        """Maneja la query de obtener usuario por ID"""
        user = await self.user_repository.find_by_id(query.user_id)
        if not user:
            raise NotFoundException(f"User with ID {query.user_id} not found")
        
        return UserDto.from_entity(user)


class GetUserByEmailQueryHandler(QueryHandler[Optional[UserDto]]):
    """Handler para obtener un usuario por email"""
    
    @inject
    def __init__(
        self,
        user_repository: UserRepository = Provide[Container.user_repository]
    ):
        self.user_repository = user_repository
    
    async def handle(self, query: GetUserByEmailQuery) -> UserDto:
        """Maneja la query de obtener usuario por email"""
        user = await self.user_repository.find_by_email(query.email)
        if not user:
            raise NotFoundException(f"User with email {query.email} not found")
        
        return UserDto.from_entity(user)
