"""
Servicios del dominio de usuarios
"""
from passlib.context import CryptContext

from src.shared.domain.exceptions import AlreadyExistsException
from .repositories import UserRepository


class UserDomainService:
    """Servicio del dominio de usuarios"""
    
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    async def ensure_email_is_unique(self, email: str) -> None:
        """Verifica que el email sea único"""
        if await self.user_repository.exists_by_email(email):
            raise AlreadyExistsException(f"User with email {email} already exists")
    
    def hash_password(self, password: str) -> str:
        """Hashea una contraseña"""
        return self.pwd_context.hash(password)
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verifica una contraseña"""
        return self.pwd_context.verify(plain_password, hashed_password)
