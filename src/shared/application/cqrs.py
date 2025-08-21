"""
Implementación de CQRS (Command Query Responsibility Segregation)
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Generic, TypeVar

# Tipos genéricos para comandos y consultas
TResult = TypeVar('TResult')


@dataclass
class Command(ABC):
    """Comando base para operaciones de escritura"""
    pass


@dataclass
class Query(ABC):
    """Query base para operaciones de lectura"""
    pass


class CommandHandler(ABC, Generic[TResult]):
    """Handler base para comandos"""
    
    @abstractmethod
    async def handle(self, command: Command) -> TResult:
        """Maneja un comando específico"""
        pass


class QueryHandler(ABC, Generic[TResult]):
    """Handler base para queries"""
    
    @abstractmethod
    async def handle(self, query: Query) -> TResult:
        """Maneja una query específica"""
        pass


class CommandBus(ABC):
    """Bus de comandos para enviar comandos a sus handlers"""
    
    @abstractmethod
    async def execute(self, command: Command) -> Any:
        """Ejecuta un comando"""
        pass


class QueryBus(ABC):
    """Bus de queries para enviar queries a sus handlers"""
    
    @abstractmethod
    async def execute(self, query: Query) -> Any:
        """Ejecuta una query"""
        pass
