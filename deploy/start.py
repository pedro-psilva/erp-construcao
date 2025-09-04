#!/usr/bin/env python3
"""
Script de inicialização do sistema ERP
"""

import sys
import os
import signal
import time
import subprocess
from pathlib import Path
from datetime import datetime

def check_environment():
    """Verifica se o ambiente está configurado"""
    
    print("🔍 Verificando ambiente...")
    
    # Verificar Python
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ é necessário")
        print(f"   Versão atual: {sys.version}")
        return False
    
    print(f"   ✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    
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
            print(f"   ✅ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"   ❌ {package} (faltando)")
    
    if missing_packages:
        print(f"\n❌ Pacotes faltando: {', '.join(missing_packages)}")
        print("💡 Execute: pip install -r requirements.txt")
        return False
    
    # Verificar arquivos essenciais
    essential_files = [
        "main.py",
        "database.py",
        "models.py"
    ]
    
    missing_files = []
    for file in essential_files:
        if os.path.exists(file):
            print(f"   ✅ {file}")
        else:
            missing_files.append(file)
            print(f"   ❌ {file} (faltando)")
    
    if missing_files:
        print(f"\n❌ Arquivos faltando: {', '.join(missing_files)}")
        return False
    
    # Verificar configuração
    if os.path.exists("config.json"):
        print("   ✅ config.json")
    else:
        print("   ⚠️  config.json não encontrado, usando configuração padrão")
    
    print("✅ Ambiente verificado com sucesso")
    return True

def setup_signal_handlers():
    """Configura handlers para sinais do sistema"""
    
    def signal_handler(signum, frame):
        print(f"\n🛑 Sistema sendo encerrado... (sinal: {signum})")
        cleanup()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

def cleanup():
    """Limpeza antes de encerrar"""
    
    print("🧹 Executando limpeza...")
    
    try:
        # Limpar cache temporário se necessário
        temp_dir = Path("temp")
        if temp_dir.exists():
            for file in temp_dir.glob("*.tmp"):
                file.unlink()
        
        print("   ✅ Limpeza concluída")
    except Exception as e:
        print(f"   ⚠️  Erro na limpeza: {e}")

def check_database_integrity():
    """Verifica integridade do banco de dados"""
    
    print("🔍 Verificando integridade do banco de dados...")
    
    try:
        from database import DatabaseManager
        db = DatabaseManager()
        
        if db.verificar_integridade():
            print("   ✅ Banco de dados íntegro")
            return True
        else:
            print("   ⚠️  Problemas de integridade encontrados")
            return False
            
    except Exception as e:
        print(f"   ❌ Erro ao verificar integridade: {e}")
        return False

def check_system_resources():
    """Verifica recursos do sistema"""
    
    print("💻 Verificando recursos do sistema...")
    
    try:
        import psutil
        
        # Memória
        memory = psutil.virtual_memory()
        print(f"   💾 Memória: {memory.percent}% usado ({memory.available // (1024**3)}GB disponível)")
        
        if memory.percent > 90:
            print("   ⚠️  Pouca memória disponível")
        
        # Disco
        disk = psutil.disk_usage('.')
        print(f"   💿 Disco: {disk.percent}% usado ({disk.free // (1024**3)}GB disponível)")
        
        if disk.percent > 90:
            print("   ⚠️  Pouco espaço em disco")
        
        return True
        
    except ImportError:
        print("   ℹ️  psutil não disponível, pulando verificação de recursos")
        return True
    except Exception as e:
        print(f"   ⚠️  Erro ao verificar recursos: {e}")
        return True

def start_backup_service():
    """Inicia serviço de backup automático"""
    
    print("💾 Iniciando serviço de backup...")
    
    try:
        from services.backup_service import BackupService
        backup_service = BackupService()
        
        if not backup_service.is_auto_backup_running():
            backup_service.start_auto_backup()
            print("   ✅ Backup automático iniciado")
        else:
            print("   ℹ️  Backup automático já está rodando")
            
    except Exception as e:
        print(f"   ⚠️  Erro ao iniciar backup: {e}")

def start_application():
    """Inicia a aplicação"""
    
    print("🚀 Iniciando Sistema ERP...")
    print(f"📅 Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print("-" * 50)
    
    try:
        # Importar e executar aplicação principal
        from main import main
        main()
        
    except KeyboardInterrupt:
        print("\n🛑 Aplicação interrompida pelo usuário")
    except ImportError as e:
        print(f"❌ Erro de importação: {e}")
        print("💡 Verifique se todos os módulos estão instalados")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Erro ao iniciar aplicação: {e}")
        print("💡 Verifique os logs para mais detalhes")
        sys.exit(1)

def run_quick_test():
    """Executa teste rápido do sistema"""
    
    print("🧪 Executando teste rápido...")
    
    try:
        # Teste básico de importação
        from database import DatabaseManager
        from models import Produto, Venda
        
        # Teste de conexão com banco
        db = DatabaseManager()
        produtos = db.listar_produtos()
        
        print(f"   ✅ Teste básico passou ({len(produtos)} produtos no banco)")
        return True
        
    except Exception as e:
        print(f"   ❌ Teste básico falhou: {e}")
        return False

def show_system_info():
    """Mostra informações do sistema"""
    
    print("📊 Informações do Sistema")
    print("-" * 30)
    print(f"Python: {sys.version}")
    print(f"Plataforma: {sys.platform}")
    print(f"Diretório: {os.getcwd()}")
    print(f"Usuário: {os.getenv('USERNAME', 'N/A')}")
    print(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print("-" * 30)

def main():
    """Função principal"""
    
    print("🎯 Sistema ERP - Inicializador")
    print("=" * 50)
    
    # Mostrar informações do sistema
    show_system_info()
    
    # Verificar ambiente
    if not check_environment():
        print("\n❌ Ambiente não está configurado corretamente")
        print("💡 Execute: python deploy/setup.py")
        sys.exit(1)
    
    # Verificar integridade do banco
    if not check_database_integrity():
        print("\n⚠️  Problemas de integridade no banco de dados")
        response = input("Deseja continuar mesmo assim? (s/N): ")
        if response.lower() != 's':
            print("❌ Inicialização cancelada")
            sys.exit(1)
    
    # Verificar recursos do sistema
    check_system_resources()
    
    # Executar teste rápido
    if not run_quick_test():
        print("\n⚠️  Teste rápido falhou")
        response = input("Deseja continuar mesmo assim? (s/N): ")
        if response.lower() != 's':
            print("❌ Inicialização cancelada")
            sys.exit(1)
    
    # Configurar handlers de sinal
    setup_signal_handlers()
    
    # Iniciar serviços
    start_backup_service()
    
    print("\n✅ Sistema pronto para inicialização")
    print("💡 Pressione Ctrl+C para encerrar")
    print("=" * 50)
    
    # Aguardar um pouco antes de iniciar
    time.sleep(1)
    
    # Iniciar aplicação
    start_application()

if __name__ == "__main__":
    main()
