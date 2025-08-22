"""
CQRS Simplificado - Para Junior Developers
Command Query Responsibility Segregation de forma fácil de entender
"""
from typing import Any, Dict


class SimpleCommand:
    """
    Comando base simple.
    Los comandos representan acciones que cambian el estado del sistema.
    """
    
    def __init__(self, command_type: str, data: Dict[str, Any]):
        self.type = command_type
        self.data = data
    
    def __str__(self) -> str:
        return f"Command({self.type})"


class SimpleQuery:
    """
    Query base simple.
    Las queries obtienen información sin cambiar el estado.
    """
    
    def __init__(self, query_type: str, params: Dict[str, Any]):
        self.type = query_type
        self.params = params
    
    def __str__(self) -> str:
        return f"Query({self.type})"


class SimpleCommandBus:
    """
    Bus de comandos simplificado.
    Enruta comandos a sus handlers correspondientes.
    """
    
    def __init__(self):
        self.handlers = {}
    
    def register_handler(self, command_type: str, handler):
        """Registra un handler para un tipo de comando"""
        self.handlers[command_type] = handler
    
    async def execute(self, command: SimpleCommand) -> Any:
        """Ejecuta un comando usando su handler"""
        handler = self.handlers.get(command.type)
        if not handler:
            raise ValueError(f"No handler found for command: {command.type}")
        
        return await handler(command.data)


class SimpleQueryBus:
    """
    Bus de queries simplificado.
    Enruta queries a sus handlers correspondientes.
    """
    
    def __init__(self):
        self.handlers = {}
    
    def register_handler(self, query_type: str, handler):
        """Registra un handler para un tipo de query"""
        self.handlers[query_type] = handler
    
    async def execute(self, query: SimpleQuery) -> Any:
        """Ejecuta una query usando su handler"""
        handler = self.handlers.get(query.type)
        if not handler:
            raise ValueError(f"No handler found for query: {query.type}")
        
        return await handler(query.params)
