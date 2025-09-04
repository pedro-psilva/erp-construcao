import customtkinter as ctk
from tkinter import messagebox, ttk
from typing import Optional
import sys
import os

# Adiciona o diretório pai ao path para importar os módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import DatabaseManager
from models import Produto
from utils import (
    validar_codigo_barras, validar_preco, validar_estoque, 
    validar_nome_produto, formatar_moeda, limpar_entrada_texto
)

class ProdutosView(ctk.CTkFrame):
    """Interface para cadastro e gerenciamento de produtos com design empresarial sóbrio"""
    
    def __init__(self, master, database: DatabaseManager, **kwargs):
        super().__init__(master, **kwargs)
        self.database = database
        self.setup_ui()
        self.carregar_produtos()
    
    def setup_ui(self):
        """Configura a interface do usuário com design empresarial sóbrio"""
        # Configuração do grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        # Título - Design empresarial sóbrio
        titulo = ctk.CTkLabel(
            self, 
            text="Cadastro de Produtos", 
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color=("#2c3e50", "#ecf0f1")
        )
        titulo.grid(row=0, column=0, columnspan=2, pady=(30, 40))
        
        # Frame do formulário - Design empresarial sóbrio
        form_frame = ctk.CTkFrame(
            self,
            fg_color=("#ffffff", "#34495e"),
            corner_radius=12,
            border_width=1,
            border_color=("#bdc3c7", "#2c3e50")
        )
        form_frame.grid(row=1, column=0, padx=25, pady=20, sticky="ew")
        form_frame.grid_columnconfigure(1, weight=1)
        
        # Título do formulário
        ctk.CTkLabel(
            form_frame, 
            text="Dados do Produto", 
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=("#2c3e50", "#ecf0f1")
        ).grid(row=0, column=0, columnspan=2, pady=(20, 25))
        
        # Campos do formulário - Design empresarial sóbrio
        # Campo de código de barras
        ctk.CTkLabel(
            form_frame, 
            text="Código de Barras:", 
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=("#34495e", "#ffffff")
        ).grid(row=0, column=0, padx=20, pady=15, sticky="w")
        
        self.codigo_entry = ctk.CTkEntry(
            form_frame, 
            placeholder_text="Digite o código de barras do produto",
            height=50,
            font=ctk.CTkFont(size=16),
            border_color=("#34495e", "#2c3e50"),
            border_width=2,
            fg_color=("#ffffff", "#34495e"),
            text_color=("#2c3e50", "#ecf0f1"),
            corner_radius=8
        )
        self.codigo_entry.grid(row=0, column=1, padx=20, pady=15, sticky="ew")
        
        # Campo de nome do produto
        ctk.CTkLabel(
            form_frame, 
            text="Nome do Produto:", 
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=("#34495e", "#ffffff")
        ).grid(row=1, column=0, padx=20, pady=15, sticky="w")
        
        self.nome_entry = ctk.CTkEntry(
            form_frame, 
            placeholder_text="Digite o nome completo do produto",
            height=50,
            font=ctk.CTkFont(size=16),
            border_color=("#34495e", "#2c3e50"),
            border_width=2,
            fg_color=("#ffffff", "#34495e"),
            text_color=("#2c3e50", "#ecf0f1"),
            corner_radius=8
        )
        self.nome_entry.grid(row=1, column=1, padx=20, pady=15, sticky="ew")
        
        # Campo de preço
        ctk.CTkLabel(
            form_frame, 
            text="Preço (R$):", 
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=("#34495e", "#ffffff")
        ).grid(row=2, column=0, padx=20, pady=15, sticky="w")
        
        self.preco_entry = ctk.CTkEntry(
            form_frame, 
            placeholder_text="0,00",
            height=50,
            font=ctk.CTkFont(size=16),
            border_color=("#34495e", "#2c3e50"),
            border_width=2,
            fg_color=("#ffffff", "#34495e"),
            text_color=("#2c3e50", "#ecf0f1"),
            corner_radius=8
        )
        self.preco_entry.grid(row=2, column=1, padx=20, pady=15, sticky="ew")
        
        # Campo de estoque
        ctk.CTkLabel(
            form_frame, 
            text="Estoque Inicial:", 
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=("#34495e", "#ffffff")
        ).grid(row=3, column=0, padx=20, pady=15, sticky="w")
        
        self.estoque_entry = ctk.CTkEntry(
            form_frame, 
            placeholder_text="0",
            height=50,
            font=ctk.CTkFont(size=16),
            border_color=("#34495e", "#2c3e50"),
            border_width=2,
            fg_color=("#ffffff", "#34495e"),
            text_color=("#2c3e50", "#ecf0f1"),
            corner_radius=8
        )
        self.estoque_entry.grid(row=3, column=1, padx=20, pady=15, sticky="ew")
        
        # Botões - Design empresarial sóbrio
        botoes_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        botoes_frame.grid(row=5, column=0, columnspan=2, pady=30)
        
        self.cadastrar_btn = ctk.CTkButton(
            botoes_frame, 
            text="Cadastrar Produto", 
            command=self.cadastrar_produto,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color=("#34495e", "#2c3e50"),  # Cinza escuro sóbrio
            hover_color=("#2c3e50", "#1a252f"),
            corner_radius=10
        )
        self.cadastrar_btn.pack(side="left", padx=15)
        
        self.limpar_btn = ctk.CTkButton(
            botoes_frame, 
            text="Limpar Campos", 
            command=self.limpar_campos,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color=("#7f8c8d", "#6c7b7d"),  # Cinza médio sóbrio
            hover_color=("#6c7b7d", "#5a6c7d"),
            corner_radius=10
        )
        self.limpar_btn.pack(side="left", padx=15)
        
        # Variável para controlar modo de edição
        self.modo_edicao = False
        self.produto_editando_id = None
        
        # Frame da lista de produtos - Design empresarial sóbrio
        lista_frame = ctk.CTkFrame(
            self,
            fg_color=("#ffffff", "#34495e"),
            corner_radius=12,
            border_width=1,
            border_color=("#bdc3c7", "#2c3e50")
        )
        lista_frame.grid(row=2, column=0, columnspan=2, padx=25, pady=20, sticky="nsew")
        lista_frame.grid_columnconfigure(0, weight=1)
        lista_frame.grid_rowconfigure(1, weight=1)
        
        # Título da lista
        ctk.CTkLabel(
            lista_frame, 
            text="Produtos Cadastrados", 
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=("#2c3e50", "#ecf0f1")
        ).grid(row=0, column=0, pady=(20, 20))
        
        # Treeview para lista de produtos - Estilo empresarial sóbrio
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background="#ffffff",
            foreground="#2c3e50",
            fieldbackground="#ffffff",
            rowheight=35,
            font=("Segoe UI", 11)
        )
        style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"))
        
        colunas = ("Código", "Nome", "Preço", "Estoque", "Data Cadastro")
        self.produtos_tree = ttk.Treeview(lista_frame, columns=colunas, show="headings", height=18)
        
        # Configurar colunas
        for col in colunas:
            self.produtos_tree.heading(col, text=col)
            self.produtos_tree.column(col, width=140, anchor="center")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(lista_frame, orient="vertical", command=self.produtos_tree.yview)
        self.produtos_tree.configure(yscrollcommand=scrollbar.set)
        
        # Posicionar treeview e scrollbar
        self.produtos_tree.grid(row=1, column=0, sticky="nsew", padx=(20, 0))
        scrollbar.grid(row=1, column=1, sticky="ns", padx=(0, 20))
        
        # Botões de ação - Design empresarial sóbrio
        acoes_frame = ctk.CTkFrame(lista_frame, fg_color="transparent")
        acoes_frame.grid(row=2, column=0, columnspan=2, pady=20)
        
        self.editar_btn = ctk.CTkButton(
            acoes_frame, 
            text="Editar Selecionado", 
            command=self.editar_produto,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=("#34495e", "#2c3e50"),  # Cinza escuro sóbrio
            hover_color=("#2c3e50", "#1a252f"),
            corner_radius=8
        )
        self.editar_btn.pack(side="left", padx=10)
        
        self.excluir_btn = ctk.CTkButton(
            acoes_frame, 
            text="Excluir Selecionado", 
            command=self.excluir_produto,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=("#7f8c8d", "#6c7b7d"),  # Cinza médio sóbrio
            hover_color=("#6c7b7d", "#5a6c7d"),
            corner_radius=8
        )
        self.excluir_btn.pack(side="left", padx=10)
        
        self.atualizar_btn = ctk.CTkButton(
            acoes_frame, 
            text="Atualizar Lista", 
            command=self.carregar_produtos,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=("#95a5a6", "#7f8c8d"),  # Cinza claro sóbrio
            hover_color=("#7f8c8d", "#6c7b7d"),
            corner_radius=8
        )
        self.atualizar_btn.pack(side="left", padx=10)
        
        # Bind para duplo clique na lista
        self.produtos_tree.bind("<Double-1>", self.on_double_click)
        
        # Bind para Enter nos campos
        self.codigo_entry.bind("<Return>", lambda e: self.cadastrar_produto())
        self.nome_entry.bind("<Return>", lambda e: self.cadastrar_produto())
        self.preco_entry.bind("<Return>", lambda e: self.cadastrar_produto())
        self.estoque_entry.bind("<Return>", lambda e: self.cadastrar_produto())
        
        # Efeitos de foco para melhor UX
        self.codigo_entry.bind("<FocusIn>", lambda e: self.codigo_entry.configure(border_color=("#2c3e50", "#1a252f")))
        self.codigo_entry.bind("<FocusOut>", lambda e: self.codigo_entry.configure(border_color=("#34495e", "#2c3e50")))
        self.nome_entry.bind("<FocusIn>", lambda e: self.nome_entry.configure(border_color=("#2c3e50", "#1a252f")))
        self.nome_entry.bind("<FocusOut>", lambda e: self.nome_entry.configure(border_color=("#34495e", "#2c3e50")))
        self.preco_entry.bind("<FocusIn>", lambda e: self.preco_entry.configure(border_color=("#2c3e50", "#1a252f")))
        self.preco_entry.bind("<FocusOut>", lambda e: self.preco_entry.configure(border_color=("#34495e", "#2c3e50")))
        self.estoque_entry.bind("<FocusIn>", lambda e: self.estoque_entry.configure(border_color=("#2c3e50", "#1a252f")))
        self.estoque_entry.bind("<FocusOut>", lambda e: self.estoque_entry.configure(border_color=("#34495e", "#2c3e50")))
        
        # Foco inicial no campo de código
        self.codigo_entry.focus()
    
    def cadastrar_produto(self):
        """Cadastra um novo produto no sistema"""
        # Obter valores dos campos
        codigo = limpar_entrada_texto(self.codigo_entry.get())
        nome = limpar_entrada_texto(self.nome_entry.get())
        preco_str = self.preco_entry.get()
        estoque_str = self.estoque_entry.get()
        
        # Validações
        if not validar_codigo_barras(codigo):
            messagebox.showerror("Erro", "❌ Código de barras inválido!")
            return
        
        if not validar_nome_produto(nome):
            messagebox.showerror("Erro", "❌ Nome do produto deve ter entre 2 e 100 caracteres!")
            return
        
        preco = validar_preco(preco_str)
        if preco is None:
            messagebox.showerror("Erro", "❌ Preço inválido!")
            return
        
        estoque = validar_estoque(estoque_str)
        if estoque is None:
            messagebox.showerror("Erro", "❌ Estoque inválido!")
            return
        
        # Tentar cadastrar
        if self.database.cadastrar_produto(codigo, nome, preco, estoque):
            messagebox.showinfo("Sucesso", "✅ Produto cadastrado com sucesso!")
            self.limpar_campos()
            self.carregar_produtos()
        else:
            messagebox.showerror("Erro", "❌ Erro ao cadastrar produto. Código já pode existir.")
    
    def limpar_campos(self):
        """Limpa todos os campos do formulário e cancela edição se estiver em modo de edição"""
        self.codigo_entry.delete(0, "end")
        self.nome_entry.delete(0, "end")
        self.preco_entry.delete(0, "end")
        self.estoque_entry.delete(0, "end")
        
        # Se estiver em modo de edição, cancelar edição
        if self.modo_edicao:
            self.cancelar_edicao()
        
        self.codigo_entry.focus()
    
    def cancelar_edicao(self):
        """Cancela a edição e volta ao modo de cadastro"""
        self.modo_edicao = False
        self.produto_editando_id = None
        
        # Restaurar botão original
        self.cadastrar_btn.configure(text="Cadastrar Produto", command=self.cadastrar_produto)
        
        # Restaurar botão de limpar
        self.limpar_btn.configure(text="Limpar Campos", command=self.limpar_campos)
        
        # Limpar seleção na lista
        self.produtos_tree.selection_remove(self.produtos_tree.selection())
        
        messagebox.showinfo("Info", "❌ Edição cancelada!")
    
    def carregar_produtos(self):
        """Carrega a lista de produtos do banco de dados"""
        # Limpar lista atual
        for item in self.produtos_tree.get_children():
            self.produtos_tree.delete(item)
        
        # Buscar produtos no banco
        produtos = self.database.listar_produtos()
        
        # Adicionar à lista
        for produto in produtos:
            id_produto, codigo, nome, preco, estoque, data_cadastro = produto
            
            # Formatar data
            if data_cadastro:
                data_str = data_cadastro.split()[0] if isinstance(data_cadastro, str) else data_cadastro.strftime("%d/%m/%Y")
            else:
                data_str = "N/A"
            
            # Formatar preço
            preco_str = formatar_moeda(preco)
            
            self.produtos_tree.insert("", "end", values=(codigo, nome, preco_str, estoque, data_str))
    
    def editar_produto(self):
        """Edita o produto selecionado na lista"""
        selecao = self.produtos_tree.selection()
        if not selecao:
            messagebox.showwarning("Aviso", "⚠️ Selecione um produto para editar!")
            return
        
        # Obter dados do produto selecionado
        item = self.produtos_tree.item(selecao[0])
        values = item['values']
        codigo_atual = values[0]
        
        # Buscar produto no banco
        produto = self.database.buscar_produto_por_codigo(codigo_atual)
        if not produto:
            messagebox.showerror("Erro", "❌ Produto não encontrado!")
            return
        
        id_produto, codigo, nome, preco, estoque = produto
        
        # Preencher campos com dados atuais
        self.codigo_entry.delete(0, "end")
        self.codigo_entry.insert(0, codigo)
        
        self.nome_entry.delete(0, "end")
        self.nome_entry.insert(0, nome)
        
        self.preco_entry.delete(0, "end")
        self.preco_entry.insert(0, str(preco))
        
        self.estoque_entry.delete(0, "end")
        self.estoque_entry.insert(0, str(estoque))
        
        # Entrar em modo de edição
        self.modo_edicao = True
        self.produto_editando_id = id_produto
        
        # Alterar botão para "Atualizar"
        self.cadastrar_btn.configure(text="Atualizar Produto", command=lambda: self.atualizar_produto(id_produto))
        
        # Alterar botão de limpar para "Cancelar"
        self.limpar_btn.configure(text="Cancelar", command=self.cancelar_edicao)
        
        messagebox.showinfo("Info", f"📝 Produto '{nome}' carregado para edição!\n\n💡 Clique em 'Cancelar' para cancelar a edição.")
    
    def excluir_produto(self):
        """Exclui o produto selecionado da lista"""
        selecao = self.produtos_tree.selection()
        if not selecao:
            messagebox.showwarning("Aviso", "⚠️ Selecione um produto para excluir!")
            return
        
        # Obter dados do produto selecionado
        item = self.produtos_tree.item(selecao[0])
        values = item['values']
        codigo = values[0]
        nome = values[1]
        
        # Confirmar exclusão
        if not messagebox.askyesno("Confirmar Exclusão", 
                                   f"🗑️ Deseja excluir o produto:\n\n{nome}\nCódigo: {codigo}\n\nEsta ação não pode ser desfeita!"):
            return
        
        # Buscar produto no banco
        produto = self.database.buscar_produto_por_codigo(codigo)
        if not produto:
            messagebox.showerror("Erro", "❌ Produto não encontrado!")
            return
        
        id_produto = produto[0]
        
        # Verificar se produto tem vendas
        try:
            import sqlite3
            with sqlite3.connect(self.database.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM itens_venda WHERE produto_id = ?", (id_produto,))
                vendas_count = cursor.fetchone()[0]
                
                if vendas_count > 0:
                    if not messagebox.askyesno("Produto com Vendas", 
                                               f"⚠️ Este produto possui {vendas_count} vendas registradas.\n\nDeseja continuar com a exclusão?"):
                        return
                
                # Excluir produto
                cursor.execute("DELETE FROM produtos WHERE id = ?", (id_produto,))
                conn.commit()
                
                messagebox.showinfo("Sucesso", f"✅ Produto '{nome}' excluído com sucesso!")
                self.carregar_produtos()
                
        except Exception as e:
            messagebox.showerror("Erro", f"❌ Erro ao excluir produto: {e}")
    
    def atualizar_produto(self, produto_id):
        """Atualiza um produto existente"""
        # Obter valores
        codigo = limpar_entrada_texto(self.codigo_entry.get())
        nome = limpar_entrada_texto(self.nome_entry.get())
        preco_str = self.preco_entry.get()
        estoque_str = self.estoque_entry.get()
        
        # Validações
        if not validar_codigo_barras(codigo):
            messagebox.showerror("Erro", "❌ Código de barras inválido!")
            return
        
        if not validar_nome_produto(nome):
            messagebox.showerror("Erro", "❌ Nome do produto inválido!")
            return
        
        preco = validar_preco(preco_str)
        if preco is None:
            messagebox.showerror("Erro", "❌ Preço inválido!")
            return
        
        estoque = validar_estoque(estoque_str)
        if estoque is None:
            messagebox.showerror("Erro", "❌ Estoque inválido!")
            return
        
        # Atualizar no banco usando o método do DatabaseManager
        if self.database.atualizar_produto(produto_id, codigo, nome, preco, estoque):
            messagebox.showinfo("Sucesso", f"✅ Produto '{nome}' atualizado com sucesso!")
            
            # Sair do modo de edição
            self.modo_edicao = False
            self.produto_editando_id = None
            
            # Restaurar botão original
            self.cadastrar_btn.configure(text="Cadastrar Produto", command=self.cadastrar_produto)
            
            # Restaurar botão de limpar
            self.limpar_btn.configure(text="Limpar Campos", command=self.limpar_campos)
            
            self.limpar_campos()
            self.carregar_produtos()
        else:
            messagebox.showerror("Erro", "❌ Erro ao atualizar produto! Verifique se o código não está duplicado.")
    
    def on_double_click(self, event):
        """Evento de duplo clique na lista de produtos para editar"""
        self.editar_produto()
