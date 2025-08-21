"""
Entidades del dominio de usuarios
"""
from typing import Optional
from uuid import UUID

from src.shared.domain.entities import AggregateRoot
from src.shared.domain.value_objects import Email, Password
from .events import UserCreatedEvent, UserUpdatedEvent


class User(AggregateRoot):
    """Entidad Usuario del dominio"""
    
    def __init__(self, name: str, email: Email, password: Password, is_active: bool = True):
        super().__init__()
        if not name or len(name.strip()) < 2:
            raise ValueError("User name must be at least 2 characters long")
        
        self.name = name.strip()
        self.email = email
        self.password = password
        self.is_active = is_active
    
    @classmethod
    def create(cls, name: str, email_value: str, hashed_password: str) -> 'User':
        """Factory method para crear un usuario"""
        email = Email(email_value)
        password = Password(hashed_password)
        
        user = cls(
            name=name.strip(),
            email=email,
            password=password
        )
        
        # Añadir evento de dominio
        user.add_domain_event(UserCreatedEvent(
            user_id=user.id,
            name=user.name,
            email=user.email.value
        ))
        
        return user
    
    def update_name(self, new_name: str) -> None:
        """Actualiza el nombre del usuario"""
        if not new_name or len(new_name.strip()) < 2:
            raise ValueError("User name must be at least 2 characters long")
        
        old_name = self.name
        self.name = new_name.strip()
        self.mark_as_updated()
        
        # Añadir evento de dominio
        self.add_domain_event(UserUpdatedEvent(
            user_id=self.id,
            old_name=old_name,
            new_name=self.name
        ))
    
    def update_email(self, new_email_value: str) -> None:
        """Actualiza el email del usuario"""
        new_email = Email(new_email_value)
        old_email = self.email.value
        self.email = new_email
        self.mark_as_updated()
        
        # Añadir evento de dominio
        self.add_domain_event(UserUpdatedEvent(
            user_id=self.id,
            old_email=old_email,
            new_email=self.email.value
        ))
    
    def deactivate(self) -> None:
        """Desactiva el usuario"""
        self.is_active = False
        self.mark_as_updated()
    
    def activate(self) -> None:
        """Activa el usuario"""
        self.is_active = True
        self.mark_as_updated()
