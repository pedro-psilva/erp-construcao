"""
Sistema de banco de dados enterprise para o ERP
Implementa transações, migrações, conexões pool e otimizações
"""

import sqlite3
import threading
import time
from contextlib import contextmanager
from typing import List, Tuple, Optional, Dict, Any, Generator
from datetime import datetime
from pathlib import Path
import json

from core.interfaces import RepositoryInterface, PaginationParams, PaginatedResult
from core.exceptions import DatabaseError, ValidationError, ConcurrencyError
from core.base import BaseRepository
from infrastructure.logging import logger
from config import config


class DatabaseConnection:
    """Wrapper para conexão SQLite com funcionalidades avançadas"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._local = threading.local()
        self._lock = threading.RLock()
    
    def get_connection(self) -> sqlite3.Connection:
        """Obtém conexão thread-safe"""
        if not hasattr(self._local, 'connection'):
            self._local.connection = sqlite3.connect(
                self.db_path,
                timeout=config.get_database_config().timeout,
                check_same_thread=False
            )
            
            # Configurar conexão
            self._configure_connection(self._local.connection)
        
        return self._local.connection
    
    def _configure_connection(self, conn: sqlite3.Connection):
        """Configura conexão SQLite"""
        db_config = config.get_database_config()
        
        # Habilitar foreign keys
        if db_config.enable_foreign_keys:
            conn.execute("PRAGMA foreign_keys = ON")
        
        # Configurar WAL mode para melhor concorrência
        if db_config.enable_wal_mode:
            conn.execute("PRAGMA journal_mode = WAL")
        
        # Configurar cache
        conn.execute(f"PRAGMA cache_size = {db_config.cache_size}")
        
        # Configurar timeout
        conn.execute(f"PRAGMA busy_timeout = {db_config.timeout * 1000}")
        
        # Otimizações de performance
        conn.execute("PRAGMA synchronous = NORMAL")
        conn.execute("PRAGMA temp_store = MEMORY")
        conn.execute("PRAGMA mmap_size = 268435456")  # 256MB
    
    def close(self):
        """Fecha conexão"""
        if hasattr(self._local, 'connection'):
            self._local.connection.close()
            delattr(self._local, 'connection')


class DatabaseMigration:
    """Sistema de migrações do banco de dados"""
    
    def __init__(self, connection: DatabaseConnection):
        self.connection = connection
        self._create_migrations_table()
    
    def _create_migrations_table(self):
        """Cria tabela de controle de migrações"""
        with self.connection.get_connection() as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS migrations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    version TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    checksum TEXT
                )
            ''')
    
    def get_applied_migrations(self) -> List[str]:
        """Retorna lista de migrações aplicadas"""
        with self.connection.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT version FROM migrations ORDER BY version")
            return [row[0] for row in cursor.fetchall()]
    
    def apply_migration(self, version: str, name: str, sql: str):
        """Aplica migração"""
        with self.connection.get_connection() as conn:
            try:
                # Executar migração
                conn.executescript(sql)
                
                # Registrar migração
                checksum = self._calculate_checksum(sql)
                conn.execute('''
                    INSERT INTO migrations (version, name, checksum)
                    VALUES (?, ?, ?)
                ''', (version, name, checksum))
                
                conn.commit()
                logger.info(f"Migração aplicada: {version} - {name}")
                
            except Exception as e:
                conn.rollback()
                logger.error(f"Erro ao aplicar migração {version}: {e}")
                raise DatabaseError(f"Falha na migração {version}: {e}")
    
    def _calculate_checksum(self, sql: str) -> str:
        """Calcula checksum da migração"""
        import hashlib
        return hashlib.md5(sql.encode()).hexdigest()


class DatabaseManager:
    """
    Gerenciador de banco de dados enterprise
    """
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or config.get_database_config().db_path
        self.connection = DatabaseConnection(self.db_path)
        self.migration = DatabaseMigration(self.connection)
        self._lock = threading.RLock()
        
        # Aplicar migrações
        self._apply_migrations()
    
    def _apply_migrations(self):
        """Aplica migrações pendentes"""
        applied_migrations = self.migration.get_applied_migrations()
        
        # Migração inicial
        if "001" not in applied_migrations:
            self.migration.apply_migration("001", "initial_schema", self._get_initial_schema())
        
        # Migração de índices
        if "002" not in applied_migrations:
            self.migration.apply_migration("002", "add_indexes", self._get_indexes_schema())
        
        # Migração de auditoria
        if "003" not in applied_migrations:
            self.migration.apply_migration("003", "add_audit", self._get_audit_schema())
    
    def _get_initial_schema(self) -> str:
        """Schema inicial do banco"""
        return '''
        -- Tabela de produtos
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE NOT NULL,
            nome TEXT NOT NULL,
            preco REAL NOT NULL CHECK (preco >= 0),
            estoque INTEGER NOT NULL DEFAULT 0 CHECK (estoque >= 0),
            data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            data_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            ativo BOOLEAN DEFAULT 1,
            observacoes TEXT
        );
        
        -- Tabela de vendas
        CREATE TABLE IF NOT EXISTS vendas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            numero_venda TEXT UNIQUE NOT NULL,
            data_venda TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            total REAL NOT NULL DEFAULT 0 CHECK (total >= 0),
            status TEXT DEFAULT 'pendente' CHECK (status IN ('pendente', 'finalizada', 'cancelada')),
            usuario_id TEXT,
            observacoes TEXT,
            data_finalizacao TIMESTAMP
        );
        
        -- Tabela de itens da venda
        CREATE TABLE IF NOT EXISTS itens_venda (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            venda_id INTEGER NOT NULL,
            produto_id INTEGER NOT NULL,
            codigo_produto TEXT NOT NULL,
            nome_produto TEXT NOT NULL,
            quantidade INTEGER NOT NULL CHECK (quantidade > 0),
            preco_unitario REAL NOT NULL CHECK (preco_unitario >= 0),
            subtotal REAL NOT NULL CHECK (subtotal >= 0),
            data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (venda_id) REFERENCES vendas (id) ON DELETE CASCADE,
            FOREIGN KEY (produto_id) REFERENCES produtos (id)
        );
        
        -- Tabela de histórico de estoque
        CREATE TABLE IF NOT EXISTS historico_estoque (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            produto_id INTEGER NOT NULL,
            tipo_movimento TEXT NOT NULL CHECK (tipo_movimento IN ('entrada', 'saida', 'ajuste', 'cadastro')),
            quantidade INTEGER NOT NULL,
            estoque_anterior INTEGER NOT NULL,
            estoque_atual INTEGER NOT NULL,
            data_movimento TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            usuario_id TEXT,
            observacao TEXT,
            venda_id INTEGER,
            FOREIGN KEY (produto_id) REFERENCES produtos (id),
            FOREIGN KEY (venda_id) REFERENCES vendas (id)
        );
        
        -- Tabela de usuários
        CREATE TABLE IF NOT EXISTS usuarios (
            id TEXT PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            nome_completo TEXT NOT NULL,
            role TEXT NOT NULL,
            ativo BOOLEAN DEFAULT 1,
            data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            ultimo_login TIMESTAMP
        );
        
        -- Triggers para atualização automática de timestamps
        CREATE TRIGGER IF NOT EXISTS update_produtos_timestamp
            AFTER UPDATE ON produtos
            FOR EACH ROW
            BEGIN
                UPDATE produtos SET data_atualizacao = CURRENT_TIMESTAMP WHERE id = NEW.id;
            END;
        
        -- Trigger para atualizar estoque automaticamente
        CREATE TRIGGER IF NOT EXISTS update_estoque_after_venda
            AFTER INSERT ON itens_venda
            FOR EACH ROW
            BEGIN
                UPDATE produtos 
                SET estoque = estoque - NEW.quantidade,
                    data_atualizacao = CURRENT_TIMESTAMP
                WHERE id = NEW.produto_id;
                
                INSERT INTO historico_estoque (
                    produto_id, tipo_movimento, quantidade, 
                    estoque_anterior, estoque_atual, venda_id, observacao
                ) VALUES (
                    NEW.produto_id, 'saida', -NEW.quantidade,
                    (SELECT estoque + NEW.quantidade FROM produtos WHERE id = NEW.produto_id),
                    (SELECT estoque FROM produtos WHERE id = NEW.produto_id),
                    NEW.venda_id, 'Venda automática'
                );
            END;
        '''
    
    def _get_indexes_schema(self) -> str:
        """Schema de índices para performance"""
        return '''
        -- Índices para produtos
        CREATE INDEX IF NOT EXISTS idx_produtos_codigo ON produtos(codigo);
        CREATE INDEX IF NOT EXISTS idx_produtos_nome ON produtos(nome);
        CREATE INDEX IF NOT EXISTS idx_produtos_ativo ON produtos(ativo);
        
        -- Índices para vendas
        CREATE INDEX IF NOT EXISTS idx_vendas_data ON vendas(data_venda);
        CREATE INDEX IF NOT EXISTS idx_vendas_status ON vendas(status);
        CREATE INDEX IF NOT EXISTS idx_vendas_numero ON vendas(numero_venda);
        CREATE INDEX IF NOT EXISTS idx_vendas_usuario ON vendas(usuario_id);
        
        -- Índices para itens_venda
        CREATE INDEX IF NOT EXISTS idx_itens_venda_id ON itens_venda(venda_id);
        CREATE INDEX IF NOT EXISTS idx_itens_produto_id ON itens_venda(produto_id);
        
        -- Índices para histórico_estoque
        CREATE INDEX IF NOT EXISTS idx_historico_produto ON historico_estoque(produto_id);
        CREATE INDEX IF NOT EXISTS idx_historico_data ON historico_estoque(data_movimento);
        CREATE INDEX IF NOT EXISTS idx_historico_tipo ON historico_estoque(tipo_movimento);
        '''
    
    def _get_audit_schema(self) -> str:
        """Schema de auditoria"""
        return '''
        -- Tabela de auditoria
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id TEXT,
            acao TEXT NOT NULL,
            recurso TEXT NOT NULL,
            recurso_id TEXT,
            dados_anteriores TEXT,
            dados_novos TEXT,
            ip_address TEXT,
            user_agent TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'SUCCESS'
        );
        
        -- Índices para auditoria
        CREATE INDEX IF NOT EXISTS idx_audit_usuario ON audit_log(usuario_id);
        CREATE INDEX IF NOT EXISTS idx_audit_recurso ON audit_log(recurso);
        CREATE INDEX IF NOT EXISTS idx_audit_timestamp ON audit_log(timestamp);
        CREATE INDEX IF NOT EXISTS idx_audit_acao ON audit_log(acao);
        '''
    
    @contextmanager
    def transaction(self):
        """Context manager para transações"""
        conn = self.connection.get_connection()
        
        try:
            conn.execute("BEGIN IMMEDIATE")
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Erro na transação: {e}")
            raise DatabaseError(f"Falha na transação: {e}")
    
    @contextmanager
    def read_transaction(self):
        """Context manager para transações de leitura"""
        conn = self.connection.get_connection()
        
        try:
            conn.execute("BEGIN DEFERRED")
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Erro na transação de leitura: {e}")
            raise DatabaseError(f"Falha na transação de leitura: {e}")
    
    def execute_query(self, query: str, params: Tuple = ()) -> List[Tuple]:
        """Executa query de seleção"""
        try:
            with self.read_transaction() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                return cursor.fetchall()
        except Exception as e:
            logger.error(f"Erro ao executar query: {e}")
            raise DatabaseError(f"Falha na query: {e}")
    
    def execute_update(self, query: str, params: Tuple = ()) -> int:
        """Executa query de atualização"""
        try:
            with self.transaction() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                return cursor.rowcount
        except Exception as e:
            logger.error(f"Erro ao executar update: {e}")
            raise DatabaseError(f"Falha no update: {e}")
    
    def execute_insert(self, query: str, params: Tuple = ()) -> int:
        """Executa query de inserção"""
        try:
            with self.transaction() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                return cursor.lastrowid
        except Exception as e:
            logger.error(f"Erro ao executar insert: {e}")
            raise DatabaseError(f"Falha no insert: {e}")
    
    def execute_script(self, script: str):
        """Executa script SQL"""
        try:
            with self.transaction() as conn:
                conn.executescript(script)
        except Exception as e:
            logger.error(f"Erro ao executar script: {e}")
            raise DatabaseError(f"Falha no script: {e}")
    
    def get_table_info(self, table_name: str) -> List[Dict[str, Any]]:
        """Retorna informações da tabela"""
        query = f"PRAGMA table_info({table_name})"
        columns = self.execute_query(query)
        
        return [
            {
                'cid': col[0],
                'name': col[1],
                'type': col[2],
                'notnull': bool(col[3]),
                'default_value': col[4],
                'pk': bool(col[5])
            }
            for col in columns
        ]
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas do banco"""
        stats = {}
        
        # Tamanho do arquivo
        db_file = Path(self.db_path)
        if db_file.exists():
            stats['file_size_mb'] = round(db_file.stat().st_size / (1024 * 1024), 2)
        
        # Contagem de registros por tabela
        tables = ['produtos', 'vendas', 'itens_venda', 'historico_estoque', 'usuarios', 'audit_log']
        for table in tables:
            try:
                count = self.execute_query(f"SELECT COUNT(*) FROM {table}")[0][0]
                stats[f'{table}_count'] = count
            except:
                stats[f'{table}_count'] = 0
        
        # Informações de performance
        with self.connection.get_connection() as conn:
            cursor = conn.cursor()
            
            # Cache hit ratio
            cursor.execute("PRAGMA cache_size")
            stats['cache_size'] = cursor.fetchone()[0]
            
            # Page count
            cursor.execute("PRAGMA page_count")
            stats['page_count'] = cursor.fetchone()[0]
            
            # Page size
            cursor.execute("PRAGMA page_size")
            stats['page_size'] = cursor.fetchone()[0]
        
        return stats
    
    def optimize_database(self):
        """Otimiza banco de dados"""
        try:
            with self.transaction() as conn:
                # VACUUM para reorganizar
                conn.execute("VACUUM")
                
                # ANALYZE para atualizar estatísticas
                conn.execute("ANALYZE")
                
                # Reindexar
                conn.execute("REINDEX")
            
            logger.info("Banco de dados otimizado com sucesso")
            
        except Exception as e:
            logger.error(f"Erro ao otimizar banco: {e}")
            raise DatabaseError(f"Falha na otimização: {e}")
    
    def backup_database(self, backup_path: str = None) -> str:
        """Cria backup do banco de dados"""
        if not backup_path:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = f"backup_loja_{timestamp}.db"
        
        try:
            import shutil
            
            # Fazer backup do arquivo
            shutil.copy2(self.db_path, backup_path)
            
            logger.info(f"Backup criado: {backup_path}")
            return backup_path
            
        except Exception as e:
            logger.error(f"Erro ao criar backup: {e}")
            raise DatabaseError(f"Falha no backup: {e}")
    
    def restore_database(self, backup_path: str):
        """Restaura banco de dados do backup"""
        try:
            import shutil
            
            # Fazer backup do banco atual
            current_backup = f"backup_before_restore_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
            shutil.copy2(self.db_path, current_backup)
            
            # Restaurar do backup
            shutil.copy2(backup_path, self.db_path)
            
            logger.info(f"Banco restaurado de: {backup_path}")
            
        except Exception as e:
            logger.error(f"Erro ao restaurar backup: {e}")
            raise DatabaseError(f"Falha na restauração: {e}")
    
    def close(self):
        """Fecha conexões"""
        self.connection.close()


# Instância global do gerenciador de banco
database_manager = DatabaseManager()
