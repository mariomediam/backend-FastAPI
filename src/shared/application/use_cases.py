"""
Casos de uso base
"""
from abc import ABC, abstractmethod
from typing import Any, Generic, TypeVar

TRequest = TypeVar('TRequest')
TResponse = TypeVar('TResponse')


class UseCase(ABC, Generic[TRequest, TResponse]):
    """Caso de uso base"""
    
    @abstractmethod
    async def execute(self, request: TRequest) -> TResponse:
        """Ejecuta el caso de uso"""
        pass
