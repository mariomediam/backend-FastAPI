"""
Handlers simplificados para Commands y Queries - Para Junior Developers
"""
from typing import Dict, Any
from uuid import UUID
from passlib.context import CryptContext

from ..domain.entities import User
from ..domain.repositories import UserRepository


class UserCommandHandlers:
    """
    Maneja todos los comandos relacionados con usuarios.
    Los comandos cambian el estado del sistema.
    """
    
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    async def create_user(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handler para crear un usuario.
        Recibe: {"name": str, "email": str, "password": str}
        Retorna: datos del usuario creado
        """
        name = data["name"]
        email = data["email"]
        password = data["password"]
        
        # 1. Verificar que el email no existe
        if await self.user_repository.email_exists(email):
            raise ValueError(f"Ya existe un usuario con el email: {email}")
        
        # 2. Hashear la contraseña
        hashed_password = self.pwd_context.hash(password)
        
        # 3. Crear el usuario
        user = User.create(name, email, hashed_password)
        
        # 4. Guardar en la base de datos
        saved_user = await self.user_repository.save(user)
        
        # 5. Retornar datos del usuario (sin la contraseña)
        return saved_user.to_dict()
    
    async def update_user_name(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handler para actualizar el nombre de un usuario.
        Recibe: {"user_id": str, "new_name": str}
        """
        user_id = UUID(data["user_id"])
        new_name = data["new_name"]
        
        # 1. Buscar el usuario
        user = await self.user_repository.find_by_id(user_id)
        if not user:
            raise ValueError(f"Usuario no encontrado: {user_id}")
        
        # 2. Actualizar el nombre
        user.update_name(new_name)
        
        # 3. Guardar cambios
        saved_user = await self.user_repository.save(user)
        
        return saved_user.to_dict()


class UserQueryHandlers:
    """
    Maneja todas las consultas relacionadas con usuarios.
    Las queries solo obtienen información, no cambian el estado.
    """
    
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository
    
    async def get_user_by_id(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handler para obtener un usuario por ID.
        Recibe: {"user_id": str}
        Retorna: datos del usuario o None
        """
        user_id = UUID(params["user_id"])
        
        user = await self.user_repository.find_by_id(user_id)
        if not user:
            raise ValueError(f"Usuario no encontrado: {user_id}")
        
        return user.to_dict()
    
    async def get_user_by_email(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handler para obtener un usuario por email.
        Recibe: {"email": str}
        """
        email = params["email"]
        
        user = await self.user_repository.find_by_email(email)
        if not user:
            raise ValueError(f"Usuario no encontrado con email: {email}")
        
        return user.to_dict()

