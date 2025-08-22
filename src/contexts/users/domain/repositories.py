"""
Repositorio de usuarios simplificado - Para Junior Developers
"""
from typing import Optional
from uuid import UUID
from .entities import User


class UserRepository:
    """
    Interfaz simple del repositorio de usuarios.
    Define qué operaciones podemos hacer con usuarios en la base de datos.
    """
    
    async def save(self, user: User) -> User:
        """
        Guarda un usuario en la base de datos.
        Si es nuevo, lo crea. Si existe, lo actualiza.
        """
        raise NotImplementedError("Debe ser implementado por la clase hija")
    
    async def find_by_id(self, user_id: UUID) -> Optional[User]:
        """Busca un usuario por su ID único"""
        raise NotImplementedError("Debe ser implementado por la clase hija")
    
    async def find_by_email(self, email: str) -> Optional[User]:
        """Busca un usuario por su email"""
        raise NotImplementedError("Debe ser implementado por la clase hija")
    
    async def email_exists(self, email: str) -> bool:
        """Verifica si ya existe un usuario con ese email"""
        user = await self.find_by_email(email)
        return user is not None
    
    async def delete_by_id(self, user_id: UUID) -> bool:
        """Elimina un usuario por su ID"""
        raise NotImplementedError("Debe ser implementado por la clase hija")
