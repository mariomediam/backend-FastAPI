"""
Sistema de eventos simplificado - Para Junior Developers
"""
from datetime import datetime
from typing import Dict, Any
from uuid import uuid4


def create_simple_event(event_type: str, data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Crea un evento simple con estructura estándar.
    Función helper para evitar clases complejas.
    """
    return {
        "id": str(uuid4()),
        "type": event_type,
        "data": data,
        "occurred_at": datetime.utcnow().isoformat()
    }


# Tipos de eventos predefinidos para facilitar el uso
class EventTypes:
    """Constantes para tipos de eventos del sistema"""
    USER_CREATED = "user_created"
    USER_UPDATED = "user_updated"
    USER_AUTHENTICATED = "user_authenticated"
    SESSION_CREATED = "session_created"
    SESSION_REVOKED = "session_revoked"
