# Guia de Deploy - Sistema ERP

## Visão Geral

Este guia fornece instruções completas para deploy do sistema ERP em diferentes ambientes, desde desenvolvimento até produção.

## Pré-requisitos

### Sistema Operacional
- Windows 10/11 (recomendado)
- Python 3.8+ instalado
- 4GB RAM mínimo (8GB recomendado)
- 2GB espaço em disco

### Dependências do Sistema
```bash
# Windows
# Python já deve estar instalado

# Verificar versão do Python
python --version

# Instalar pip se necessário
python -m ensurepip --upgrade
```

## Instalação

### 1. Clone/Download do Projeto

```bash
# Se usando Git
git clone <repository-url>
cd "ERP - Construção"

# Ou baixar e extrair o arquivo ZIP
```

### 2. Configuração do Ambiente Virtual

```bash
# Criar ambiente virtual
python -m venv venv

# Ativar ambiente virtual (Windows)
venv\Scripts\activate

# Ativar ambiente virtual (Linux/Mac)
source venv/bin/activate
```

### 3. Instalação de Dependências

```bash
# Instalar dependências básicas
pip install -r requirements.txt

# Ou instalar manualmente
pip install customtkinter==5.2.0
pip install openpyxl==3.1.2
pip install reportlab==4.0.4
pip install bcrypt==4.0.1
pip install cryptography==41.0.4
```

### 4. Configuração Inicial

```bash
# Executar script de setup
python deploy/setup.py

# Ou configurar manualmente
python -c "from deploy.setup import setup_environment; setup_environment()"
```

## Configuração

### 1. Arquivo de Configuração

Criar arquivo `config.json` na raiz do projeto:

```json
{
  "database": {
    "path": "loja.db",
    "backup_path": "backups/",
    "auto_backup": true,
    "backup_interval": 24,
    "max_backups": 10
  },
  "ui": {
    "theme": "dark",
    "color_theme": "blue",
    "fullscreen": true,
    "window_size": "1920x1080"
  },
  "security": {
    "session_timeout": 3600,
    "max_login_attempts": 3,
    "password_min_length": 8,
    "enable_audit": true
  },
  "business": {
    "company_name": "Sua Empresa",
    "company_address": "Endereço da Empresa",
    "company_phone": "(11) 99999-9999",
    "company_cnpj": "00.000.000/0001-00",
    "default_tax_rate": 0.0
  },
  "system": {
    "log_level": "INFO",
    "log_file": "logs/erp.log",
    "max_log_size": 10485760,
    "backup_logs": 5,
    "enable_performance_monitoring": true
  }
}
```

### 2. Estrutura de Diretórios

```
ERP - Construção/
├── backups/           # Backups automáticos
├── logs/             # Logs do sistema
├── cache/            # Cache de dados
├── config/           # Configurações
├── docs/             # Documentação
├── tests/            # Testes
└── deploy/           # Scripts de deploy
```

### 3. Permissões

```bash
# Windows - dar permissões de escrita
icacls "ERP - Construção" /grant Users:F /T

# Linux/Mac
chmod -R 755 "ERP - Construção"
```

## Deploy por Ambiente

### Desenvolvimento

```bash
# 1. Ativar ambiente virtual
venv\Scripts\activate

# 2. Instalar dependências de desenvolvimento
pip install pytest pytest-cov black flake8

# 3. Executar testes
python -m pytest tests/ -v

# 4. Executar aplicação
python main.py
```

### Homologação

```bash
# 1. Configurar ambiente
python deploy/setup.py --env=staging

# 2. Executar testes completos
python teste_sistema.py

# 3. Verificar integridade
python -c "from database import DatabaseManager; db = DatabaseManager(); print('Integridade:', db.verificar_integridade())"

# 4. Iniciar aplicação
python main.py
```

### Produção

```bash
# 1. Configurar ambiente de produção
python deploy/setup.py --env=production

# 2. Configurar backup automático
python -c "from services.backup_service import BackupService; BackupService().start_auto_backup()"

# 3. Verificar segurança
python -c "from infrastructure.security import SecurityManager; sm = SecurityManager(); sm.validate_configuration()"

# 4. Iniciar aplicação
python main.py
```

## Scripts de Deploy

### setup.py

```python
#!/usr/bin/env python3
"""
Script de configuração e deploy do sistema ERP
"""

import argparse
import os
import sys
import json
import shutil
from pathlib import Path

def setup_environment(env="development"):
    """Configura ambiente do sistema"""
    
    print(f"🔧 Configurando ambiente: {env}")
    
    # Criar diretórios necessários
    directories = [
        "backups",
        "logs", 
        "cache",
        "config",
        "temp"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"   ✅ Diretório criado: {directory}")
    
    # Configurar arquivo de configuração
    config_file = "config.json"
    if not os.path.exists(config_file):
        create_default_config(env)
        print(f"   ✅ Arquivo de configuração criado: {config_file}")
    
    # Configurar banco de dados
    setup_database()
    
    # Configurar logs
    setup_logging()
    
    print(f"🎉 Ambiente {env} configurado com sucesso!")

def create_default_config(env):
    """Cria arquivo de configuração padrão"""
    
    config = {
        "environment": env,
        "database": {
            "path": "loja.db",
            "backup_path": "backups/",
            "auto_backup": env == "production",
            "backup_interval": 24 if env == "production" else 168,
            "max_backups": 10 if env == "production" else 5
        },
        "ui": {
            "theme": "dark",
            "color_theme": "blue", 
            "fullscreen": True,
            "window_size": "1920x1080"
        },
        "security": {
            "session_timeout": 3600,
            "max_login_attempts": 3,
            "password_min_length": 8,
            "enable_audit": True
        },
        "business": {
            "company_name": "Sua Empresa",
            "company_address": "Endereço da Empresa",
            "company_phone": "(11) 99999-9999",
            "company_cnpj": "00.000.000/0001-00",
            "default_tax_rate": 0.0
        },
        "system": {
            "log_level": "INFO" if env == "production" else "DEBUG",
            "log_file": "logs/erp.log",
            "max_log_size": 10485760,
            "backup_logs": 5,
            "enable_performance_monitoring": True
        }
    }
    
    with open("config.json", "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

def setup_database():
    """Configura banco de dados"""
    try:
        from database import DatabaseManager
        db = DatabaseManager()
        db.verificar_integridade()
        print("   ✅ Banco de dados configurado e verificado")
    except Exception as e:
        print(f"   ❌ Erro ao configurar banco: {e}")

def setup_logging():
    """Configura sistema de logs"""
    try:
        from infrastructure.logging import setup_logging
        setup_logging()
        print("   ✅ Sistema de logs configurado")
    except Exception as e:
        print(f"   ❌ Erro ao configurar logs: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Setup do Sistema ERP")
    parser.add_argument("--env", choices=["development", "staging", "production"], 
                       default="development", help="Ambiente de deploy")
    
    args = parser.parse_args()
    setup_environment(args.env)
```

### start.py

```python
#!/usr/bin/env python3
"""
Script de inicialização do sistema ERP
"""

import sys
import os
import signal
from pathlib import Path

def check_environment():
    """Verifica se o ambiente está configurado"""
    
    # Verificar Python
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ é necessário")
        sys.exit(1)
    
    # Verificar dependências
    required_packages = [
        "customtkinter",
        "openpyxl", 
        "reportlab"
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Pacotes faltando: {', '.join(missing_packages)}")
        print("Execute: pip install -r requirements.txt")
        sys.exit(1)
    
    # Verificar arquivos essenciais
    essential_files = [
        "main.py",
        "database.py",
        "models.py",
        "config.json"
    ]
    
    missing_files = []
    for file in essential_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ Arquivos faltando: {', '.join(missing_files)}")
        sys.exit(1)
    
    print("✅ Ambiente verificado com sucesso")

def setup_signal_handlers():
    """Configura handlers para sinais do sistema"""
    
    def signal_handler(signum, frame):
        print("\n🛑 Sistema sendo encerrado...")
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

def start_application():
    """Inicia a aplicação"""
    
    print("🚀 Iniciando Sistema ERP...")
    
    try:
        # Importar e executar aplicação principal
        from main import main
        main()
        
    except KeyboardInterrupt:
        print("\n🛑 Aplicação interrompida pelo usuário")
    except Exception as e:
        print(f"❌ Erro ao iniciar aplicação: {e}")
        sys.exit(1)

if __name__ == "__main__":
    check_environment()
    setup_signal_handlers()
    start_application()
```

### backup.py

```python
#!/usr/bin/env python3
"""
Script de backup do sistema ERP
"""

import argparse
import sys
from datetime import datetime

def create_backup(backup_type="full", description=None):
    """Cria backup do sistema"""
    
    try:
        from services.backup_service import BackupService
        
        backup_service = BackupService()
        
        if backup_type == "full":
            backup_info = backup_service.create_full_backup(description)
        elif backup_type == "incremental":
            backup_info = backup_service.create_incremental_backup(description)
        else:
            print("❌ Tipo de backup inválido. Use 'full' ou 'incremental'")
            return False
        
        print(f"✅ Backup criado: {backup_info.id}")
        print(f"   Arquivo: {backup_info.file_path}")
        print(f"   Tamanho: {backup_info.size_mb:.2f} MB")
        print(f"   Data: {backup_info.created_at}")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro ao criar backup: {e}")
        return False

def list_backups():
    """Lista backups disponíveis"""
    
    try:
        from services.backup_service import BackupService
        
        backup_service = BackupService()
        backups = backup_service.get_backup_list()
        
        if not backups:
            print("📋 Nenhum backup encontrado")
            return
        
        print("📋 Backups disponíveis:")
        print("-" * 80)
        print(f"{'ID':<10} {'Tipo':<12} {'Data':<20} {'Tamanho':<10} {'Descrição'}")
        print("-" * 80)
        
        for backup in backups:
            print(f"{backup.id:<10} {backup.type:<12} {backup.created_at.strftime('%d/%m/%Y %H:%M'):<20} "
                  f"{backup.size_mb:.1f}MB{'':<5} {backup.description or 'N/A'}")
        
    except Exception as e:
        print(f"❌ Erro ao listar backups: {e}")

def restore_backup(backup_id):
    """Restaura backup"""
    
    try:
        from services.backup_service import BackupService
        
        backup_service = BackupService()
        
        # Confirmar restauração
        response = input(f"⚠️  Tem certeza que deseja restaurar o backup {backup_id}? (s/N): ")
        if response.lower() != 's':
            print("❌ Restauração cancelada")
            return False
        
        success = backup_service.restore_backup(backup_id)
        
        if success:
            print("✅ Backup restaurado com sucesso")
        else:
            print("❌ Erro ao restaurar backup")
        
        return success
        
    except Exception as e:
        print(f"❌ Erro ao restaurar backup: {e}")
        return False

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Gerenciamento de Backups")
    parser.add_argument("action", choices=["create", "list", "restore"], 
                       help="Ação a executar")
    parser.add_argument("--type", choices=["full", "incremental"], 
                       default="full", help="Tipo de backup")
    parser.add_argument("--description", help="Descrição do backup")
    parser.add_argument("--backup-id", help="ID do backup para restaurar")
    
    args = parser.parse_args()
    
    if args.action == "create":
        create_backup(args.type, args.description)
    elif args.action == "list":
        list_backups()
    elif args.action == "restore":
        if not args.backup_id:
            print("❌ ID do backup é obrigatório para restauração")
            sys.exit(1)
        restore_backup(args.backup_id)
```

## Monitoramento

### Logs

```bash
# Visualizar logs em tempo real
tail -f logs/erp.log

# Filtrar logs por nível
grep "ERROR" logs/erp.log

# Logs de auditoria
grep "AUDIT" logs/audit.log
```

### Performance

```bash
# Verificar uso de recursos
python -c "from infrastructure.monitoring import SystemMonitor; sm = SystemMonitor(); sm.get_system_stats()"

# Verificar integridade do banco
python -c "from database import DatabaseManager; db = DatabaseManager(); print('Integridade:', db.verificar_integridade())"
```

### Backup

```bash
# Verificar status do backup automático
python -c "from services.backup_service import BackupService; bs = BackupService(); print('Auto backup ativo:', bs.is_auto_backup_running())"

# Listar backups
python deploy/backup.py list
```

## Troubleshooting

### Problemas Comuns

#### 1. Erro de Importação

```bash
# Problema: ModuleNotFoundError
# Solução: Verificar ambiente virtual
venv\Scripts\activate
pip install -r requirements.txt
```

#### 2. Erro de Banco de Dados

```bash
# Problema: Database is locked
# Solução: Verificar processos em execução
tasklist | findstr python
# Finalizar processos se necessário
```

#### 3. Erro de Permissão

```bash
# Problema: Permission denied
# Solução: Executar como administrador ou ajustar permissões
icacls "ERP - Construção" /grant Users:F /T
```

#### 4. Interface Não Abre

```bash
# Problema: Tkinter não funciona
# Solução: Verificar instalação do Python
python -c "import tkinter; print('Tkinter OK')"
```

### Logs de Debug

```python
# Habilitar logs detalhados
import logging
logging.basicConfig(level=logging.DEBUG)

# Executar aplicação
python main.py
```

### Verificação de Integridade

```bash
# Teste completo do sistema
python teste_sistema.py

# Verificação específica do banco
python -c "from database import DatabaseManager; db = DatabaseManager(); db.verificar_integridade()"
```

## Manutenção

### Limpeza de Logs

```bash
# Limpar logs antigos (manter últimos 30 dias)
python -c "from infrastructure.logging import cleanup_old_logs; cleanup_old_logs(days=30)"
```

### Limpeza de Cache

```bash
# Limpar cache
python -c "from infrastructure.cache import cache_manager; cache_manager.clear()"
```

### Otimização do Banco

```bash
# Otimizar banco de dados
python -c "from database import DatabaseManager; db = DatabaseManager(); db.optimize_database()"
```

### Atualização

```bash
# Backup antes da atualização
python deploy/backup.py create --type=full --description="Pre-update backup"

# Aplicar atualização
# (copiar novos arquivos)

# Verificar integridade
python teste_sistema.py
```

## Segurança

### Configurações de Segurança

```json
{
  "security": {
    "session_timeout": 3600,
    "max_login_attempts": 3,
    "password_min_length": 8,
    "enable_audit": true,
    "encrypt_sensitive_data": true,
    "backup_encryption": true
  }
}
```

### Backup Seguro

```bash
# Backup com criptografia
python deploy/backup.py create --type=full --description="Secure backup"
```

### Auditoria

```bash
# Verificar logs de auditoria
grep "AUDIT" logs/audit.log | tail -20

# Relatório de segurança
python -c "from services.audit_service import AuditService; as = AuditService(); print(as.get_security_events(days=7))"
```

Este guia fornece todas as informações necessárias para deploy e manutenção do sistema ERP em diferentes ambientes.
