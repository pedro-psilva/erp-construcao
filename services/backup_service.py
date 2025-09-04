"""
Serviço de backup automático para o ERP
Implementa backup incremental, agendamento e recuperação
"""

import shutil
import zipfile
import threading
import schedule
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

from core.base import BaseService
from core.exceptions import ERPException
from infrastructure.database import database_manager
from infrastructure.logging import logger
from config import config


@dataclass
class BackupInfo:
    """Informações do backup"""
    id: str
    timestamp: datetime
    file_path: str
    size_bytes: int
    backup_type: str  # 'full', 'incremental', 'differential'
    status: str  # 'success', 'failed', 'in_progress'
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = None


class BackupService:
    """
    Serviço de backup automático
    """
    
    def __init__(self):
        self.backup_dir = Path(config.get_database_config().backup_dir)
        self.backup_dir.mkdir(exist_ok=True)
        
        self.retention_days = config.get_system_config().backup_retention_days
        self.auto_backup_interval = config.get_system_config().auto_backup_interval
        
        self._backup_history: List[BackupInfo] = []
        self._scheduler_thread = None
        self._running = False
        
        # Carregar histórico de backups
        self._load_backup_history()
    
    def _load_backup_history(self):
        """Carrega histórico de backups"""
        history_file = self.backup_dir / "backup_history.json"
        
        if history_file.exists():
            try:
                import json
                with open(history_file, 'r') as f:
                    data = json.load(f)
                
                for item in data:
                    backup_info = BackupInfo(
                        id=item['id'],
                        timestamp=datetime.fromisoformat(item['timestamp']),
                        file_path=item['file_path'],
                        size_bytes=item['size_bytes'],
                        backup_type=item['backup_type'],
                        status=item['status'],
                        error_message=item.get('error_message'),
                        metadata=item.get('metadata', {})
                    )
                    self._backup_history.append(backup_info)
                    
            except Exception as e:
                logger.error(f"Erro ao carregar histórico de backups: {e}")
    
    def _save_backup_history(self):
        """Salva histórico de backups"""
        history_file = self.backup_dir / "backup_history.json"
        
        try:
            import json
            data = []
            
            for backup in self._backup_history:
                data.append({
                    'id': backup.id,
                    'timestamp': backup.timestamp.isoformat(),
                    'file_path': backup.file_path,
                    'size_bytes': backup.size_bytes,
                    'backup_type': backup.backup_type,
                    'status': backup.status,
                    'error_message': backup.error_message,
                    'metadata': backup.metadata or {}
                })
            
            with open(history_file, 'w') as f:
                json.dump(data, f, indent=2)
                
        except Exception as e:
            logger.error(f"Erro ao salvar histórico de backups: {e}")
    
    def create_full_backup(self, description: str = None) -> BackupInfo:
        """Cria backup completo"""
        backup_id = f"full_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        backup_path = self.backup_dir / f"{backup_id}.db"
        
        backup_info = BackupInfo(
            id=backup_id,
            timestamp=datetime.now(),
            file_path=str(backup_path),
            size_bytes=0,
            backup_type="full",
            status="in_progress",
            metadata={
                'description': description,
                'database_path': database_manager.db_path
            }
        )
        
        self._backup_history.append(backup_info)
        
        try:
            # Criar backup do banco de dados
            database_manager.backup_database(str(backup_path))
            
            # Criar backup dos arquivos de configuração
            config_backup_path = self.backup_dir / f"{backup_id}_config.zip"
            self._backup_config_files(config_backup_path)
            
            # Atualizar informações do backup
            backup_info.size_bytes = backup_path.stat().st_size
            backup_info.status = "success"
            backup_info.metadata['config_backup'] = str(config_backup_path)
            
            logger.info(f"Backup completo criado: {backup_id}")
            
        except Exception as e:
            backup_info.status = "failed"
            backup_info.error_message = str(e)
            logger.error(f"Erro ao criar backup completo: {e}")
        
        self._save_backup_history()
        return backup_info
    
    def create_incremental_backup(self, description: str = None) -> BackupInfo:
        """Cria backup incremental"""
        backup_id = f"inc_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        backup_path = self.backup_dir / f"{backup_id}.zip"
        
        backup_info = BackupInfo(
            id=backup_id,
            timestamp=datetime.now(),
            file_path=str(backup_path),
            size_bytes=0,
            backup_type="incremental",
            status="in_progress",
            metadata={
                'description': description,
                'base_backup': self._get_latest_full_backup()
            }
        )
        
        self._backup_history.append(backup_info)
        
        try:
            # Criar backup incremental
            with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                # Backup do banco de dados
                zipf.write(database_manager.db_path, "database.db")
                
                # Backup de logs recentes
                self._backup_recent_logs(zipf)
                
                # Backup de configurações
                self._backup_config_files_to_zip(zipf)
            
            backup_info.size_bytes = backup_path.stat().st_size
            backup_info.status = "success"
            
            logger.info(f"Backup incremental criado: {backup_id}")
            
        except Exception as e:
            backup_info.status = "failed"
            backup_info.error_message = str(e)
            logger.error(f"Erro ao criar backup incremental: {e}")
        
        self._save_backup_history()
        return backup_info
    
    def _backup_config_files(self, backup_path: Path):
        """Backup de arquivos de configuração"""
        with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            self._backup_config_files_to_zip(zipf)
    
    def _backup_config_files_to_zip(self, zipf: zipfile.ZipFile):
        """Adiciona arquivos de configuração ao ZIP"""
        config_files = [
            "config.json",
            "config.py"
        ]
        
        for config_file in config_files:
            if Path(config_file).exists():
                zipf.write(config_file, f"config/{config_file}")
    
    def _backup_recent_logs(self, zipf: zipfile.ZipFile):
        """Backup de logs recentes"""
        logs_dir = Path("logs")
        if logs_dir.exists():
            for log_file in logs_dir.glob("*.log"):
                # Backup apenas logs dos últimos 7 dias
                if (datetime.now() - datetime.fromtimestamp(log_file.stat().st_mtime)).days <= 7:
                    zipf.write(log_file, f"logs/{log_file.name}")
    
    def _get_latest_full_backup(self) -> Optional[str]:
        """Retorna o ID do último backup completo"""
        full_backups = [b for b in self._backup_history if b.backup_type == "full" and b.status == "success"]
        if full_backups:
            return max(full_backups, key=lambda x: x.timestamp).id
        return None
    
    def restore_backup(self, backup_id: str) -> bool:
        """Restaura backup"""
        backup_info = next((b for b in self._backup_history if b.id == backup_id), None)
        
        if not backup_info:
            raise ERPException(f"Backup {backup_id} não encontrado")
        
        if backup_info.status != "success":
            raise ERPException(f"Backup {backup_id} não está disponível para restauração")
        
        try:
            if backup_info.backup_type == "full":
                return self._restore_full_backup(backup_info)
            elif backup_info.backup_type == "incremental":
                return self._restore_incremental_backup(backup_info)
            else:
                raise ERPException(f"Tipo de backup não suportado: {backup_info.backup_type}")
                
        except Exception as e:
            logger.error(f"Erro ao restaurar backup {backup_id}: {e}")
            raise ERPException(f"Falha na restauração: {e}")
    
    def _restore_full_backup(self, backup_info: BackupInfo) -> bool:
        """Restaura backup completo"""
        backup_path = Path(backup_info.file_path)
        
        if not backup_path.exists():
            raise ERPException(f"Arquivo de backup não encontrado: {backup_path}")
        
        # Fazer backup do estado atual
        current_backup = self.create_full_backup("Backup antes da restauração")
        
        try:
            # Restaurar banco de dados
            database_manager.restore_database(str(backup_path))
            
            # Restaurar configurações se disponível
            config_backup = backup_info.metadata.get('config_backup')
            if config_backup and Path(config_backup).exists():
                self._restore_config_files(Path(config_backup))
            
            logger.info(f"Backup {backup_info.id} restaurado com sucesso")
            return True
            
        except Exception as e:
            # Tentar restaurar backup anterior em caso de erro
            logger.error(f"Erro na restauração, tentando restaurar backup anterior: {e}")
            try:
                database_manager.restore_database(current_backup.file_path)
            except:
                pass
            raise
    
    def _restore_incremental_backup(self, backup_info: BackupInfo) -> bool:
        """Restaura backup incremental"""
        backup_path = Path(backup_info.file_path)
        
        if not backup_path.exists():
            raise ERPException(f"Arquivo de backup não encontrado: {backup_path}")
        
        try:
            with zipfile.ZipFile(backup_path, 'r') as zipf:
                # Restaurar banco de dados
                zipf.extract("database.db", "temp")
                database_manager.restore_database("temp/database.db")
                
                # Restaurar logs
                for log_file in zipf.namelist():
                    if log_file.startswith("logs/"):
                        zipf.extract(log_file, ".")
                
                # Restaurar configurações
                for config_file in zipf.namelist():
                    if config_file.startswith("config/"):
                        zipf.extract(config_file, ".")
            
            # Limpar arquivos temporários
            import shutil
            shutil.rmtree("temp", ignore_errors=True)
            
            logger.info(f"Backup incremental {backup_info.id} restaurado com sucesso")
            return True
            
        except Exception as e:
            logger.error(f"Erro ao restaurar backup incremental: {e}")
            raise
    
    def _restore_config_files(self, config_backup_path: Path):
        """Restaura arquivos de configuração"""
        try:
            with zipfile.ZipFile(config_backup_path, 'r') as zipf:
                for config_file in zipf.namelist():
                    if config_file.startswith("config/"):
                        zipf.extract(config_file, ".")
        except Exception as e:
            logger.warning(f"Erro ao restaurar configurações: {e}")
    
    def get_backup_list(self) -> List[BackupInfo]:
        """Retorna lista de backups"""
        return self._backup_history.copy()
    
    def get_backup_info(self, backup_id: str) -> Optional[BackupInfo]:
        """Retorna informações de um backup específico"""
        return next((b for b in self._backup_history if b.id == backup_id), None)
    
    def delete_backup(self, backup_id: str) -> bool:
        """Remove backup"""
        backup_info = self.get_backup_info(backup_id)
        
        if not backup_info:
            return False
        
        try:
            # Remover arquivo de backup
            backup_path = Path(backup_info.file_path)
            if backup_path.exists():
                backup_path.unlink()
            
            # Remover backup de configuração se existir
            config_backup = backup_info.metadata.get('config_backup')
            if config_backup and Path(config_backup).exists():
                Path(config_backup).unlink()
            
            # Remover do histórico
            self._backup_history = [b for b in self._backup_history if b.id != backup_id]
            self._save_backup_history()
            
            logger.info(f"Backup {backup_id} removido")
            return True
            
        except Exception as e:
            logger.error(f"Erro ao remover backup {backup_id}: {e}")
            return False
    
    def cleanup_old_backups(self):
        """Remove backups antigos"""
        cutoff_date = datetime.now() - timedelta(days=self.retention_days)
        
        old_backups = [
            backup for backup in self._backup_history
            if backup.timestamp < cutoff_date and backup.status == "success"
        ]
        
        for backup in old_backups:
            self.delete_backup(backup.id)
        
        logger.info(f"Removidos {len(old_backups)} backups antigos")
    
    def start_auto_backup(self):
        """Inicia backup automático"""
        if self._running:
            return
        
        self._running = True
        
        # Agendar backup automático
        schedule.every(self.auto_backup_interval).hours.do(self._auto_backup_job)
        
        # Iniciar thread do scheduler
        self._scheduler_thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self._scheduler_thread.start()
        
        logger.info("Backup automático iniciado")
    
    def stop_auto_backup(self):
        """Para backup automático"""
        self._running = False
        schedule.clear()
        
        if self._scheduler_thread:
            self._scheduler_thread.join(timeout=5)
        
        logger.info("Backup automático parado")
    
    def _run_scheduler(self):
        """Executa scheduler de backups"""
        while self._running:
            try:
                schedule.run_pending()
                time.sleep(60)  # Verificar a cada minuto
            except Exception as e:
                logger.error(f"Erro no scheduler de backup: {e}")
                time.sleep(60)
    
    def _auto_backup_job(self):
        """Job de backup automático"""
        try:
            # Criar backup incremental
            backup_info = self.create_incremental_backup("Backup automático")
            
            if backup_info.status == "success":
                logger.info("Backup automático concluído com sucesso")
            else:
                logger.error(f"Backup automático falhou: {backup_info.error_message}")
            
            # Limpar backups antigos
            self.cleanup_old_backups()
            
        except Exception as e:
            logger.error(f"Erro no backup automático: {e}")
    
    def get_backup_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de backup"""
        total_backups = len(self._backup_history)
        successful_backups = len([b for b in self._backup_history if b.status == "success"])
        failed_backups = len([b for b in self._backup_history if b.status == "failed"])
        
        total_size = sum(b.size_bytes for b in self._backup_history if b.status == "success")
        
        return {
            'total_backups': total_backups,
            'successful_backups': successful_backups,
            'failed_backups': failed_backups,
            'success_rate': (successful_backups / total_backups * 100) if total_backups > 0 else 0,
            'total_size_mb': round(total_size / (1024 * 1024), 2),
            'auto_backup_enabled': self._running,
            'retention_days': self.retention_days
        }


# Instância global do serviço de backup
backup_service = BackupService()
