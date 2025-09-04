"""
Core module - Componentes fundamentais do sistema
Implementa padrões de design e abstrações base
"""

from .exceptions import *
from .interfaces import *
from .base import *
from .decorators import *

__all__ = [
    'ERPException',
    'ValidationError',
    'DatabaseError',
    'BusinessLogicError',
    'RepositoryInterface',
    'ServiceInterface',
    'BaseRepository',
    'BaseService',
    'BaseModel',
    'validate_input',
    'log_operation',
    'retry_on_failure'
]
