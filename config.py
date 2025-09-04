"""
Configurações centralizadas do sistema ERP
Implementa padrão Singleton para configurações globais
"""

import os
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class DatabaseConfig:
    """Configurações do banco de dados"""
    db_path: str = "loja.db"
    backup_dir: str = "backups"
    max_connections: int = 10
    timeout: int = 30
    enable_foreign_keys: bool = True
    enable_wal_mode: bool = True
    cache_size: int = 2000


@dataclass
class UIConfig:
    """Configurações da interface"""
    theme: str = "light"
    color_scheme: str = "blue"
    window_title: str = "ERP - Construção"
    window_icon: Optional[str] = None
    fullscreen: bool = True
    min_width: int = 1200
    min_height: int = 800
    font_family: str = "Segoe UI"
    font_size: int = 12


@dataclass
class SecurityConfig:
    """Configurações de segurança"""
    max_login_attempts: int = 3
    session_timeout: int = 3600  # 1 hora
    password_min_length: int = 8
    enable_audit_log: bool = True
    encrypt_sensitive_data: bool = True


@dataclass
class BusinessConfig:
    """Configurações de negócio"""
    company_name: str = "Loja de Construção"
    company_cnpj: str = "00.000.000/0001-00"
    company_address: str = "Endereço da Empresa"
    company_phone: str = "(00) 0000-0000"
    company_email: str = "contato@empresa.com"
    tax_rate: float = 0.0
    currency_symbol: str = "R$"
    date_format: str = "%d/%m/%Y"
    time_format: str = "%H:%M:%S"


@dataclass
class SystemConfig:
    """Configurações do sistema"""
    log_level: str = "INFO"
    log_file: str = "logs/system.log"
    max_log_size: int = 10 * 1024 * 1024  # 10MB
    backup_retention_days: int = 30
    auto_backup_interval: int = 24  # horas
    enable_telemetry: bool = False
    debug_mode: bool = False


class ConfigManager:
    """
    Gerenciador de configurações usando padrão Singleton
    Centraliza todas as configurações do sistema
    """
    
    _instance: Optional['ConfigManager'] = None
    _initialized: bool = False
    
    def __new__(cls) -> 'ConfigManager':
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self._load_config()
            ConfigManager._initialized = True
    
    def _load_config(self):
        """Carrega configurações do arquivo ou usa padrões"""
        self.database = DatabaseConfig()
        self.ui = UIConfig()
        self.security = SecurityConfig()
        self.business = BusinessConfig()
        self.system = SystemConfig()
        
        # Criar diretórios necessários
        self._create_directories()
    
    def _create_directories(self):
        """Cria diretórios necessários para o sistema"""
        directories = [
            self.database.backup_dir,
            "logs",
            "exports",
            "temp"
        ]
        
        for directory in directories:
            Path(directory).mkdir(exist_ok=True)
    
    def get_database_config(self) -> DatabaseConfig:
        """Retorna configurações do banco de dados"""
        return self.database
    
    def get_ui_config(self) -> UIConfig:
        """Retorna configurações da interface"""
        return self.ui
    
    def get_security_config(self) -> SecurityConfig:
        """Retorna configurações de segurança"""
        return self.security
    
    def get_business_config(self) -> BusinessConfig:
        """Retorna configurações de negócio"""
        return self.business
    
    def get_system_config(self) -> SystemConfig:
        """Retorna configurações do sistema"""
        return self.system
    
    def update_config(self, section: str, **kwargs):
        """Atualiza configurações específicas"""
        if hasattr(self, section):
            config = getattr(self, section)
            for key, value in kwargs.items():
                if hasattr(config, key):
                    setattr(config, key, value)
    
    def save_config(self, file_path: str = "config.json"):
        """Salva configurações em arquivo JSON"""
        import json
        
        config_data = {
            "database": self.database.__dict__,
            "ui": self.ui.__dict__,
            "security": self.security.__dict__,
            "business": self.business.__dict__,
            "system": self.system.__dict__
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(config_data, f, indent=2, ensure_ascii=False)
    
    def load_config_from_file(self, file_path: str = "config.json"):
        """Carrega configurações de arquivo JSON"""
        import json
        
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
            
            # Atualizar configurações
            for section, values in config_data.items():
                if hasattr(self, section):
                    config = getattr(self, section)
                    for key, value in values.items():
                        if hasattr(config, key):
                            setattr(config, key, value)


# Instância global do gerenciador de configurações
config = ConfigManager()
