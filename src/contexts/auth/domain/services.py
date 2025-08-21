"""
Servicios del dominio de autenticación
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext

from src.shared.domain.exceptions import UnauthorizedException
from ...users.domain.repositories import UserRepository
from .repositories import AuthSessionRepository


class AuthDomainService:
    """Servicio del dominio de autenticación"""
    
    def __init__(
        self,
        user_repository: UserRepository,
        auth_session_repository: AuthSessionRepository,
        secret_key: str,
        algorithm: str = "HS256"
    ):
        self.user_repository = user_repository
        self.auth_session_repository = auth_session_repository
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    async def authenticate_user(self, email: str, password: str) -> Optional[Dict[str, Any]]:
        """Autentica un usuario con email y contraseña"""
        user = await self.user_repository.find_by_email(email)
        if not user:
            return None
        
        if not user.is_active:
            raise UnauthorizedException("User account is inactive")
        
        if not self.pwd_context.verify(password, user.password.hashed_value):
            return None
        
        return {
            "user_id": user.id,
            "email": user.email.value,
            "name": user.name
        }
    
    def create_access_token(
        self,
        data: Dict[str, Any],
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """Crea un token de acceso JWT"""
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=30)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Verifica y decodifica un token JWT"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except JWTError:
            return None
    
    def create_refresh_token(self, user_id: str) -> str:
        """Crea un token de refresco"""
        data = {
            "sub": user_id,
            "type": "refresh",
            "exp": datetime.utcnow() + timedelta(days=7)  # 7 días
        }
        return jwt.encode(data, self.secret_key, algorithm=self.algorithm)
    
    async def cleanup_expired_sessions(self) -> int:
        """Limpia sesiones expiradas"""
        return await self.auth_session_repository.delete_expired_sessions()
