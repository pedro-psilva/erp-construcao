"""
Interfaces e contratos do sistema ERP
Implementa padrão Repository e Service para separação de responsabilidades
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any, TypeVar, Generic
from dataclasses import dataclass

T = TypeVar('T')
ID = TypeVar('ID')


@dataclass
class PaginationParams:
    """Parâmetros de paginação"""
    page: int = 1
    page_size: int = 20
    sort_by: Optional[str] = None
    sort_order: str = "asc"


@dataclass
class PaginatedResult(Generic[T]):
    """Resultado paginado"""
    items: List[T]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_previous: bool


class RepositoryInterface(ABC, Generic[T, ID]):
    """
    Interface base para repositórios
    Implementa padrão Repository para acesso a dados
    """
    
    @abstractmethod
    def create(self, entity: T) -> T:
        """Cria uma nova entidade"""
        pass
    
    @abstractmethod
    def get_by_id(self, entity_id: ID) -> Optional[T]:
        """Busca entidade por ID"""
        pass
    
    @abstractmethod
    def get_all(self, pagination: Optional[PaginationParams] = None) -> PaginatedResult[T]:
        """Lista todas as entidades com paginação"""
        pass
    
    @abstractmethod
    def update(self, entity: T) -> T:
        """Atualiza uma entidade existente"""
        pass
    
    @abstractmethod
    def delete(self, entity_id: ID) -> bool:
        """Remove uma entidade"""
        pass
    
    @abstractmethod
    def exists(self, entity_id: ID) -> bool:
        """Verifica se entidade existe"""
        pass
    
    @abstractmethod
    def count(self) -> int:
        """Conta total de entidades"""
        pass


class ServiceInterface(ABC, Generic[T, ID]):
    """
    Interface base para serviços de negócio
    Implementa lógica de negócio e orquestração
    """
    
    @abstractmethod
    def create(self, data: Dict[str, Any]) -> T:
        """Cria nova entidade com validações de negócio"""
        pass
    
    @abstractmethod
    def get_by_id(self, entity_id: ID) -> Optional[T]:
        """Busca entidade por ID"""
        pass
    
    @abstractmethod
    def get_all(self, filters: Optional[Dict[str, Any]] = None, 
                pagination: Optional[PaginationParams] = None) -> PaginatedResult[T]:
        """Lista entidades com filtros e paginação"""
        pass
    
    @abstractmethod
    def update(self, entity_id: ID, data: Dict[str, Any]) -> T:
        """Atualiza entidade com validações"""
        pass
    
    @abstractmethod
    def delete(self, entity_id: ID) -> bool:
        """Remove entidade com validações de negócio"""
        pass


class CacheInterface(ABC):
    """Interface para sistema de cache"""
    
    @abstractmethod
    def get(self, key: str) -> Optional[Any]:
        """Recupera valor do cache"""
        pass
    
    @abstractmethod
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Armazena valor no cache"""
        pass
    
    @abstractmethod
    def delete(self, key: str) -> bool:
        """Remove valor do cache"""
        pass
    
    @abstractmethod
    def clear(self) -> bool:
        """Limpa todo o cache"""
        pass
    
    @abstractmethod
    def exists(self, key: str) -> bool:
        """Verifica se chave existe no cache"""
        pass


class LoggerInterface(ABC):
    """Interface para sistema de logging"""
    
    @abstractmethod
    def debug(self, message: str, **kwargs):
        """Log de debug"""
        pass
    
    @abstractmethod
    def info(self, message: str, **kwargs):
        """Log de informação"""
        pass
    
    @abstractmethod
    def warning(self, message: str, **kwargs):
        """Log de aviso"""
        pass
    
    @abstractmethod
    def error(self, message: str, exception: Optional[Exception] = None, **kwargs):
        """Log de erro"""
        pass
    
    @abstractmethod
    def critical(self, message: str, exception: Optional[Exception] = None, **kwargs):
        """Log crítico"""
        pass


class ValidatorInterface(ABC):
    """Interface para validadores"""
    
    @abstractmethod
    def validate(self, data: Any) -> bool:
        """Valida dados"""
        pass
    
    @abstractmethod
    def get_errors(self) -> List[str]:
        """Retorna lista de erros de validação"""
        pass


class EventInterface(ABC):
    """Interface para sistema de eventos"""
    
    @abstractmethod
    def emit(self, event_name: str, data: Dict[str, Any]):
        """Emite um evento"""
        pass
    
    @abstractmethod
    def subscribe(self, event_name: str, handler: callable):
        """Inscreve handler para evento"""
        pass
    
    @abstractmethod
    def unsubscribe(self, event_name: str, handler: callable):
        """Remove handler de evento"""
        pass


class SecurityInterface(ABC):
    """Interface para sistema de segurança"""
    
    @abstractmethod
    def authenticate(self, credentials: Dict[str, str]) -> bool:
        """Autentica usuário"""
        pass
    
    @abstractmethod
    def authorize(self, user_id: str, resource: str, action: str) -> bool:
        """Autoriza ação do usuário"""
        pass
    
    @abstractmethod
    def encrypt(self, data: str) -> str:
        """Criptografa dados"""
        pass
    
    @abstractmethod
    def decrypt(self, encrypted_data: str) -> str:
        """Descriptografa dados"""
        pass


class AuditInterface(ABC):
    """Interface para sistema de auditoria"""
    
    @abstractmethod
    def log_action(self, user_id: str, action: str, resource: str, 
                   details: Optional[Dict[str, Any]] = None):
        """Registra ação para auditoria"""
        pass
    
    @abstractmethod
    def get_audit_log(self, filters: Optional[Dict[str, Any]] = None,
                      pagination: Optional[PaginationParams] = None) -> PaginatedResult[Dict[str, Any]]:
        """Recupera log de auditoria"""
        pass
