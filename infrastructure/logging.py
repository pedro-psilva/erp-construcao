"""
Sistema avançado de logging para o ERP
Implementa logging estruturado, rotação de arquivos e diferentes níveis
"""

import logging
import logging.handlers
import json
import os
from datetime import datetime
from typing import Dict, Any, Optional, List
from pathlib import Path

from core.interfaces import LoggerInterface
from core.base import BaseLogger
from config import config


class StructuredFormatter(logging.Formatter):
    """
    Formatador para logs estruturados em JSON
    """
    
    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
            "thread": record.thread,
            "process": record.process
        }
        
        # Adicionar campos extras se existirem
        if hasattr(record, 'extra_data'):
            log_entry.update(record.extra_data)
        
        # Adicionar exceção se existir
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
        
        return json.dumps(log_entry, ensure_ascii=False)


class AuditFormatter(logging.Formatter):
    """
    Formatador específico para logs de auditoria
    """
    
    def format(self, record: logging.LogRecord) -> str:
        audit_entry = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "user_id": getattr(record, 'user_id', 'system'),
            "action": getattr(record, 'action', 'unknown'),
            "resource": getattr(record, 'resource', 'unknown'),
            "resource_id": getattr(record, 'resource_id', None),
            "ip_address": getattr(record, 'ip_address', None),
            "user_agent": getattr(record, 'user_agent', None),
            "details": getattr(record, 'details', {}),
            "status": getattr(record, 'status', 'unknown')
        }
        
        return json.dumps(audit_entry, ensure_ascii=False)


class Logger(LoggerInterface):
    """
    Sistema de logging avançado para o ERP
    Implementa diferentes tipos de log e rotação automática
    """
    
    def __init__(self, name: str = "ERP", level: str = None):
        self.name = name
        self.level = level or config.get_system_config().log_level
        self.log_dir = Path("logs")
        self.log_dir.mkdir(exist_ok=True)
        
        self._setup_loggers()
    
    def _setup_loggers(self):
        """Configura diferentes tipos de loggers"""
        # Logger principal do sistema
        self.system_logger = self._create_logger(
            "system",
            self.log_dir / "system.log",
            StructuredFormatter(),
            max_bytes=config.get_system_config().max_log_size,
            backup_count=5
        )
        
        # Logger de auditoria
        self.audit_logger = self._create_logger(
            "audit",
            self.log_dir / "audit.log",
            AuditFormatter(),
            max_bytes=config.get_system_config().max_log_size,
            backup_count=10
        )
        
        # Logger de erros
        self.error_logger = self._create_logger(
            "error",
            self.log_dir / "error.log",
            StructuredFormatter(),
            max_bytes=config.get_system_config().max_log_size,
            backup_count=5
        )
        
        # Logger de performance
        self.performance_logger = self._create_logger(
            "performance",
            self.log_dir / "performance.log",
            StructuredFormatter(),
            max_bytes=config.get_system_config().max_log_size,
            backup_count=3
        )
    
    def _create_logger(self, name: str, log_file: Path, formatter: logging.Formatter,
                      max_bytes: int = 10 * 1024 * 1024, backup_count: int = 5) -> logging.Logger:
        """Cria logger com rotação de arquivos"""
        logger = logging.getLogger(f"{self.name}.{name}")
        logger.setLevel(getattr(logging, self.level.upper()))
        
        # Evitar duplicação de handlers
        if logger.handlers:
            return logger
        
        # Handler para arquivo com rotação
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        
        # Handler para console (apenas em debug)
        if config.get_system_config().debug_mode:
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)
        
        return logger
    
    def debug(self, message: str, **kwargs):
        """Log de debug"""
        self._log(self.system_logger, logging.DEBUG, message, **kwargs)
    
    def info(self, message: str, **kwargs):
        """Log de informação"""
        self._log(self.system_logger, logging.INFO, message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log de aviso"""
        self._log(self.system_logger, logging.WARNING, message, **kwargs)
    
    def error(self, message: str, exception: Optional[Exception] = None, **kwargs):
        """Log de erro"""
        if exception:
            kwargs['exception'] = str(exception)
            kwargs['exception_type'] = type(exception).__name__
        
        self._log(self.system_logger, logging.ERROR, message, **kwargs)
        self._log(self.error_logger, logging.ERROR, message, **kwargs)
    
    def critical(self, message: str, exception: Optional[Exception] = None, **kwargs):
        """Log crítico"""
        if exception:
            kwargs['exception'] = str(exception)
            kwargs['exception_type'] = type(exception).__name__
        
        self._log(self.system_logger, logging.CRITICAL, message, **kwargs)
        self._log(self.error_logger, logging.CRITICAL, message, **kwargs)
    
    def _log(self, logger: logging.Logger, level: int, message: str, **kwargs):
        """Método interno para logging"""
        extra_data = {k: v for k, v in kwargs.items() if k not in ['exc_info']}
        
        logger.log(level, message, extra={'extra_data': extra_data})
    
    def audit(self, user_id: str, action: str, resource: str, 
              resource_id: str = None, status: str = "SUCCESS", 
              details: Dict[str, Any] = None, **kwargs):
        """Log de auditoria"""
        audit_data = {
            'user_id': user_id,
            'action': action,
            'resource': resource,
            'resource_id': resource_id,
            'status': status,
            'details': details or {},
            **kwargs
        }
        
        self.audit_logger.info(f"Audit: {action} on {resource}", extra=audit_data)
    
    def performance(self, operation: str, duration: float, **kwargs):
        """Log de performance"""
        perf_data = {
            'operation': operation,
            'duration': duration,
            'duration_ms': duration * 1000,
            **kwargs
        }
        
        self.performance_logger.info(f"Performance: {operation}", extra=perf_data)
    
    def business_event(self, event_type: str, entity_type: str, entity_id: str, **kwargs):
        """Log de eventos de negócio"""
        event_data = {
            'event_type': event_type,
            'entity_type': entity_type,
            'entity_id': entity_id,
            **kwargs
        }
        
        self.system_logger.info(f"Business Event: {event_type}", extra=event_data)
    
    def security_event(self, event_type: str, severity: str = "MEDIUM", **kwargs):
        """Log de eventos de segurança"""
        security_data = {
            'event_type': event_type,
            'severity': severity,
            **kwargs
        }
        
        if severity in ["HIGH", "CRITICAL"]:
            self.error_logger.warning(f"Security Event: {event_type}", extra=security_data)
        else:
            self.system_logger.info(f"Security Event: {event_type}", extra=security_data)
    
    def get_log_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas dos logs"""
        stats = {}
        
        for log_file in self.log_dir.glob("*.log*"):
            file_size = log_file.stat().st_size
            stats[log_file.name] = {
                'size_bytes': file_size,
                'size_mb': round(file_size / (1024 * 1024), 2),
                'modified': datetime.fromtimestamp(log_file.stat().st_mtime).isoformat()
            }
        
        return stats
    
    def cleanup_old_logs(self, days: int = 30):
        """Remove logs antigos"""
        cutoff_time = datetime.now().timestamp() - (days * 24 * 60 * 60)
        
        for log_file in self.log_dir.glob("*.log*"):
            if log_file.stat().st_mtime < cutoff_time:
                log_file.unlink()
                self.info(f"Removido log antigo: {log_file.name}")


class AuditLogger:
    """
    Logger especializado para auditoria
    """
    
    def __init__(self, logger: Logger):
        self.logger = logger
    
    def log_user_action(self, user_id: str, action: str, resource: str, 
                       resource_id: str = None, details: Dict[str, Any] = None):
        """Registra ação do usuário"""
        self.logger.audit(
            user_id=user_id,
            action=action,
            resource=resource,
            resource_id=resource_id,
            details=details
        )
    
    def log_data_access(self, user_id: str, resource: str, resource_id: str, 
                       operation: str = "READ"):
        """Registra acesso a dados"""
        self.logger.audit(
            user_id=user_id,
            action=f"DATA_{operation}",
            resource=resource,
            resource_id=resource_id,
            details={"operation": operation}
        )
    
    def log_data_modification(self, user_id: str, resource: str, resource_id: str,
                             operation: str, old_values: Dict[str, Any] = None,
                             new_values: Dict[str, Any] = None):
        """Registra modificação de dados"""
        details = {
            "operation": operation,
            "old_values": old_values,
            "new_values": new_values
        }
        
        self.logger.audit(
            user_id=user_id,
            action=f"DATA_{operation}",
            resource=resource,
            resource_id=resource_id,
            details=details
        )
    
    def log_security_event(self, user_id: str, event_type: str, 
                          severity: str = "MEDIUM", details: Dict[str, Any] = None):
        """Registra evento de segurança"""
        self.logger.security_event(
            event_type=event_type,
            severity=severity,
            user_id=user_id,
            details=details
        )
    
    def log_system_event(self, event_type: str, details: Dict[str, Any] = None):
        """Registra evento do sistema"""
        self.logger.business_event(
            event_type=event_type,
            entity_type="SYSTEM",
            entity_id="system",
            details=details
        )


# Instância global do logger
logger = Logger()
audit_logger = AuditLogger(logger)
