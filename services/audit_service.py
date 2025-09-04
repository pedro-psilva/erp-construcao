"""
Serviço de auditoria para o ERP
Implementa rastreamento completo de ações e mudanças
"""

from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum

from core.interfaces import AuditInterface, PaginationParams, PaginatedResult
from core.exceptions import ERPException
from infrastructure.database import database_manager
from infrastructure.logging import logger, audit_logger
from config import config


class AuditAction(Enum):
    """Tipos de ações auditadas"""
    # Autenticação
    LOGIN = "LOGIN"
    LOGOUT = "LOGOUT"
    LOGIN_FAILED = "LOGIN_FAILED"
    PASSWORD_CHANGE = "PASSWORD_CHANGE"
    
    # Produtos
    PRODUCT_CREATE = "PRODUCT_CREATE"
    PRODUCT_UPDATE = "PRODUCT_UPDATE"
    PRODUCT_DELETE = "PRODUCT_DELETE"
    PRODUCT_VIEW = "PRODUCT_VIEW"
    
    # Vendas
    SALE_CREATE = "SALE_CREATE"
    SALE_UPDATE = "SALE_UPDATE"
    SALE_DELETE = "SALE_DELETE"
    SALE_FINALIZE = "SALE_FINALIZE"
    SALE_CANCEL = "SALE_CANCEL"
    SALE_VIEW = "SALE_VIEW"
    
    # Relatórios
    REPORT_GENERATE = "REPORT_GENERATE"
    REPORT_EXPORT = "REPORT_EXPORT"
    REPORT_VIEW = "REPORT_VIEW"
    
    # Sistema
    SYSTEM_CONFIG_CHANGE = "SYSTEM_CONFIG_CHANGE"
    SYSTEM_BACKUP = "SYSTEM_BACKUP"
    SYSTEM_RESTORE = "SYSTEM_RESTORE"
    SYSTEM_SHUTDOWN = "SYSTEM_SHUTDOWN"
    
    # Segurança
    SECURITY_VIOLATION = "SECURITY_VIOLATION"
    PERMISSION_DENIED = "PERMISSION_DENIED"
    SUSPICIOUS_ACTIVITY = "SUSPICIOUS_ACTIVITY"


class AuditSeverity(Enum):
    """Níveis de severidade"""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


@dataclass
class AuditEntry:
    """Entrada de auditoria"""
    id: int
    user_id: str
    action: AuditAction
    resource: str
    resource_id: Optional[str]
    old_values: Optional[Dict[str, Any]]
    new_values: Optional[Dict[str, Any]]
    ip_address: Optional[str]
    user_agent: Optional[str]
    timestamp: datetime
    status: str
    severity: AuditSeverity
    details: Dict[str, Any]


class AuditService(AuditInterface):
    """
    Serviço de auditoria completo
    """
    
    def __init__(self):
        self.audit_enabled = config.get_security_config().enable_audit_log
        self.retention_days = 365  # Manter logs por 1 ano
    
    def log_action(self, user_id: str, action: str, resource: str, 
                   details: Optional[Dict[str, Any]] = None):
        """Registra ação para auditoria"""
        if not self.audit_enabled:
            return
        
        try:
            # Determinar severidade baseada na ação
            severity = self._determine_severity(action)
            
            # Inserir no banco de dados
            with database_manager.transaction() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO audit_log (
                        usuario_id, acao, recurso, recurso_id,
                        dados_anteriores, dados_novos, ip_address,
                        user_agent, timestamp, status, severity
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    user_id,
                    action,
                    resource,
                    details.get('resource_id') if details else None,
                    json.dumps(details.get('old_values')) if details and details.get('old_values') else None,
                    json.dumps(details.get('new_values')) if details and details.get('new_values') else None,
                    details.get('ip_address') if details else None,
                    details.get('user_agent') if details else None,
                    datetime.now(),
                    details.get('status', 'SUCCESS') if details else 'SUCCESS',
                    severity.value
                ))
            
            # Log também no sistema de logging
            audit_logger.log_user_action(
                user_id=user_id,
                action=action,
                resource=resource,
                resource_id=details.get('resource_id') if details else None,
                details=details
            )
            
        except Exception as e:
            logger.error(f"Erro ao registrar auditoria: {e}")
    
    def _determine_severity(self, action: str) -> AuditSeverity:
        """Determina severidade da ação"""
        high_severity_actions = [
            AuditAction.LOGIN_FAILED.value,
            AuditAction.PASSWORD_CHANGE.value,
            AuditAction.SYSTEM_CONFIG_CHANGE.value,
            AuditAction.SYSTEM_BACKUP.value,
            AuditAction.SYSTEM_RESTORE.value,
            AuditAction.SECURITY_VIOLATION.value,
            AuditAction.SUSPICIOUS_ACTIVITY.value
        ]
        
        medium_severity_actions = [
            AuditAction.PRODUCT_DELETE.value,
            AuditAction.SALE_DELETE.value,
            AuditAction.SALE_CANCEL.value,
            AuditAction.PERMISSION_DENIED.value
        ]
        
        if action in high_severity_actions:
            return AuditSeverity.HIGH
        elif action in medium_severity_actions:
            return AuditSeverity.MEDIUM
        else:
            return AuditSeverity.LOW
    
    def log_data_change(self, user_id: str, action: str, resource: str,
                       resource_id: str, old_values: Dict[str, Any],
                       new_values: Dict[str, Any], **kwargs):
        """Registra mudança de dados"""
        details = {
            'resource_id': resource_id,
            'old_values': old_values,
            'new_values': new_values,
            'change_summary': self._generate_change_summary(old_values, new_values),
            **kwargs
        }
        
        self.log_action(user_id, action, resource, details)
    
    def _generate_change_summary(self, old_values: Dict[str, Any], 
                                new_values: Dict[str, Any]) -> Dict[str, Any]:
        """Gera resumo das mudanças"""
        changes = {}
        
        # Campos alterados
        all_keys = set(old_values.keys()) | set(new_values.keys())
        
        for key in all_keys:
            old_val = old_values.get(key)
            new_val = new_values.get(key)
            
            if old_val != new_val:
                changes[key] = {
                    'old': old_val,
                    'new': new_val
                }
        
        return {
            'fields_changed': list(changes.keys()),
            'change_count': len(changes),
            'changes': changes
        }
    
    def log_security_event(self, user_id: str, event_type: str, 
                          severity: AuditSeverity, details: Dict[str, Any]):
        """Registra evento de segurança"""
        self.log_action(
            user_id=user_id,
            action=event_type,
            resource="SECURITY",
            details={
                'severity': severity.value,
                'event_type': event_type,
                **details
            }
        )
    
    def log_system_event(self, event_type: str, details: Dict[str, Any]):
        """Registra evento do sistema"""
        self.log_action(
            user_id="system",
            action=event_type,
            resource="SYSTEM",
            details=details
        )
    
    def get_audit_log(self, filters: Optional[Dict[str, Any]] = None,
                      pagination: Optional[PaginationParams] = None) -> PaginatedResult[Dict[str, Any]]:
        """Recupera log de auditoria"""
        try:
            # Construir query base
            query = "SELECT * FROM audit_log WHERE 1=1"
            params = []
            
            # Aplicar filtros
            if filters:
                if 'user_id' in filters:
                    query += " AND usuario_id = ?"
                    params.append(filters['user_id'])
                
                if 'action' in filters:
                    query += " AND acao = ?"
                    params.append(filters['action'])
                
                if 'resource' in filters:
                    query += " AND recurso = ?"
                    params.append(filters['resource'])
                
                if 'severity' in filters:
                    query += " AND severity = ?"
                    params.append(filters['severity'])
                
                if 'date_from' in filters:
                    query += " AND timestamp >= ?"
                    params.append(filters['date_from'])
                
                if 'date_to' in filters:
                    query += " AND timestamp <= ?"
                    params.append(filters['date_to'])
                
                if 'status' in filters:
                    query += " AND status = ?"
                    params.append(filters['status'])
            
            # Contar total
            count_query = f"SELECT COUNT(*) FROM ({query})"
            total = database_manager.execute_query(count_query, params)[0][0]
            
            # Aplicar paginação
            if pagination:
                offset = (pagination.page - 1) * pagination.page_size
                query += f" ORDER BY timestamp DESC LIMIT {pagination.page_size} OFFSET {offset}"
            else:
                query += " ORDER BY timestamp DESC LIMIT 1000"
            
            # Executar query
            results = database_manager.execute_query(query, params)
            
            # Converter para dicionários
            audit_entries = []
            for row in results:
                entry = {
                    'id': row[0],
                    'user_id': row[1],
                    'action': row[2],
                    'resource': row[3],
                    'resource_id': row[4],
                    'old_values': json.loads(row[5]) if row[5] else None,
                    'new_values': json.loads(row[6]) if row[6] else None,
                    'ip_address': row[7],
                    'user_agent': row[8],
                    'timestamp': row[9],
                    'status': row[10],
                    'severity': row[11]
                }
                audit_entries.append(entry)
            
            # Calcular paginação
            if pagination:
                total_pages = (total + pagination.page_size - 1) // pagination.page_size
                has_next = pagination.page < total_pages
                has_previous = pagination.page > 1
            else:
                total_pages = 1
                has_next = False
                has_previous = False
            
            return PaginatedResult(
                items=audit_entries,
                total=total,
                page=pagination.page if pagination else 1,
                page_size=pagination.page_size if pagination else len(audit_entries),
                total_pages=total_pages,
                has_next=has_next,
                has_previous=has_previous
            )
            
        except Exception as e:
            logger.error(f"Erro ao recuperar log de auditoria: {e}")
            raise ERPException(f"Falha ao recuperar auditoria: {e}")
    
    def get_user_activity(self, user_id: str, days: int = 30) -> List[Dict[str, Any]]:
        """Retorna atividade de um usuário"""
        date_from = datetime.now() - timedelta(days=days)
        
        filters = {
            'user_id': user_id,
            'date_from': date_from
        }
        
        result = self.get_audit_log(filters)
        return result.items
    
    def get_security_events(self, days: int = 7) -> List[Dict[str, Any]]:
        """Retorna eventos de segurança"""
        date_from = datetime.now() - timedelta(days=days)
        
        filters = {
            'date_from': date_from,
            'severity': AuditSeverity.HIGH.value
        }
        
        result = self.get_audit_log(filters)
        return result.items
    
    def get_failed_logins(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Retorna tentativas de login falhadas"""
        date_from = datetime.now() - timedelta(hours=hours)
        
        filters = {
            'action': AuditAction.LOGIN_FAILED.value,
            'date_from': date_from
        }
        
        result = self.get_audit_log(filters)
        return result.items
    
    def get_data_changes(self, resource: str, resource_id: str) -> List[Dict[str, Any]]:
        """Retorna histórico de mudanças de um recurso"""
        filters = {
            'resource': resource,
            'resource_id': resource_id
        }
        
        result = self.get_audit_log(filters)
        return result.items
    
    def generate_audit_report(self, date_from: datetime, date_to: datetime) -> Dict[str, Any]:
        """Gera relatório de auditoria"""
        try:
            filters = {
                'date_from': date_from,
                'date_to': date_to
            }
            
            result = self.get_audit_log(filters)
            
            # Estatísticas
            stats = {
                'total_events': result.total,
                'unique_users': len(set(entry['user_id'] for entry in result.items)),
                'actions_summary': {},
                'resources_summary': {},
                'severity_summary': {},
                'status_summary': {}
            }
            
            # Contar por ação
            for entry in result.items:
                action = entry['action']
                resource = entry['resource']
                severity = entry['severity']
                status = entry['status']
                
                stats['actions_summary'][action] = stats['actions_summary'].get(action, 0) + 1
                stats['resources_summary'][resource] = stats['resources_summary'].get(resource, 0) + 1
                stats['severity_summary'][severity] = stats['severity_summary'].get(severity, 0) + 1
                stats['status_summary'][status] = stats['status_summary'].get(status, 0) + 1
            
            return {
                'period': {
                    'from': date_from.isoformat(),
                    'to': date_to.isoformat()
                },
                'statistics': stats,
                'events': result.items
            }
            
        except Exception as e:
            logger.error(f"Erro ao gerar relatório de auditoria: {e}")
            raise ERPException(f"Falha ao gerar relatório: {e}")
    
    def cleanup_old_logs(self):
        """Remove logs antigos"""
        try:
            cutoff_date = datetime.now() - timedelta(days=self.retention_days)
            
            with database_manager.transaction() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "DELETE FROM audit_log WHERE timestamp < ?",
                    (cutoff_date,)
                )
                
                deleted_count = cursor.rowcount
                logger.info(f"Removidos {deleted_count} logs de auditoria antigos")
                
        except Exception as e:
            logger.error(f"Erro ao limpar logs antigos: {e}")
    
    def export_audit_log(self, filters: Optional[Dict[str, Any]] = None,
                        format: str = "json") -> str:
        """Exporta log de auditoria"""
        try:
            result = self.get_audit_log(filters)
            
            if format == "json":
                import json
                filename = f"audit_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump({
                        'export_date': datetime.now().isoformat(),
                        'filters': filters,
                        'total_records': result.total,
                        'data': result.items
                    }, f, indent=2, ensure_ascii=False, default=str)
                
                return filename
            
            elif format == "csv":
                import csv
                filename = f"audit_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                
                if result.items:
                    with open(filename, 'w', newline='', encoding='utf-8') as f:
                        writer = csv.DictWriter(f, fieldnames=result.items[0].keys())
                        writer.writeheader()
                        writer.writerows(result.items)
                
                return filename
            
            else:
                raise ERPException(f"Formato não suportado: {format}")
                
        except Exception as e:
            logger.error(f"Erro ao exportar log de auditoria: {e}")
            raise ERPException(f"Falha na exportação: {e}")


# Instância global do serviço de auditoria
audit_service = AuditService()
