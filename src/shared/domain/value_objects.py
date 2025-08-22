"""
Value Objects simples - Versión para Junior Developers
"""
import re


class Email:
    """
    Value Object simple para email.
    Valida formato y es inmutable.
    """
    
    def __init__(self, value: str):
        if not self._is_valid_email(value):
            raise ValueError(f"Email inválido: {value}")
        self.value = value
    
    def _is_valid_email(self, email: str) -> bool:
        """Valida formato de email básico"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def __str__(self) -> str:
        return self.value
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Email):
            return False
        return self.value == other.value
    
    def __hash__(self) -> int:
        return hash(self.value)


class HashedPassword:
    """
    Value Object simple para contraseña hasheada.
    Solo almacena el hash, nunca la contraseña en texto plano.
    """
    
    def __init__(self, hashed_value: str):
        if not hashed_value or len(hashed_value) < 10:
            raise ValueError("Hash de contraseña inválido")
        self.hashed_value = hashed_value
    
    def __str__(self) -> str:
        return "[CONTRASEÑA PROTEGIDA]"
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, HashedPassword):
            return False
        return self.hashed_value == other.hashed_value
    
    def __hash__(self) -> int:
        return hash(self.hashed_value)
