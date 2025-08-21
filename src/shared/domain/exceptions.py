"""
Excepciones del dominio compartidas
"""


class DomainException(Exception):
    """Excepción base del dominio"""
    pass


class ValidationException(DomainException):
    """Excepción de validación del dominio"""
    pass


class NotFoundException(DomainException):
    """Excepción cuando no se encuentra una entidad"""
    pass


class AlreadyExistsException(DomainException):
    """Excepción cuando una entidad ya existe"""
    pass


class UnauthorizedException(DomainException):
    """Excepción de autorización"""
    pass
