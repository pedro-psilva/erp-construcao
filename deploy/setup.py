#!/usr/bin/env python3
"""
Script de configuração e deploy do sistema ERP
"""

import argparse
import os
import sys
import json
import shutil
import subprocess
from pathlib import Path
from datetime import datetime

def setup_environment(env="development"):
    """Configura ambiente do sistema"""
    
    print(f"🔧 Configurando ambiente: {env}")
    
    # Criar diretórios necessários
    directories = [
        "backups",
        "logs", 
        "cache",
        "config",
        "temp",
        "docs",
        "tests"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"   ✅ Diretório criado: {directory}")
    
    # Configurar arquivo de configuração
    config_file = "config.json"
    if not os.path.exists(config_file):
        create_default_config(env)
        print(f"   ✅ Arquivo de configuração criado: {config_file}")
    else:
        print(f"   ℹ️  Arquivo de configuração já existe: {config_file}")
    
    # Configurar banco de dados
    setup_database()
    
    # Configurar logs
    setup_logging()
    
    # Configurar cache
    setup_cache()
    
    # Verificar dependências
    check_dependencies()
    
    print(f"🎉 Ambiente {env} configurado com sucesso!")

def create_default_config(env):
    """Cria arquivo de configuração padrão"""
    
    config = {
        "environment": env,
        "version": "2.0.0",
        "database": {
            "path": "loja.db",
            "backup_path": "backups/",
            "auto_backup": env == "production",
            "backup_interval": 24 if env == "production" else 168,
            "max_backups": 10 if env == "production" else 5,
            "connection_pool_size": 10,
            "query_timeout": 30
        },
        "ui": {
            "theme": "dark",
            "color_theme": "blue", 
            "fullscreen": True,
            "window_size": "1920x1080",
            "font_family": "Segoe UI",
            "font_size": 12
        },
        "security": {
            "session_timeout": 3600,
            "max_login_attempts": 3,
            "password_min_length": 8,
            "enable_audit": True,
            "encrypt_sensitive_data": True,
            "backup_encryption": True
        },
        "business": {
            "company_name": "Sua Empresa",
            "company_address": "Endereço da Empresa",
            "company_phone": "(11) 99999-9999",
            "company_cnpj": "00.000.000/0001-00",
            "default_tax_rate": 0.0,
            "currency": "BRL",
            "date_format": "%d/%m/%Y"
        },
        "system": {
            "log_level": "INFO" if env == "production" else "DEBUG",
            "log_file": "logs/erp.log",
            "max_log_size": 10485760,
            "backup_logs": 5,
            "enable_performance_monitoring": True,
            "cache_ttl": 3600,
            "max_cache_size": 100
        },
        "features": {
            "enable_cupom_fiscal": True,
            "enable_xlsx_export": True,
            "enable_auto_backup": True,
            "enable_audit": True,
            "enable_cache": True
        }
    }
    
    with open("config.json", "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

def setup_database():
    """Configura banco de dados"""
    try:
        from database import DatabaseManager
        db = DatabaseManager()
        
        # Verificar integridade
        if db.verificar_integridade():
            print("   ✅ Banco de dados configurado e verificado")
        else:
            print("   ⚠️  Problemas de integridade encontrados no banco")
            
        # Otimizar banco se necessário
        db.optimize_database()
        print("   ✅ Banco de dados otimizado")
        
    except Exception as e:
        print(f"   ❌ Erro ao configurar banco: {e}")

def setup_logging():
    """Configura sistema de logs"""
    try:
        # Criar arquivo de log se não existir
        log_file = "logs/erp.log"
        if not os.path.exists(log_file):
            Path(log_file).touch()
            print(f"   ✅ Arquivo de log criado: {log_file}")
        
        # Configurar logging se módulo existir
        try:
            from infrastructure.logging import setup_logging
            setup_logging()
            print("   ✅ Sistema de logs configurado")
        except ImportError:
            print("   ℹ️  Módulo de logging não encontrado, usando configuração básica")
            
    except Exception as e:
        print(f"   ❌ Erro ao configurar logs: {e}")

def setup_cache():
    """Configura sistema de cache"""
    try:
        # Criar diretório de cache
        cache_dir = "cache"
        Path(cache_dir).mkdir(exist_ok=True)
        
        # Configurar cache se módulo existir
        try:
            from infrastructure.cache import cache_manager
            cache_manager.clear()  # Limpar cache antigo
            print("   ✅ Sistema de cache configurado")
        except ImportError:
            print("   ℹ️  Módulo de cache não encontrado, usando configuração básica")
            
    except Exception as e:
        print(f"   ❌ Erro ao configurar cache: {e}")

def check_dependencies():
    """Verifica dependências do sistema"""
    
    required_packages = [
        "customtkinter",
        "openpyxl", 
        "reportlab",
        "bcrypt",
        "cryptography"
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"   ⚠️  Pacotes faltando: {', '.join(missing_packages)}")
        print("   💡 Execute: pip install -r requirements.txt")
    else:
        print("   ✅ Todas as dependências estão instaladas")
    
    # Verificar versão do Python
    if sys.version_info < (3, 8):
        print("   ❌ Python 3.8+ é necessário")
        return False
    else:
        print(f"   ✅ Python {sys.version_info.major}.{sys.version_info.minor} OK")
    
    return len(missing_packages) == 0

def create_requirements_file():
    """Cria arquivo requirements.txt"""
    
    requirements = [
        "customtkinter==5.2.0",
        "openpyxl==3.1.2",
        "reportlab==4.0.4",
        "bcrypt==4.0.1",
        "cryptography==41.0.4",
        "pytest==7.4.0",
        "pytest-cov==4.1.0",
        "black==23.7.0",
        "flake8==6.0.0"
    ]
    
    with open("requirements.txt", "w") as f:
        f.write("\n".join(requirements))
    
    print("   ✅ Arquivo requirements.txt criado")

def create_startup_script():
    """Cria script de inicialização"""
    
    startup_script = """@echo off
echo Iniciando Sistema ERP...
cd /d "%~dp0"
python main.py
pause
"""
    
    with open("start.bat", "w") as f:
        f.write(startup_script)
    
    print("   ✅ Script de inicialização criado: start.bat")

def run_tests():
    """Executa testes do sistema"""
    
    print("🧪 Executando testes do sistema...")
    
    try:
        # Executar teste principal
        result = subprocess.run([sys.executable, "teste_sistema.py"], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("   ✅ Todos os testes passaram")
        else:
            print("   ❌ Alguns testes falharam")
            print(f"   📋 Saída: {result.stdout}")
            if result.stderr:
                print(f"   ❌ Erros: {result.stderr}")
                
    except Exception as e:
        print(f"   ❌ Erro ao executar testes: {e}")

def create_backup():
    """Cria backup inicial"""
    
    print("💾 Criando backup inicial...")
    
    try:
        from services.backup_service import BackupService
        backup_service = BackupService()
        backup_info = backup_service.create_full_backup("Backup inicial do setup")
        print(f"   ✅ Backup criado: {backup_info.id}")
    except Exception as e:
        print(f"   ⚠️  Erro ao criar backup: {e}")

def main():
    """Função principal"""
    
    parser = argparse.ArgumentParser(description="Setup do Sistema ERP")
    parser.add_argument("--env", choices=["development", "staging", "production"], 
                       default="development", help="Ambiente de deploy")
    parser.add_argument("--create-requirements", action="store_true",
                       help="Criar arquivo requirements.txt")
    parser.add_argument("--create-startup", action="store_true",
                       help="Criar script de inicialização")
    parser.add_argument("--run-tests", action="store_true",
                       help="Executar testes após setup")
    parser.add_argument("--create-backup", action="store_true",
                       help="Criar backup inicial")
    parser.add_argument("--full-setup", action="store_true",
                       help="Setup completo (inclui todos os parâmetros)")
    
    args = parser.parse_args()
    
    # Setup completo
    if args.full_setup:
        args.create_requirements = True
        args.create_startup = True
        args.run_tests = True
        args.create_backup = True
    
    print("🚀 Iniciando setup do Sistema ERP")
    print(f"📅 Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"🌍 Ambiente: {args.env}")
    print("-" * 50)
    
    # Configurar ambiente
    setup_environment(args.env)
    
    # Criar arquivos adicionais se solicitado
    if args.create_requirements:
        create_requirements_file()
    
    if args.create_startup:
        create_startup_script()
    
    # Executar testes se solicitado
    if args.run_tests:
        run_tests()
    
    # Criar backup se solicitado
    if args.create_backup:
        create_backup()
    
    print("-" * 50)
    print("🎉 Setup concluído com sucesso!")
    print("💡 Para iniciar o sistema, execute: python main.py")
    print("💡 Ou use o script: start.bat (Windows)")

if __name__ == "__main__":
    main()