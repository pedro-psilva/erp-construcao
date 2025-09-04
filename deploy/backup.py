#!/usr/bin/env python3
"""
Script de backup do sistema ERP
"""

import argparse
import sys
import os
from datetime import datetime
from pathlib import Path

def create_backup(backup_type="full", description=None):
    """Cria backup do sistema"""
    
    print(f"💾 Criando backup {backup_type}...")
    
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
        
        print(f"✅ Backup criado com sucesso!")
        print(f"   ID: {backup_info.id}")
        print(f"   Arquivo: {backup_info.file_path}")
        print(f"   Tamanho: {backup_info.size_mb:.2f} MB")
        print(f"   Data: {backup_info.created_at.strftime('%d/%m/%Y %H:%M:%S')}")
        print(f"   Descrição: {backup_info.description or 'N/A'}")
        
        return True
        
    except ImportError:
        print("❌ Módulo de backup não encontrado")
        print("💡 Usando método de backup básico...")
        return create_basic_backup(description)
    except Exception as e:
        print(f"❌ Erro ao criar backup: {e}")
        return False

def create_basic_backup(description=None):
    """Cria backup básico usando SQLite"""
    
    try:
        import sqlite3
        import shutil
        from datetime import datetime
        
        # Verificar se banco existe
        db_file = "loja.db"
        if not os.path.exists(db_file):
            print("❌ Arquivo de banco não encontrado")
            return False
        
        # Criar diretório de backup se não existir
        backup_dir = Path("backups")
        backup_dir.mkdir(exist_ok=True)
        
        # Gerar nome do arquivo
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = backup_dir / f"backup_loja_{timestamp}.db"
        
        # Copiar arquivo
        shutil.copy2(db_file, backup_file)
        
        # Obter tamanho
        size_mb = backup_file.stat().st_size / (1024 * 1024)
        
        print(f"✅ Backup básico criado!")
        print(f"   Arquivo: {backup_file}")
        print(f"   Tamanho: {size_mb:.2f} MB")
        print(f"   Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro ao criar backup básico: {e}")
        return False

def list_backups():
    """Lista backups disponíveis"""
    
    print("📋 Listando backups disponíveis...")
    
    try:
        from services.backup_service import BackupService
        
        backup_service = BackupService()
        backups = backup_service.get_backup_list()
        
        if not backups:
            print("📋 Nenhum backup encontrado")
            return
        
        print(f"📋 {len(backups)} backups encontrados:")
        print("-" * 100)
        print(f"{'ID':<10} {'Tipo':<12} {'Data':<20} {'Tamanho':<10} {'Descrição'}")
        print("-" * 100)
        
        for backup in backups:
            print(f"{backup.id:<10} {backup.type:<12} {backup.created_at.strftime('%d/%m/%Y %H:%M'):<20} "
                  f"{backup.size_mb:.1f}MB{'':<5} {backup.description or 'N/A'}")
        
    except ImportError:
        print("💡 Módulo de backup não encontrado, listando arquivos básicos...")
        list_basic_backups()
    except Exception as e:
        print(f"❌ Erro ao listar backups: {e}")

def list_basic_backups():
    """Lista backups básicos"""
    
    backup_dir = Path("backups")
    if not backup_dir.exists():
        print("📋 Nenhum backup encontrado")
        return
    
    backup_files = list(backup_dir.glob("backup_loja_*.db"))
    
    if not backup_files:
        print("📋 Nenhum backup encontrado")
        return
    
    print(f"📋 {len(backup_files)} backups encontrados:")
    print("-" * 80)
    print(f"{'Arquivo':<30} {'Data':<20} {'Tamanho':<10}")
    print("-" * 80)
    
    for backup_file in sorted(backup_files, reverse=True):
        stat = backup_file.stat()
        size_mb = stat.st_size / (1024 * 1024)
        mod_time = datetime.fromtimestamp(stat.st_mtime)
        
        print(f"{backup_file.name:<30} {mod_time.strftime('%d/%m/%Y %H:%M'):<20} {size_mb:.1f}MB")

def restore_backup(backup_id):
    """Restaura backup"""
    
    print(f"🔄 Restaurando backup {backup_id}...")
    
    try:
        from services.backup_service import BackupService
        
        backup_service = BackupService()
        
        # Verificar se backup existe
        backups = backup_service.get_backup_list()
        backup = next((b for b in backups if b.id == backup_id), None)
        
        if not backup:
            print(f"❌ Backup {backup_id} não encontrado")
            return False
        
        # Confirmar restauração
        print(f"⚠️  Backup a ser restaurado:")
        print(f"   ID: {backup.id}")
        print(f"   Data: {backup.created_at.strftime('%d/%m/%Y %H:%M:%S')}")
        print(f"   Tamanho: {backup.size_mb:.2f} MB")
        print(f"   Descrição: {backup.description or 'N/A'}")
        
        response = input("\n⚠️  Tem certeza que deseja restaurar este backup? (s/N): ")
        if response.lower() != 's':
            print("❌ Restauração cancelada")
            return False
        
        # Criar backup atual antes de restaurar
        print("💾 Criando backup de segurança...")
        current_backup = backup_service.create_full_backup("Backup antes da restauração")
        print(f"   Backup de segurança criado: {current_backup.id}")
        
        # Restaurar backup
        success = backup_service.restore_backup(backup_id)
        
        if success:
            print("✅ Backup restaurado com sucesso!")
            print("💡 Reinicie o sistema para aplicar as mudanças")
        else:
            print("❌ Erro ao restaurar backup")
        
        return success
        
    except ImportError:
        print("❌ Módulo de backup não encontrado")
        print("💡 Restauração manual necessária")
        return False
    except Exception as e:
        print(f"❌ Erro ao restaurar backup: {e}")
        return False

def delete_backup(backup_id):
    """Remove backup"""
    
    print(f"🗑️  Removendo backup {backup_id}...")
    
    try:
        from services.backup_service import BackupService
        
        backup_service = BackupService()
        
        # Verificar se backup existe
        backups = backup_service.get_backup_list()
        backup = next((b for b in backups if b.id == backup_id), None)
        
        if not backup:
            print(f"❌ Backup {backup_id} não encontrado")
            return False
        
        # Confirmar exclusão
        print(f"⚠️  Backup a ser removido:")
        print(f"   ID: {backup.id}")
        print(f"   Data: {backup.created_at.strftime('%d/%m/%Y %H:%M:%S')}")
        print(f"   Tamanho: {backup.size_mb:.2f} MB")
        
        response = input("\n⚠️  Tem certeza que deseja remover este backup? (s/N): ")
        if response.lower() != 's':
            print("❌ Exclusão cancelada")
            return False
        
        success = backup_service.delete_backup(backup_id)
        
        if success:
            print("✅ Backup removido com sucesso!")
        else:
            print("❌ Erro ao remover backup")
        
        return success
        
    except ImportError:
        print("❌ Módulo de backup não encontrado")
        return False
    except Exception as e:
        print(f"❌ Erro ao remover backup: {e}")
        return False

def cleanup_old_backups():
    """Remove backups antigos"""
    
    print("🧹 Limpando backups antigos...")
    
    try:
        from services.backup_service import BackupService
        
        backup_service = BackupService()
        backup_service.cleanup_old_backups()
        
        print("✅ Limpeza de backups concluída")
        
    except ImportError:
        print("💡 Módulo de backup não encontrado, usando limpeza básica...")
        cleanup_basic_backups()
    except Exception as e:
        print(f"❌ Erro na limpeza: {e}")

def cleanup_basic_backups():
    """Limpeza básica de backups"""
    
    backup_dir = Path("backups")
    if not backup_dir.exists():
        print("📋 Nenhum backup para limpar")
        return
    
    backup_files = list(backup_dir.glob("backup_loja_*.db"))
    
    if len(backup_files) <= 5:
        print("📋 Poucos backups para limpar")
        return
    
    # Manter apenas os 5 mais recentes
    backup_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
    files_to_remove = backup_files[5:]
    
    for file in files_to_remove:
        file.unlink()
        print(f"   🗑️  Removido: {file.name}")
    
    print(f"✅ {len(files_to_remove)} backups antigos removidos")

def show_backup_status():
    """Mostra status do backup automático"""
    
    print("📊 Status do Backup Automático")
    print("-" * 40)
    
    try:
        from services.backup_service import BackupService
        
        backup_service = BackupService()
        
        is_running = backup_service.is_auto_backup_running()
        print(f"Status: {'🟢 Ativo' if is_running else '🔴 Inativo'}")
        
        if is_running:
            next_backup = backup_service.get_next_backup_time()
            if next_backup:
                print(f"Próximo backup: {next_backup.strftime('%d/%m/%Y %H:%M:%S')}")
        
        # Estatísticas
        backups = backup_service.get_backup_list()
        total_size = sum(b.size_mb for b in backups)
        
        print(f"Total de backups: {len(backups)}")
        print(f"Tamanho total: {total_size:.2f} MB")
        
    except ImportError:
        print("❌ Módulo de backup não encontrado")
    except Exception as e:
        print(f"❌ Erro ao obter status: {e}")

def main():
    """Função principal"""
    
    parser = argparse.ArgumentParser(description="Gerenciamento de Backups do Sistema ERP")
    parser.add_argument("action", choices=["create", "list", "restore", "delete", "cleanup", "status"], 
                       help="Ação a executar")
    parser.add_argument("--type", choices=["full", "incremental"], 
                       default="full", help="Tipo de backup")
    parser.add_argument("--description", help="Descrição do backup")
    parser.add_argument("--backup-id", help="ID do backup para restaurar/remover")
    
    args = parser.parse_args()
    
    print("💾 Sistema ERP - Gerenciador de Backups")
    print("=" * 50)
    
    if args.action == "create":
        create_backup(args.type, args.description)
    elif args.action == "list":
        list_backups()
    elif args.action == "restore":
        if not args.backup_id:
            print("❌ ID do backup é obrigatório para restauração")
            print("💡 Use: python deploy/backup.py list")
            sys.exit(1)
        restore_backup(args.backup_id)
    elif args.action == "delete":
        if not args.backup_id:
            print("❌ ID do backup é obrigatório para remoção")
            print("💡 Use: python deploy/backup.py list")
            sys.exit(1)
        delete_backup(args.backup_id)
    elif args.action == "cleanup":
        cleanup_old_backups()
    elif args.action == "status":
        show_backup_status()

if __name__ == "__main__":
    main()
