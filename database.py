import sqlite3
import os
from datetime import datetime
from typing import List, Tuple, Optional

class DatabaseManager:
    """Gerenciador do banco de dados SQLite para o sistema de loja"""
    
    def __init__(self, db_path: str = "loja.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Inicializa o banco de dados criando as tabelas necessárias"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Tabela de produtos
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS produtos (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        codigo TEXT UNIQUE NOT NULL,
                        nome TEXT NOT NULL,
                        preco REAL NOT NULL,
                        estoque INTEGER NOT NULL DEFAULT 0,
                        data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Tabela de vendas
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS vendas (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        data_venda TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        total REAL NOT NULL DEFAULT 0,
                        status TEXT DEFAULT 'pendente'
                    )
                ''')
                
                # Tabela de itens da venda
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS itens_venda (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        venda_id INTEGER NOT NULL,
                        produto_id INTEGER NOT NULL,
                        codigo_produto TEXT NOT NULL,
                        nome_produto TEXT NOT NULL,
                        quantidade INTEGER NOT NULL,
                        preco_unitario REAL NOT NULL,
                        subtotal REAL NOT NULL,
                        FOREIGN KEY (venda_id) REFERENCES vendas (id),
                        FOREIGN KEY (produto_id) REFERENCES produtos (id)
                    )
                ''')
                
                # Tabela de histórico de estoque
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS historico_estoque (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        produto_id INTEGER NOT NULL,
                        tipo_movimento TEXT NOT NULL,
                        quantidade INTEGER NOT NULL,
                        estoque_anterior INTEGER NOT NULL,
                        estoque_atual INTEGER NOT NULL,
                        data_movimento TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        observacao TEXT,
                        FOREIGN KEY (produto_id) REFERENCES produtos (id)
                    )
                ''')
                
                conn.commit()
                print("Banco de dados inicializado com sucesso!")
                
        except sqlite3.Error as e:
            print(f"Erro ao inicializar banco de dados: {e}")
    
    def cadastrar_produto(self, codigo: str, nome: str, preco: float, estoque: int) -> bool:
        """Cadastra um novo produto no sistema"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Verifica se o código já existe
                cursor.execute("SELECT id FROM produtos WHERE codigo = ?", (codigo,))
                if cursor.fetchone():
                    return False  # Código já existe
                
                # Insere o produto
                cursor.execute('''
                    INSERT INTO produtos (codigo, nome, preco, estoque)
                    VALUES (?, ?, ?, ?)
                ''', (codigo, nome, preco, estoque))
                
                # Registra no histórico de estoque
                produto_id = cursor.lastrowid
                cursor.execute('''
                    INSERT INTO historico_estoque 
                    (produto_id, tipo_movimento, quantidade, estoque_anterior, estoque_atual, observacao)
                    VALUES (?, 'cadastro', ?, 0, ?, 'Cadastro inicial do produto')
                ''', (produto_id, estoque, estoque))
                
                conn.commit()
                return True
                
        except sqlite3.Error as e:
            print(f"Erro ao cadastrar produto: {e}")
            return False
    
    def buscar_produto_por_codigo(self, codigo: str) -> Optional[Tuple]:
        """Busca um produto pelo código de barras"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, codigo, nome, preco, estoque 
                    FROM produtos 
                    WHERE codigo = ?
                ''', (codigo,))
                return cursor.fetchone()
        except sqlite3.Error as e:
            print(f"Erro ao buscar produto: {e}")
            return None
    
    def atualizar_produto(self, produto_id: int, codigo: str, nome: str, preco: float, estoque: int) -> bool:
        """Atualiza um produto existente"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Verificar se código já existe em outro produto
                cursor.execute("SELECT id FROM produtos WHERE codigo = ? AND id != ?", (codigo, produto_id))
                if cursor.fetchone():
                    return False  # Código já existe em outro produto
                
                # Atualizar produto
                cursor.execute('''
                    UPDATE produtos 
                    SET codigo = ?, nome = ?, preco = ?, estoque = ?
                    WHERE id = ?
                ''', (codigo, nome, preco, estoque, produto_id))
                
                conn.commit()
                return True
                
        except sqlite3.Error as e:
            print(f"Erro ao atualizar produto: {e}")
            return False
    
    def atualizar_estoque(self, produto_id: int, quantidade: int, tipo_movimento: str = "venda", observacao: str = "") -> bool:
        """Atualiza o estoque de um produto e registra no histórico"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Obtém estoque atual
                cursor.execute("SELECT estoque FROM produtos WHERE id = ?", (produto_id,))
                resultado = cursor.fetchone()
                if not resultado:
                    return False
                
                estoque_atual = resultado[0]
                novo_estoque = estoque_atual + quantidade
                
                # Validar se não ficará negativo (exceto para cadastro inicial)
                if novo_estoque < 0 and tipo_movimento != "cadastro":
                    return False
                
                # Atualiza estoque
                cursor.execute('''
                    UPDATE produtos 
                    SET estoque = ? 
                    WHERE id = ?
                ''', (novo_estoque, produto_id))
                
                # Registra no histórico
                cursor.execute('''
                    INSERT INTO historico_estoque 
                    (produto_id, tipo_movimento, quantidade, estoque_anterior, estoque_atual, observacao)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (produto_id, tipo_movimento, quantidade, estoque_atual, novo_estoque, observacao))
                
                conn.commit()
                return True
                
        except sqlite3.Error as e:
            print(f"Erro ao atualizar estoque: {e}")
            return False
    
    def listar_produtos(self) -> List[Tuple]:
        """Lista todos os produtos cadastrados"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, codigo, nome, preco, estoque, data_cadastro
                    FROM produtos 
                    ORDER BY nome
                ''')
                return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Erro ao listar produtos: {e}")
            return []
    
    def criar_venda(self) -> int:
        """Cria uma nova venda e retorna o ID"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO vendas (total, status)
                    VALUES (0, 'pendente')
                ''')
                conn.commit()
                return cursor.lastrowid
        except sqlite3.Error as e:
            print(f"Erro ao criar venda: {e}")
            return -1
    
    def adicionar_item_venda(self, venda_id: int, produto_id: int, codigo: str, 
                            nome: str, quantidade: int, preco_unitario: float) -> bool:
        """Adiciona um item à venda e atualiza o total"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("PRAGMA foreign_keys = ON")
                
                # Iniciar transação
                cursor = conn.cursor()
                
                # Verificar se produto ainda existe e tem estoque suficiente
                cursor.execute("SELECT estoque FROM produtos WHERE id = ?", (produto_id,))
                resultado = cursor.fetchone()
                if not resultado:
                    return False  # Produto não encontrado
                
                estoque_atual = resultado[0]
                if estoque_atual < quantidade:
                    return False  # Estoque insuficiente
                
                # Calcular subtotal
                subtotal = quantidade * preco_unitario
                
                # Inserir item da venda
                cursor.execute("""
                    INSERT INTO itens_venda (venda_id, produto_id, codigo_produto, nome_produto, quantidade, preco_unitario, subtotal)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (venda_id, produto_id, codigo, nome, quantidade, preco_unitario, subtotal))
                
                # Calcular e atualizar total da venda
                cursor.execute("""
                    UPDATE vendas 
                    SET total = (
                        SELECT COALESCE(SUM(quantidade * preco_unitario), 0)
                        FROM itens_venda 
                        WHERE venda_id = ?
                    )
                    WHERE id = ?
                """, (venda_id, venda_id))
                
                # Atualizar estoque na mesma transação
                novo_estoque = estoque_atual - quantidade
                cursor.execute('''
                    UPDATE produtos 
                    SET estoque = ? 
                    WHERE id = ?
                ''', (novo_estoque, produto_id))
                
                # Registrar no histórico de estoque
                cursor.execute('''
                    INSERT INTO historico_estoque 
                    (produto_id, tipo_movimento, quantidade, estoque_anterior, estoque_atual, observacao)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (produto_id, 'venda', -quantidade, estoque_atual, novo_estoque, f'Venda #{venda_id}'))
                
                # Commit de toda a transação
                conn.commit()
                return True
                
        except sqlite3.Error as e:
            print(f"Erro ao adicionar item à venda: {e}")
            return False
    
    def finalizar_venda(self, venda_id: int) -> bool:
        """Finaliza uma venda alterando o status"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE vendas 
                    SET status = 'finalizada' 
                    WHERE id = ?
                ''', (venda_id,))
                conn.commit()
                return True
        except sqlite3.Error as e:
            print(f"Erro ao finalizar venda: {e}")
            return False
    
    def obter_itens_venda(self, venda_id: int) -> List[Tuple]:
        """Obtém todos os itens de uma venda"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT codigo_produto, nome_produto, quantidade, preco_unitario, subtotal
                    FROM itens_venda 
                    WHERE venda_id = ?
                    ORDER BY id
                ''', (venda_id,))
                return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Erro ao obter itens da venda: {e}")
            return []
    
    def obter_total_venda(self, venda_id: int) -> float:
        """Obtém o total de uma venda"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT total FROM vendas WHERE id = ?", (venda_id,))
                resultado = cursor.fetchone()
                return resultado[0] if resultado else 0.0
        except sqlite3.Error as e:
            print(f"Erro ao obter total da venda: {e}")
            return 0.0
    
    def buscar_venda_por_id(self, venda_id: int) -> Optional[Tuple]:
        """Busca uma venda específica por ID"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT v.id, v.data_venda, v.total, v.status,
                           COUNT(i.id) as qtd_itens
                    FROM vendas v
                    LEFT JOIN itens_venda i ON v.id = i.venda_id
                    WHERE v.id = ?
                    GROUP BY v.id, v.data_venda, v.total, v.status
                ''', (venda_id,))
                
                resultado = cursor.fetchone()
                return resultado
                
        except sqlite3.Error as e:
            print(f"Erro ao buscar venda por ID: {e}")
            return None
    
    def buscar_vendas_por_periodo(self, data_inicial: datetime, data_final: datetime) -> List[Tuple]:
        """Busca vendas em um período específico"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Converter datas para timestamp SQLite
                data_inicial_str = data_inicial.strftime("%Y-%m-%d %H:%M:%S")
                data_final_str = data_final.strftime("%Y-%m-%d %H:%M:%S")
                
                cursor.execute('''
                    SELECT v.id, v.data_venda, v.total, v.status,
                           COUNT(i.id) as qtd_itens
                    FROM vendas v
                    LEFT JOIN itens_venda i ON v.id = i.venda_id
                    WHERE v.data_venda BETWEEN ? AND ?
                    GROUP BY v.id, v.data_venda, v.total, v.status
                    ORDER BY v.data_venda DESC
                ''', (data_inicial_str, data_final_str))
                
                return cursor.fetchall()
                
        except sqlite3.Error as e:
            print(f"Erro ao buscar vendas por período: {e}")
            return []
    
    def obter_resumo_vendas_periodo(self, data_inicial: datetime, data_final: datetime) -> Tuple[int, int, float]:
        """Obtém resumo das vendas em um período específico"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Converter datas para timestamp SQLite
                data_inicial_str = data_inicial.strftime("%Y-%m-%d %H:%M:%S")
                data_final_str = data_final.strftime("%Y-%m-%d %H:%M:%S")
                
                cursor.execute('''
                    SELECT COUNT(DISTINCT v.id) as total_vendas,
                           SUM(COALESCE(i.quantidade, 0)) as total_itens,
                           SUM(COALESCE(v.total, 0)) as valor_total
                    FROM vendas v
                    LEFT JOIN itens_venda i ON v.id = i.venda_id
                    WHERE v.data_venda BETWEEN ? AND ?
                ''', (data_inicial_str, data_final_str))
                
                resultado = cursor.fetchone()
                if resultado:
                    return resultado[0], resultado[1], resultado[2] or 0.0
                return 0, 0, 0.0
                
        except sqlite3.Error as e:
            print(f"Erro ao obter resumo de vendas: {e}")
            return 0, 0, 0.0
    
    def fazer_backup(self, backup_path: str = None) -> bool:
        """Faz backup do banco de dados"""
        if not backup_path:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = f"backup_loja_{timestamp}.db"
        
        try:
            import shutil
            shutil.copy2(self.db_path, backup_path)
            print(f"Backup criado com sucesso: {backup_path}")
            return True
        except Exception as e:
            print(f"Erro ao criar backup: {e}")
            return False
    
    def verificar_integridade(self) -> bool:
        """Verifica a integridade do banco de dados"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Verificar se há produtos com estoque negativo
                cursor.execute("SELECT COUNT(*) FROM produtos WHERE estoque < 0")
                estoque_negativo = cursor.fetchone()[0]
                
                # Verificar se há vendas sem itens
                cursor.execute("""
                    SELECT COUNT(*) FROM vendas v 
                    LEFT JOIN itens_venda i ON v.id = i.venda_id 
                    WHERE i.id IS NULL AND v.status = 'finalizada'
                """)
                vendas_sem_itens = cursor.fetchone()[0]
                
                # Verificar se há itens órfãos (sem venda)
                cursor.execute("""
                    SELECT COUNT(*) FROM itens_venda i 
                    LEFT JOIN vendas v ON i.venda_id = v.id 
                    WHERE v.id IS NULL
                """)
                itens_orfos = cursor.fetchone()[0]
                
                # Se há problemas, retornar False
                if estoque_negativo > 0 or vendas_sem_itens > 0 or itens_orfos > 0:
                    print(f"⚠️ Problemas de integridade encontrados:")
                    print(f"   - Produtos com estoque negativo: {estoque_negativo}")
                    print(f"   - Vendas finalizadas sem itens: {vendas_sem_itens}")
                    print(f"   - Itens órfãos: {itens_orfos}")
                    return False
                
                print("✅ Integridade do banco de dados verificada com sucesso!")
                return True
                
        except sqlite3.Error as e:
            print(f"Erro ao verificar integridade: {e}")
            return False
