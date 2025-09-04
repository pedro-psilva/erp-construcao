"""
Classes base e implementações fundamentais
Implementa padrões de design e funcionalidades comuns
"""

import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any, TypeVar, Generic
from dataclasses import dataclass, field
from abc import ABC, abstractmethod

from .interfaces import RepositoryInterface, ServiceInterface, PaginationParams, PaginatedResult
from .exceptions import ERPException, ValidationError, ResourceNotFoundError

T = TypeVar('T')
ID = TypeVar('ID')


@dataclass
class BaseModel:
    """
    Modelo base para todas as entidades
    Implementa funcionalidades comuns como ID, timestamps e validação
    """
    
    id: Optional[str] = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None
    version: int = field(default=1)
    
    def __post_init__(self):
        """Inicialização pós-criação"""
        if self.updated_at is None:
            self.updated_at = self.created_at
    
    def touch(self):
        """Atualiza timestamp de modificação"""
        self.updated_at = datetime.now()
        self.version += 1
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte modelo para dicionário"""
        result = {}
        for key, value in self.__dict__.items():
            if isinstance(value, datetime):
                result[key] = value.isoformat()
            else:
                result[key] = value
        return result
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'BaseModel':
        """Cria modelo a partir de dicionário"""
        # Converter strings de data para datetime
        for key in ['created_at', 'updated_at']:
            if key in data and isinstance(data[key], str):
                data[key] = datetime.fromisoformat(data[key])
        
        return cls(**data)


class BaseRepository(RepositoryInterface[T, ID], ABC):
    """
    Implementação base para repositórios
    Fornece funcionalidades comuns e validações
    """
    
    def __init__(self, entity_class: type):
        self.entity_class = entity_class
        self._cache: Dict[ID, T] = {}
    
    def _validate_entity(self, entity: T) -> None:
        """Valida entidade antes de operações"""
        if not isinstance(entity, self.entity_class):
            raise ValidationError(f"Entidade deve ser do tipo {self.entity_class.__name__}")
    
    def _validate_id(self, entity_id: ID) -> None:
        """Valida ID da entidade"""
        if entity_id is None:
            raise ValidationError("ID da entidade não pode ser nulo")
    
    def _handle_database_error(self, operation: str, error: Exception) -> None:
        """Trata erros de banco de dados"""
        from .exceptions import DatabaseError
        raise DatabaseError(
            f"Erro na operação '{operation}': {str(error)}",
            operation=operation,
            cause=error
        )
    
    def _get_from_cache(self, entity_id: ID) -> Optional[T]:
        """Recupera entidade do cache"""
        return self._cache.get(entity_id)
    
    def _set_cache(self, entity_id: ID, entity: T) -> None:
        """Armazena entidade no cache"""
        self._cache[entity_id] = entity
    
    def _clear_cache(self, entity_id: Optional[ID] = None) -> None:
        """Limpa cache"""
        if entity_id:
            self._cache.pop(entity_id, None)
        else:
            self._cache.clear()


class BaseService(ServiceInterface[T, ID], ABC):
    """
    Implementação base para serviços de negócio
    Fornece validações, auditoria e orquestração
    """
    
    def __init__(self, repository: RepositoryInterface[T, ID]):
        self.repository = repository
        self._audit_enabled = True
    
    def _validate_business_rules(self, data: Dict[str, Any], operation: str) -> None:
        """Valida regras de negócio"""
        # Implementar validações específicas nas subclasses
        pass
    
    def _audit_operation(self, operation: str, entity_id: ID, details: Dict[str, Any]) -> None:
        """Registra operação para auditoria"""
        if self._audit_enabled:
            # Implementar sistema de auditoria
            pass
    
    def _handle_validation_error(self, error: ValidationError) -> None:
        """Trata erros de validação"""
        raise error
    
    def _handle_not_found(self, entity_id: ID) -> None:
        """Trata entidade não encontrada"""
        raise ResourceNotFoundError(
            f"Entidade com ID '{entity_id}' não encontrada",
            resource_type=self.repository.entity_class.__name__
        )


class BaseValidator:
    """
    Validador base com funcionalidades comuns
    """
    
    def __init__(self):
        self._errors: List[str] = []
    
    def add_error(self, message: str) -> None:
        """Adiciona erro de validação"""
        self._errors.append(message)
    
    def has_errors(self) -> bool:
        """Verifica se há erros"""
        return len(self._errors) > 0
    
    def get_errors(self) -> List[str]:
        """Retorna lista de erros"""
        return self._errors.copy()
    
    def clear_errors(self) -> None:
        """Limpa erros"""
        self._errors.clear()
    
    def validate_required(self, value: Any, field_name: str) -> bool:
        """Valida campo obrigatório"""
        if value is None or (isinstance(value, str) and not value.strip()):
            self.add_error(f"Campo '{field_name}' é obrigatório")
            return False
        return True
    
    def validate_length(self, value: str, field_name: str, min_length: int = 0, max_length: int = None) -> bool:
        """Valida comprimento de string"""
        if not isinstance(value, str):
            return True
        
        if len(value) < min_length:
            self.add_error(f"Campo '{field_name}' deve ter pelo menos {min_length} caracteres")
            return False
        
        if max_length and len(value) > max_length:
            self.add_error(f"Campo '{field_name}' deve ter no máximo {max_length} caracteres")
            return False
        
        return True
    
    def validate_range(self, value: float, field_name: str, min_value: float = None, max_value: float = None) -> bool:
        """Valida faixa de valores numéricos"""
        if value is None:
            return True
        
        if min_value is not None and value < min_value:
            self.add_error(f"Campo '{field_name}' deve ser maior ou igual a {min_value}")
            return False
        
        if max_value is not None and value > max_value:
            self.add_error(f"Campo '{field_name}' deve ser menor ou igual a {max_value}")
            return False
        
        return True
    
    def validate_pattern(self, value: str, field_name: str, pattern: str, message: str = None) -> bool:
        """Valida padrão regex"""
        import re
        
        if not isinstance(value, str):
            return True
        
        if not re.match(pattern, value):
            error_msg = message or f"Campo '{field_name}' não atende ao padrão esperado"
            self.add_error(error_msg)
            return False
        
        return True


class BaseCache:
    """
    Implementação base de cache em memória
    """
    
    def __init__(self, default_ttl: int = 3600):
        self._cache: Dict[str, Dict[str, Any]] = {}
        self.default_ttl = default_ttl
    
    def get(self, key: str) -> Optional[Any]:
        """Recupera valor do cache"""
        if key not in self._cache:
            return None
        
        entry = self._cache[key]
        if self._is_expired(entry):
            del self._cache[key]
            return None
        
        return entry['value']
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Armazena valor no cache"""
        import time
        
        ttl = ttl or self.default_ttl
        self._cache[key] = {
            'value': value,
            'expires_at': time.time() + ttl
        }
        return True
    
    def delete(self, key: str) -> bool:
        """Remove valor do cache"""
        if key in self._cache:
            del self._cache[key]
            return True
        return False
    
    def clear(self) -> bool:
        """Limpa todo o cache"""
        self._cache.clear()
        return True
    
    def exists(self, key: str) -> bool:
        """Verifica se chave existe no cache"""
        if key not in self._cache:
            return False
        
        if self._is_expired(self._cache[key]):
            del self._cache[key]
            return False
        
        return True
    
    def _is_expired(self, entry: Dict[str, Any]) -> bool:
        """Verifica se entrada do cache expirou"""
        import time
        return time.time() > entry['expires_at']


class BaseLogger:
    """
    Implementação base de logger
    """
    
    def __init__(self, name: str, level: str = "INFO"):
        self.name = name
        self.level = level
        self._setup_logger()
    
    def _setup_logger(self):
        """Configura logger"""
        import logging
        
        self.logger = logging.getLogger(self.name)
        self.logger.setLevel(getattr(logging, self.level.upper()))
        
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    def debug(self, message: str, **kwargs):
        """Log de debug"""
        self.logger.debug(message, extra=kwargs)
    
    def info(self, message: str, **kwargs):
        """Log de informação"""
        self.logger.info(message, extra=kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log de aviso"""
        self.logger.warning(message, extra=kwargs)
    
    def error(self, message: str, exception: Optional[Exception] = None, **kwargs):
        """Log de erro"""
        if exception:
            kwargs['exception'] = str(exception)
        self.logger.error(message, extra=kwargs)
    
    def critical(self, message: str, exception: Optional[Exception] = None, **kwargs):
        """Log crítico"""
        if exception:
            kwargs['exception'] = str(exception)
        self.logger.critical(message, extra=kwargs)
