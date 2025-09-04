"""
Serviço de dados iniciais para o ERP
Cria dados de exemplo e configuração inicial
"""

from datetime import datetime
from typing import List, Dict, Any

from infrastructure.database import database_manager
from infrastructure.logging import logger
from infrastructure.security import security_manager, Role, Permission


class SeedService:
    """Serviço para criar dados iniciais"""
    
    def __init__(self):
        self.db = database_manager
    
    def create_initial_data(self):
        """Cria todos os dados iniciais"""
        try:
            logger.info("Criando dados iniciais do sistema...")
            
            # Criar usuários padrão
            self.create_default_users()
            
            # Criar produtos de exemplo
            self.create_sample_products()
            
            # Criar configurações iniciais
            self.create_initial_settings()
            
            logger.info("Dados iniciais criados com sucesso")
            
        except Exception as e:
            logger.error(f"Erro ao criar dados iniciais: {e}")
            raise
    
    def create_default_users(self):
        """Cria usuários padrão do sistema"""
        try:
            # Verificar se já existem usuários
            existing_users = self.db.execute_query("SELECT COUNT(*) FROM usuarios")
            if existing_users[0][0] > 0:
                logger.info("Usuários já existem, pulando criação")
                return
            
            # Usuário administrador
            admin_user_id = security_manager.create_user(
                username="admin",
                email="admin@sistema.com",
                role=Role.ADMIN,
                permissions=set(Permission),
                password="admin123"
            )
            
            # Usuário operador
            cashier_user_id = security_manager.create_user(
                username="operador",
                email="operador@sistema.com", 
                role=Role.CASHIER,
                permissions={
                    Permission.PRODUCT_READ,
                    Permission.SALE_READ,
                    Permission.SALE_CREATE,
                    Permission.SALE_UPDATE,
                    Permission.SALE_FINALIZE,
                    Permission.REPORT_READ
                },
                password="operador123"
            )
            
            # Usuário visualizador
            viewer_user_id = security_manager.create_user(
                username="visualizador",
                email="visualizador@sistema.com",
                role=Role.VIEWER,
                permissions={
                    Permission.PRODUCT_READ,
                    Permission.SALE_READ,
                    Permission.REPORT_READ
                },
                password="visualizador123"
            )
            
            logger.info("Usuários padrão criados")
            
        except Exception as e:
            logger.error(f"Erro ao criar usuários: {e}")
            raise
    
    def create_sample_products(self):
        """Cria produtos de exemplo"""
        try:
            # Verificar se já existem produtos
            existing_products = self.db.execute_query("SELECT COUNT(*) FROM produtos")
            if existing_products[0][0] > 0:
                logger.info("Produtos já existem, pulando criação")
                return
            
            sample_products = [
                {
                    "codigo": "123456789",
                    "nome": "Cimento Portland CP-II-Z-32",
                    "preco": 25.90,
                    "estoque": 100,
                    "observacoes": "Saco de 50kg"
                },
                {
                    "codigo": "987654321", 
                    "nome": "Tijolo Cerâmico 9x19x19cm",
                    "preco": 0.85,
                    "estoque": 5000,
                    "observacoes": "Unidade"
                },
                {
                    "codigo": "456789123",
                    "nome": "Areia Média Lavada",
                    "preco": 45.00,
                    "estoque": 50,
                    "observacoes": "m³"
                },
                {
                    "codigo": "789123456",
                    "nome": "Brita 1 - 19mm",
                    "preco": 65.00,
                    "estoque": 30,
                    "observacoes": "m³"
                },
                {
                    "codigo": "321654987",
                    "nome": "Ferro CA-50 6mm",
                    "preco": 15.50,
                    "estoque": 200,
                    "observacoes": "Barra de 12m"
                },
                {
                    "codigo": "654987321",
                    "nome": "Argamassa AC-III",
                    "preco": 18.90,
                    "estoque": 80,
                    "observacoes": "Saco de 40kg"
                },
                {
                    "codigo": "147258369",
                    "nome": "Tinta Acrílica Branca",
                    "preco": 89.90,
                    "estoque": 25,
                    "observacoes": "Galão 18L"
                },
                {
                    "codigo": "369258147",
                    "nome": "Telha Cerâmica",
                    "preco": 2.50,
                    "estoque": 1000,
                    "observacoes": "Unidade"
                },
                {
                    "codigo": "258147369",
                    "nome": "Cabo Elétrico 2.5mm²",
                    "preco": 3.20,
                    "estoque": 500,
                    "observacoes": "Metro"
                },
                {
                    "codigo": "741852963",
                    "nome": "Tubo PVC 50mm",
                    "preco": 12.80,
                    "estoque": 150,
                    "observacoes": "Barra de 3m"
                }
            ]
            
            for product in sample_products:
                self.db.execute_insert('''
                    INSERT INTO produtos (codigo, nome, preco, estoque, observacoes)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    product["codigo"],
                    product["nome"], 
                    product["preco"],
                    product["estoque"],
                    product["observacoes"]
                ))
            
            logger.info(f"{len(sample_products)} produtos de exemplo criados")
            
        except Exception as e:
            logger.error(f"Erro ao criar produtos: {e}")
            raise
    
    def create_initial_settings(self):
        """Cria configurações iniciais do sistema"""
        try:
            # Configurações podem ser armazenadas em uma tabela específica
            # Por enquanto, apenas log
            logger.info("Configurações iniciais aplicadas")
            
        except Exception as e:
            logger.error(f"Erro ao criar configurações: {e}")
            raise
    
    def create_sample_sales(self):
        """Cria vendas de exemplo para demonstração"""
        try:
            # Verificar se já existem vendas
            existing_sales = self.db.execute_query("SELECT COUNT(*) FROM vendas")
            if existing_sales[0][0] > 0:
                logger.info("Vendas já existem, pulando criação")
                return
            
            # Criar algumas vendas de exemplo
            sample_sales = [
                {
                    "numero_venda": "V000001",
                    "total": 150.75,
                    "status": "finalizada",
                    "usuario_id": "operador",
                    "observacoes": "Venda de exemplo 1"
                },
                {
                    "numero_venda": "V000002", 
                    "total": 89.50,
                    "status": "finalizada",
                    "usuario_id": "operador",
                    "observacoes": "Venda de exemplo 2"
                }
            ]
            
            for sale in sample_sales:
                venda_id = self.db.execute_insert('''
                    INSERT INTO vendas (numero_venda, total, status, usuario_id, observacoes, data_finalizacao)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    sale["numero_venda"],
                    sale["total"],
                    sale["status"],
                    sale["usuario_id"],
                    sale["observacoes"],
                    datetime.now()
                ))
                
                # Adicionar alguns itens às vendas
                if sale["numero_venda"] == "V000001":
                    # Venda 1: Cimento + Tijolos
                    self.db.execute_insert('''
                        INSERT INTO itens_venda (venda_id, produto_id, codigo_produto, nome_produto, 
                                               quantidade, preco_unitario, subtotal)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (venda_id, 1, "123456789", "Cimento Portland CP-II-Z-32", 2, 25.90, 51.80))
                    
                    self.db.execute_insert('''
                        INSERT INTO itens_venda (venda_id, produto_id, codigo_produto, nome_produto,
                                               quantidade, preco_unitario, subtotal)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (venda_id, 2, "987654321", "Tijolo Cerâmico 9x19x19cm", 100, 0.85, 85.00))
                
                elif sale["numero_venda"] == "V000002":
                    # Venda 2: Areia + Brita
                    self.db.execute_insert('''
                        INSERT INTO itens_venda (venda_id, produto_id, codigo_produto, nome_produto,
                                               quantidade, preco_unitario, subtotal)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (venda_id, 3, "456789123", "Areia Média Lavada", 1, 45.00, 45.00))
                    
                    self.db.execute_insert('''
                        INSERT INTO itens_venda (venda_id, produto_id, codigo_produto, nome_produto,
                                               quantidade, preco_unitario, subtotal)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (venda_id, 4, "789123456", "Brita 1 - 19mm", 1, 65.00, 65.00))
            
            logger.info(f"{len(sample_sales)} vendas de exemplo criadas")
            
        except Exception as e:
            logger.error(f"Erro ao criar vendas: {e}")
            raise
    
    def reset_database(self):
        """Reseta banco de dados (CUIDADO: Remove todos os dados)"""
        try:
            logger.warning("Resetando banco de dados...")
            
            # Remover todas as tabelas
            tables = ['audit_log', 'historico_estoque', 'itens_venda', 'vendas', 'produtos', 'usuarios', 'migrations']
            
            for table in tables:
                try:
                    self.db.execute_update(f"DROP TABLE IF EXISTS {table}")
                except:
                    pass
            
            # Recriar estrutura
            self.db._apply_migrations()
            
            # Recriar dados iniciais
            self.create_initial_data()
            
            logger.info("Banco de dados resetado com sucesso")
            
        except Exception as e:
            logger.error(f"Erro ao resetar banco: {e}")
            raise


# Instância global do serviço de seed
seed_service = SeedService()
