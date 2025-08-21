"""
Value Objects compartidos entre contexts
"""
import re
from abc import ABC
from dataclasses import dataclass
from typing import Any


class ValueObject(ABC):
    """Clase base para Value Objects"""
    
    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, self.__class__):
            return False
        return self.__dict__ == other.__dict__
    
    def __hash__(self) -> int:
        return hash(tuple(sorted(self.__dict__.items())))


@dataclass(frozen=True)
class Email(ValueObject):
    """Value Object para email"""
    value: str
    
    def __post_init__(self):
        if not self._is_valid_email(self.value):
            raise ValueError(f"Invalid email format: {self.value}")
    
    def _is_valid_email(self, email: str) -> bool:
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Password(ValueObject):
    """Value Object para contraseña hasheada"""
    hashed_value: str
    
    def __post_init__(self):
        if not self.hashed_value:
            raise ValueError("Password hash cannot be empty")
    
    def __str__(self) -> str:
        return "[PROTECTED]"
