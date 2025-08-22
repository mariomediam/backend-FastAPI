"""
Handlers simplificados para Auth Commands y Queries - Para Junior Developers
"""
import jwt
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from uuid import UUID
from passlib.context import CryptContext

from src.contexts.users.domain.repositories import UserRepository
from ..domain.entities import AuthSession
from ..domain.repositories import AuthSessionRepository


class AuthCommandHandlers:
    """
    Maneja todos los comandos relacionados con autenticación.
    Los comandos cambian el estado del sistema.
    """
    
    def __init__(self, user_repository: UserRepository, auth_repository: AuthSessionRepository, 
                 secret_key: str = "your-secret-key-here"):
        self.user_repository = user_repository
        self.auth_repository = auth_repository
        self.secret_key = secret_key
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    async def authenticate_user(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handler para autenticar un usuario (login).
        Recibe: {"email": str, "password": str}
        Retorna: datos de la sesión creada con tokens
        """
        email = data["email"]
        password = data["password"]
        
        # 1. Buscar usuario por email
        user = await self.user_repository.find_by_email(email)
        if not user:
            raise ValueError("Credenciales inválidas")
        
        # 2. Verificar contraseña
        if not self.pwd_context.verify(password, user.password.hashed_value):
            raise ValueError("Credenciales inválidas")
        
        # 3. Verificar que el usuario esté activo
        if not user.is_active:
            raise ValueError("Usuario inactivo")
        
        # 4. Generar tokens JWT
        access_token = self._create_access_token(user.id, email)
        refresh_token = self._create_refresh_token(user.id)
        
        # 5. Crear sesión
        session = AuthSession.create(
            user_id=user.id,
            email_value=email,
            access_token=access_token,
            refresh_token=refresh_token
        )
        
        # 6. Guardar sesión
        saved_session = await self.auth_repository.save(session)
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": 3600,
            "user": {
                "id": str(user.id),
                "name": user.name,
                "email": user.email.value
            },
            "session_id": str(saved_session.id)
        }
    
    async def refresh_token(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handler para renovar un token.
        Recibe: {"refresh_token": str}
        """
        refresh_token = data["refresh_token"]
        
        # 1. Verificar refresh token
        try:
            payload = jwt.decode(refresh_token, self.secret_key, algorithms=["HS256"])
            user_id = UUID(payload.get("user_id"))
        except jwt.ExpiredSignatureError:
            raise ValueError("Refresh token expirado")
        except jwt.InvalidTokenError:
            raise ValueError("Refresh token inválido")
        
        # 2. Buscar usuario
        user = await self.user_repository.find_by_id(user_id)
        if not user or not user.is_active:
            raise ValueError("Usuario no encontrado o inactivo")
        
        # 3. Generar nuevo access token
        new_access_token = self._create_access_token(user.id, user.email.value)
        
        return {
            "access_token": new_access_token,
            "token_type": "bearer",
            "expires_in": 3600
        }
    
    async def logout_user(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handler para logout de usuario.
        Recibe: {"access_token": str}
        """
        access_token = data["access_token"]
        
        # 1. Buscar sesión por token
        session = await self.auth_repository.find_by_access_token(access_token)
        if not session:
            raise ValueError("Sesión no encontrada")
        
        # 2. Revocar sesión
        session.revoke()
        await self.auth_repository.save(session)
        
        return {"message": "Logout exitoso"}
    
    def _create_access_token(self, user_id: UUID, email: str) -> str:
        """Crea un JWT access token"""
        payload = {
            "user_id": str(user_id),
            "email": email,
            "exp": datetime.utcnow() + timedelta(hours=1),
            "iat": datetime.utcnow(),
            "type": "access"
        }
        return jwt.encode(payload, self.secret_key, algorithm="HS256")
    
    def _create_refresh_token(self, user_id: UUID) -> str:
        """Crea un JWT refresh token"""
        payload = {
            "user_id": str(user_id),
            "exp": datetime.utcnow() + timedelta(days=7),
            "iat": datetime.utcnow(),
            "type": "refresh"
        }
        return jwt.encode(payload, self.secret_key, algorithm="HS256")


class AuthQueryHandlers:
    """
    Maneja todas las consultas relacionadas con autenticación.
    Las queries solo obtienen información, no cambian el estado.
    """
    
    def __init__(self, auth_repository: AuthSessionRepository, secret_key: str = "your-secret-key-here"):
        self.auth_repository = auth_repository
        self.secret_key = secret_key
    
    async def get_current_user(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handler para obtener información del usuario actual.
        Recibe: {"access_token": str}
        """
        access_token = params["access_token"]
        
        # 1. Verificar token
        try:
            payload = jwt.decode(access_token, self.secret_key, algorithms=["HS256"])
            user_id = UUID(payload.get("user_id"))
            email = payload.get("email")
        except jwt.ExpiredSignatureError:
            raise ValueError("Token expirado")
        except jwt.InvalidTokenError:
            raise ValueError("Token inválido")
        
        # 2. Buscar sesión
        session = await self.auth_repository.find_by_access_token(access_token)
        if not session or not session.is_active or session.is_expired():
            raise ValueError("Sesión inválida o expirada")
        
        return {
            "user_id": str(user_id),
            "email": email,
            "session_id": str(session.id),
            "expires_at": session.expires_at.isoformat()
        }
    
    async def get_user_sessions(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handler para obtener todas las sesiones activas de un usuario.
        Recibe: {"user_id": str}
        """
        user_id = UUID(params["user_id"])
        
        sessions = await self.auth_repository.find_active_sessions_by_user(user_id)
        
        return {
            "user_id": str(user_id),
            "active_sessions": len(sessions),
            "sessions": [session.to_dict() for session in sessions]
        }


