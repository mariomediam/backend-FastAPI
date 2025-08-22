"""
Entidad User simplificada - Para Junior Developers
"""
from src.shared.domain.entities import DomainEntity
from src.shared.domain.value_objects import Email, HashedPassword
from src.shared.domain.events import EventTypes


class User(DomainEntity):
    """
    Entidad Usuario del dominio - Versión simplificada.
    Representa un usuario en el sistema con validaciones básicas.
    """
    
    def __init__(self, name: str, email: Email, password: HashedPassword, is_active: bool = True):
        super().__init__()
        
        # Validación simple
        if not name or len(name.strip()) < 2:
            raise ValueError("El nombre debe tener al menos 2 caracteres")
        
        self.name = name.strip()
        self.email = email
        self.password = password
        self.is_active = is_active
    
    @classmethod
    def create(cls, name: str, email_value: str, hashed_password: str) -> 'User':
        """
        Método factory para crear un usuario.
        Crea el usuario y genera un evento automáticamente.
        """
        email = Email(email_value)
        password = HashedPassword(hashed_password)
        
        user = cls(name, email, password)
        
        # Añadir evento simple
        user.add_event(EventTypes.USER_CREATED, {
            "user_id": str(user.id),
            "name": user.name,
            "email": user.email.value
        })
        
        return user
    
    def update_name(self, new_name: str) -> None:
        """Actualiza el nombre del usuario"""
        if not new_name or len(new_name.strip()) < 2:
            raise ValueError("El nombre debe tener al menos 2 caracteres")
        
        old_name = self.name
        self.name = new_name.strip()
        self.update_timestamp()
        
        # Añadir evento de actualización
        self.add_event(EventTypes.USER_UPDATED, {
            "user_id": str(self.id),
            "field": "name",
            "old_value": old_name,
            "new_value": self.name
        })
    
    def deactivate(self) -> None:
        """Desactiva el usuario"""
        if not self.is_active:
            return  # Ya está desactivado
        
        self.is_active = False
        self.update_timestamp()
        
        self.add_event(EventTypes.USER_UPDATED, {
            "user_id": str(self.id),
            "field": "is_active",
            "old_value": True,
            "new_value": False
        })
    
    def activate(self) -> None:
        """Activa el usuario"""
        if self.is_active:
            return  # Ya está activado
        
        self.is_active = True
        self.update_timestamp()
        
        self.add_event(EventTypes.USER_UPDATED, {
            "user_id": str(self.id),
            "field": "is_active",
            "old_value": False,
            "new_value": True
        })
    
    def to_dict(self) -> dict:
        """Convierte el usuario a diccionario para APIs"""
        return {
            "id": str(self.id),
            "name": self.name,
            "email": self.email.value,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }
