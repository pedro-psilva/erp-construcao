"""
Sistema de exceções customizadas para o ERP
Implementa hierarquia de exceções específicas do domínio
"""

from typing import Optional, Dict, Any


class ERPException(Exception):
    """
    Exceção base para todo o sistema ERP
    Implementa padrão de exceções estruturadas
    """
    
    def __init__(
        self, 
        message: str, 
        error_code: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None
    ):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        self.cause = cause
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte exceção para dicionário para logging"""
        return {
            "type": self.__class__.__name__,
            "message": self.message,
            "error_code": self.error_code,
            "details": self.details,
            "cause": str(self.cause) if self.cause else None
        }


class ValidationError(ERPException):
    """Exceção para erros de validação de dados"""
    
    def __init__(self, message: str, field: Optional[str] = None, **kwargs):
        super().__init__(message, error_code="VALIDATION_ERROR", **kwargs)
        self.field = field


class DatabaseError(ERPException):
    """Exceção para erros de banco de dados"""
    
    def __init__(self, message: str, operation: Optional[str] = None, **kwargs):
        super().__init__(message, error_code="DATABASE_ERROR", **kwargs)
        self.operation = operation


class BusinessLogicError(ERPException):
    """Exceção para erros de lógica de negócio"""
    
    def __init__(self, message: str, business_rule: Optional[str] = None, **kwargs):
        super().__init__(message, error_code="BUSINESS_LOGIC_ERROR", **kwargs)
        self.business_rule = business_rule


class AuthenticationError(ERPException):
    """Exceção para erros de autenticação"""
    
    def __init__(self, message: str = "Falha na autenticação", **kwargs):
        super().__init__(message, error_code="AUTHENTICATION_ERROR", **kwargs)


class AuthorizationError(ERPException):
    """Exceção para erros de autorização"""
    
    def __init__(self, message: str = "Acesso negado", **kwargs):
        super().__init__(message, error_code="AUTHORIZATION_ERROR", **kwargs)


class ConfigurationError(ERPException):
    """Exceção para erros de configuração"""
    
    def __init__(self, message: str, config_key: Optional[str] = None, **kwargs):
        super().__init__(message, error_code="CONFIGURATION_ERROR", **kwargs)
        self.config_key = config_key


class ExternalServiceError(ERPException):
    """Exceção para erros de serviços externos"""
    
    def __init__(self, message: str, service_name: Optional[str] = None, **kwargs):
        super().__init__(message, error_code="EXTERNAL_SERVICE_ERROR", **kwargs)
        self.service_name = service_name


class ConcurrencyError(ERPException):
    """Exceção para erros de concorrência"""
    
    def __init__(self, message: str = "Conflito de concorrência detectado", **kwargs):
        super().__init__(message, error_code="CONCURRENCY_ERROR", **kwargs)


class ResourceNotFoundError(ERPException):
    """Exceção para recursos não encontrados"""
    
    def __init__(self, message: str, resource_type: Optional[str] = None, **kwargs):
        super().__init__(message, error_code="RESOURCE_NOT_FOUND", **kwargs)
        self.resource_type = resource_type


class DuplicateResourceError(ERPException):
    """Exceção para recursos duplicados"""
    
    def __init__(self, message: str, resource_type: Optional[str] = None, **kwargs):
        super().__init__(message, error_code="DUPLICATE_RESOURCE", **kwargs)
        self.resource_type = resource_type


class InsufficientStockError(BusinessLogicError):
    """Exceção específica para estoque insuficiente"""
    
    def __init__(self, product_name: str, requested: int, available: int, **kwargs):
        message = f"Estoque insuficiente para '{product_name}'. Solicitado: {requested}, Disponível: {available}"
        super().__init__(message, business_rule="INSUFFICIENT_STOCK", **kwargs)
        self.product_name = product_name
        self.requested = requested
        self.available = available


class InvalidTransactionError(BusinessLogicError):
    """Exceção para transações inválidas"""
    
    def __init__(self, message: str, transaction_id: Optional[str] = None, **kwargs):
        super().__init__(message, business_rule="INVALID_TRANSACTION", **kwargs)
        self.transaction_id = transaction_id
