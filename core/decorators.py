"""
Decoradores para funcionalidades transversais
Implementa padrões como retry, cache, validação e logging
"""

import functools
import time
import logging
from typing import Callable, Any, Optional, Dict, List
from .exceptions import ERPException, ValidationError, DatabaseError


def validate_input(**validators):
    """
    Decorador para validação de entrada de parâmetros
    
    Args:
        **validators: Dicionário com nome do parâmetro e função de validação
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Obter assinatura da função
            import inspect
            sig = inspect.signature(func)
            bound_args = sig.bind(*args, **kwargs)
            bound_args.apply_defaults()
            
            # Validar parâmetros
            for param_name, validator in validators.items():
                if param_name in bound_args.arguments:
                    value = bound_args.arguments[param_name]
                    if not validator(value):
                        raise ValidationError(f"Validação falhou para parâmetro '{param_name}'")
            
            return func(*args, **kwargs)
        return wrapper
    return decorator


def log_operation(operation_name: str = None, log_args: bool = False, log_result: bool = False):
    """
    Decorador para logging de operações
    
    Args:
        operation_name: Nome da operação para log
        log_args: Se deve logar argumentos
        log_result: Se deve logar resultado
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            logger = logging.getLogger(func.__module__)
            op_name = operation_name or func.__name__
            
            # Log início da operação
            log_data = {"operation": op_name}
            if log_args:
                log_data.update({"args": args, "kwargs": kwargs})
            
            logger.info(f"Iniciando operação: {op_name}", extra=log_data)
            
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                
                # Log sucesso
                duration = time.time() - start_time
                log_data["duration"] = duration
                if log_result:
                    log_data["result"] = result
                
                logger.info(f"Operação concluída: {op_name}", extra=log_data)
                return result
                
            except Exception as e:
                # Log erro
                duration = time.time() - start_time
                logger.error(
                    f"Erro na operação: {op_name}",
                    extra={"operation": op_name, "duration": duration, "error": str(e)},
                    exc_info=True
                )
                raise
        
        return wrapper
    return decorator


def retry_on_failure(max_attempts: int = 3, delay: float = 1.0, backoff: float = 2.0, 
                    exceptions: tuple = (Exception,)):
    """
    Decorador para retry automático em caso de falha
    
    Args:
        max_attempts: Número máximo de tentativas
        delay: Delay inicial entre tentativas
        backoff: Fator de multiplicação do delay
        exceptions: Tupla de exceções que devem ser retentadas
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            current_delay = delay
            last_exception = None
            
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt == max_attempts - 1:
                        # Última tentativa, re-raise a exceção
                        raise
                    
                    # Log tentativa
                    logger = logging.getLogger(func.__module__)
                    logger.warning(
                        f"Tentativa {attempt + 1} falhou para {func.__name__}: {str(e)}. "
                        f"Tentando novamente em {current_delay}s"
                    )
                    
                    time.sleep(current_delay)
                    current_delay *= backoff
            
            # Se chegou aqui, todas as tentativas falharam
            raise last_exception
        
        return wrapper
    return decorator


def cache_result(ttl: int = 3600, key_func: Callable = None):
    """
    Decorador para cache de resultados
    
    Args:
        ttl: Time to live em segundos
        key_func: Função para gerar chave de cache
    """
    def decorator(func: Callable) -> Callable:
        cache = {}
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Gerar chave de cache
            if key_func:
                cache_key = key_func(*args, **kwargs)
            else:
                cache_key = f"{func.__name__}:{hash(str(args) + str(kwargs))}"
            
            # Verificar cache
            if cache_key in cache:
                entry = cache[cache_key]
                if time.time() - entry['timestamp'] < ttl:
                    return entry['value']
                else:
                    # Cache expirado
                    del cache[cache_key]
            
            # Executar função e cachear resultado
            result = func(*args, **kwargs)
            cache[cache_key] = {
                'value': result,
                'timestamp': time.time()
            }
            
            return result
        
        # Adicionar método para limpar cache
        wrapper.clear_cache = lambda: cache.clear()
        wrapper.cache_info = lambda: {
            'size': len(cache),
            'keys': list(cache.keys())
        }
        
        return wrapper
    return decorator


def rate_limit(calls_per_second: float = 1.0):
    """
    Decorador para rate limiting
    
    Args:
        calls_per_second: Número máximo de chamadas por segundo
    """
    def decorator(func: Callable) -> Callable:
        last_called = [0.0]
        min_interval = 1.0 / calls_per_second
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            now = time.time()
            time_since_last = now - last_called[0]
            
            if time_since_last < min_interval:
                sleep_time = min_interval - time_since_last
                time.sleep(sleep_time)
            
            last_called[0] = time.time()
            return func(*args, **kwargs)
        
        return wrapper
    return decorator


def timeout(seconds: float):
    """
    Decorador para timeout de operações
    
    Args:
        seconds: Timeout em segundos
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            import signal
            
            def timeout_handler(signum, frame):
                raise TimeoutError(f"Operação {func.__name__} excedeu timeout de {seconds}s")
            
            # Configurar timeout
            old_handler = signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(int(seconds))
            
            try:
                result = func(*args, **kwargs)
                return result
            finally:
                # Restaurar handler original
                signal.alarm(0)
                signal.signal(signal.SIGALRM, old_handler)
        
        return wrapper
    return decorator


def audit_operation(operation_type: str, resource_type: str = None):
    """
    Decorador para auditoria de operações
    
    Args:
        operation_type: Tipo da operação (CREATE, UPDATE, DELETE, etc.)
        resource_type: Tipo do recurso afetado
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            logger = logging.getLogger("audit")
            
            # Log início da operação
            audit_data = {
                "operation_type": operation_type,
                "resource_type": resource_type or func.__name__,
                "function": func.__name__,
                "args": str(args) if args else None,
                "kwargs": str(kwargs) if kwargs else None
            }
            
            logger.info(f"Iniciando operação auditada: {operation_type}", extra=audit_data)
            
            try:
                result = func(*args, **kwargs)
                
                # Log sucesso
                audit_data["status"] = "SUCCESS"
                audit_data["result"] = str(result) if result is not None else None
                logger.info(f"Operação auditada concluída: {operation_type}", extra=audit_data)
                
                return result
                
            except Exception as e:
                # Log falha
                audit_data["status"] = "FAILURE"
                audit_data["error"] = str(e)
                logger.error(f"Operação auditada falhou: {operation_type}", extra=audit_data)
                raise
        
        return wrapper
    return decorator


def transaction_required(func: Callable) -> Callable:
    """
    Decorador para garantir que operação seja executada em transação
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        # Verificar se já está em transação
        # Implementar lógica de transação aqui
        return func(*args, **kwargs)
    
    return wrapper


def deprecated(reason: str = None, version: str = None):
    """
    Decorador para marcar funções como deprecated
    
    Args:
        reason: Razão da depreciação
        version: Versão em que foi depreciado
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            import warnings
            
            message = f"Função '{func.__name__}' está depreciada"
            if reason:
                message += f": {reason}"
            if version:
                message += f" (desde versão {version})"
            
            warnings.warn(message, DeprecationWarning, stacklevel=2)
            return func(*args, **kwargs)
        
        return wrapper
    return decorator


def singleton(cls):
    """
    Decorador para implementar padrão Singleton
    """
    instances = {}
    
    @functools.wraps(cls)
    def get_instance(*args, **kwargs):
        if cls not in instances:
            instances[cls] = cls(*args, **kwargs)
        return instances[cls]
    
    return get_instance


def memoize(func: Callable) -> Callable:
    """
    Decorador para memoização de resultados
    """
    cache = {}
    
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        key = str(args) + str(kwargs)
        if key not in cache:
            cache[key] = func(*args, **kwargs)
        return cache[key]
    
    wrapper.cache_clear = lambda: cache.clear()
    wrapper.cache_info = lambda: {"size": len(cache)}
    
    return wrapper
