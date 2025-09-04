# API Reference - Sistema ERP

## Visão Geral

O sistema ERP expõe uma API interna bem estruturada para comunicação entre camadas e futuras integrações externas.

## Core Interfaces

### Repository Interface

```python
class RepositoryInterface(ABC, Generic[T, ID]):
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
```

### Service Interface

```python
class ServiceInterface(ABC, Generic[T, ID]):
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
```

## Database Manager API

### Connection Management

```python
class DatabaseManager:
    @contextmanager
    def transaction(self):
        """Context manager para transações"""
        pass
    
    @contextmanager
    def read_transaction(self):
        """Context manager para transações de leitura"""
        pass
    
    def execute_query(self, query: str, params: Tuple = ()) -> List[Tuple]:
        """Executa query de seleção"""
        pass
    
    def execute_update(self, query: str, params: Tuple = ()) -> int:
        """Executa query de atualização"""
        pass
    
    def execute_insert(self, query: str, params: Tuple = ()) -> int:
        """Executa query de inserção"""
        pass
```

### Database Operations

```python
# Exemplo de uso
with database_manager.transaction() as conn:
    cursor = conn.cursor()
    cursor.execute("INSERT INTO produtos (codigo, nome, preco) VALUES (?, ?, ?)", 
                   ("123", "Produto", 10.50))
    conn.commit()
```

## Security Manager API

### Authentication

```python
class SecurityManager:
    def authenticate(self, credentials: Dict[str, str]) -> bool:
        """Autentica usuário"""
        pass
    
    def create_session(self, user_id: str, ip_address: str, user_agent: str) -> str:
        """Cria nova sessão"""
        pass
    
    def validate_session(self, token: str) -> Optional[User]:
        """Valida sessão e retorna usuário"""
        pass
```

### Authorization

```python
def authorize(self, user_id: str, resource: str, action: str) -> bool:
    """Autoriza ação do usuário"""
    pass

def has_permission(self, user_id: str, permission: Permission) -> bool:
    """Verifica se usuário tem permissão"""
    pass
```

### Password Management

```python
class PasswordManager:
    @staticmethod
    def hash_password(password: str) -> str:
        """Gera hash seguro da senha"""
        pass
    
    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        """Verifica senha contra hash"""
        pass
    
    @staticmethod
    def generate_secure_password(length: int = 12) -> str:
        """Gera senha segura"""
        pass
```

## Cache Manager API

### Basic Operations

```python
class CacheManager:
    def get(self, key: str) -> Optional[Any]:
        """Recupera valor do cache"""
        pass
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None, 
            persistent: bool = True) -> bool:
        """Armazena valor no cache"""
        pass
    
    def delete(self, key: str) -> bool:
        """Remove valor do cache"""
        pass
    
    def clear(self) -> bool:
        """Limpa todo o cache"""
        pass
```

### Advanced Operations

```python
def get_or_set(self, key: str, factory: Callable, ttl: Optional[int] = None,
               persistent: bool = True) -> Any:
    """Recupera valor ou cria usando factory"""
    pass

def invalidate_pattern(self, pattern: str):
    """Invalida chaves que correspondem ao padrão"""
    pass

def get_stats(self) -> Dict[str, Any]:
    """Retorna estatísticas do cache"""
    pass
```

## Logger API

### Basic Logging

```python
class Logger:
    def debug(self, message: str, **kwargs):
        """Log de debug"""
        pass
    
    def info(self, message: str, **kwargs):
        """Log de informação"""
        pass
    
    def warning(self, message: str, **kwargs):
        """Log de aviso"""
        pass
    
    def error(self, message: str, exception: Optional[Exception] = None, **kwargs):
        """Log de erro"""
        pass
    
    def critical(self, message: str, exception: Optional[Exception] = None, **kwargs):
        """Log crítico"""
        pass
```

### Specialized Logging

```python
def audit(self, user_id: str, action: str, resource: str, 
          resource_id: str = None, status: str = "SUCCESS", 
          details: Dict[str, Any] = None, **kwargs):
    """Log de auditoria"""
    pass

def performance(self, operation: str, duration: float, **kwargs):
    """Log de performance"""
    pass

def business_event(self, event_type: str, entity_type: str, entity_id: str, **kwargs):
    """Log de eventos de negócio"""
    pass

def security_event(self, event_type: str, severity: str = "MEDIUM", **kwargs):
    """Log de eventos de segurança"""
    pass
```

## Backup Service API

### Backup Operations

```python
class BackupService:
    def create_full_backup(self, description: str = None) -> BackupInfo:
        """Cria backup completo"""
        pass
    
    def create_incremental_backup(self, description: str = None) -> BackupInfo:
        """Cria backup incremental"""
        pass
    
    def restore_backup(self, backup_id: str) -> bool:
        """Restaura backup"""
        pass
```

### Backup Management

```python
def get_backup_list(self) -> List[BackupInfo]:
    """Retorna lista de backups"""
    pass

def delete_backup(self, backup_id: str) -> bool:
    """Remove backup"""
    pass

def cleanup_old_backups(self):
    """Remove backups antigos"""
    pass

def start_auto_backup(self):
    """Inicia backup automático"""
    pass

def stop_auto_backup(self):
    """Para backup automático"""
    pass
```

## Audit Service API

### Audit Logging

```python
class AuditService:
    def log_action(self, user_id: str, action: str, resource: str, 
                   details: Optional[Dict[str, Any]] = None):
        """Registra ação para auditoria"""
        pass
    
    def log_data_change(self, user_id: str, action: str, resource: str,
                       resource_id: str, old_values: Dict[str, Any],
                       new_values: Dict[str, Any], **kwargs):
        """Registra mudança de dados"""
        pass
    
    def log_security_event(self, user_id: str, event_type: str, 
                          severity: AuditSeverity, details: Dict[str, Any]):
        """Registra evento de segurança"""
        pass
```

### Audit Retrieval

```python
def get_audit_log(self, filters: Optional[Dict[str, Any]] = None,
                  pagination: Optional[PaginationParams] = None) -> PaginatedResult[Dict[str, Any]]:
    """Recupera log de auditoria"""
    pass

def get_user_activity(self, user_id: str, days: int = 30) -> List[Dict[str, Any]]:
    """Retorna atividade de um usuário"""
    pass

def get_security_events(self, days: int = 7) -> List[Dict[str, Any]]:
    """Retorna eventos de segurança"""
    pass

def generate_audit_report(self, date_from: datetime, date_to: datetime) -> Dict[str, Any]:
    """Gera relatório de auditoria"""
    pass
```

## Configuration API

### Config Management

```python
class ConfigManager:
    def get_database_config(self) -> DatabaseConfig:
        """Retorna configurações do banco de dados"""
        pass
    
    def get_ui_config(self) -> UIConfig:
        """Retorna configurações da interface"""
        pass
    
    def get_security_config(self) -> SecurityConfig:
        """Retorna configurações de segurança"""
        pass
    
    def get_business_config(self) -> BusinessConfig:
        """Retorna configurações de negócio"""
        pass
    
    def get_system_config(self) -> SystemConfig:
        """Retorna configurações do sistema"""
        pass
```

### Config Updates

```python
def update_config(self, section: str, **kwargs):
    """Atualiza configurações específicas"""
    pass

def save_config(self, file_path: str = "config.json"):
    """Salva configurações em arquivo JSON"""
    pass

def load_config_from_file(self, file_path: str = "config.json"):
    """Carrega configurações de arquivo JSON"""
    pass
```

## Decorators API

### Validation Decorator

```python
@validate_input(**validators)
def function_name(param1, param2):
    """Função com validação de entrada"""
    pass

# Exemplo
@validate_input(value=lambda x: x > 0, name=lambda x: len(x) > 0)
def create_product(value: float, name: str):
    pass
```

### Logging Decorator

```python
@log_operation(operation_name="CREATE_PRODUCT", log_args=True, log_result=True)
def create_product(data):
    """Função com logging automático"""
    pass
```

### Retry Decorator

```python
@retry_on_failure(max_attempts=3, delay=1.0, backoff=2.0)
def unreliable_operation():
    """Função com retry automático"""
    pass
```

### Cache Decorator

```python
@cache_result(ttl=3600, key_func=lambda x: f"product_{x}")
def get_product(product_id):
    """Função com cache de resultado"""
    pass
```

### Audit Decorator

```python
@audit_operation("CREATE", "PRODUCT")
def create_product(data):
    """Função com auditoria automática"""
    pass
```

## Error Handling

### Exception Hierarchy

```python
# Base exception
ERPException(message, error_code, details, cause)

# Specific exceptions
ValidationError(message, field)
DatabaseError(message, operation)
BusinessLogicError(message, business_rule)
AuthenticationError(message)
AuthorizationError(message)
ConfigurationError(message, config_key)
```

### Error Response Format

```python
{
    "type": "ValidationError",
    "message": "Campo obrigatório não preenchido",
    "error_code": "VALIDATION_ERROR",
    "details": {
        "field": "nome",
        "value": ""
    },
    "timestamp": "2024-01-15T10:30:00Z"
}
```

## Data Models

### Pagination

```python
@dataclass
class PaginationParams:
    page: int = 1
    page_size: int = 20
    sort_by: Optional[str] = None
    sort_order: str = "asc"

@dataclass
class PaginatedResult(Generic[T]):
    items: List[T]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_previous: bool
```

### Base Model

```python
@dataclass
class BaseModel:
    id: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]
    version: int
    
    def touch(self):
        """Atualiza timestamp de modificação"""
        pass
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte modelo para dicionário"""
        pass
```

## Usage Examples

### Creating a Product

```python
from services.product_service import ProductService
from core.exceptions import ValidationError

try:
    product_service = ProductService()
    product = product_service.create({
        "codigo": "123456789",
        "nome": "Cimento Portland",
        "preco": 25.90,
        "estoque": 100
    })
    print(f"Produto criado: {product.id}")
except ValidationError as e:
    print(f"Erro de validação: {e.message}")
```

### Caching Data

```python
from infrastructure.cache import cache_manager

# Simple cache
cache_manager.set("user_123", user_data, ttl=3600)
user = cache_manager.get("user_123")

# Cache with factory
def expensive_operation():
    return complex_calculation()

result = cache_manager.get_or_set("expensive_result", expensive_operation)
```

### Audit Logging

```python
from services.audit_service import audit_service

# Log user action
audit_service.log_action(
    user_id="user_123",
    action="PRODUCT_CREATE",
    resource="PRODUCT",
    details={"product_id": "prod_456", "name": "Cimento"}
)

# Log data change
audit_service.log_data_change(
    user_id="user_123",
    action="PRODUCT_UPDATE",
    resource="PRODUCT",
    resource_id="prod_456",
    old_values={"preco": 25.90},
    new_values={"preco": 27.50}
)
```

### Error Handling

```python
from core.exceptions import ERPException, ValidationError

try:
    # Business operation
    result = some_operation()
except ValidationError as e:
    logger.error(f"Validation failed: {e.message}", field=e.field)
    # Handle validation error
except ERPException as e:
    logger.error(f"Business error: {e.message}", error_code=e.error_code)
    # Handle business error
except Exception as e:
    logger.critical(f"Unexpected error: {e}", exception=e)
    # Handle unexpected error
```

Esta API fornece uma base sólida para desenvolvimento e integração, seguindo padrões enterprise e boas práticas de desenvolvimento.
