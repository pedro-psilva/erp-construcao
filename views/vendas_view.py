import customtkinter as ctk
from tkinter import messagebox, ttk
from typing import Optional, List
import sys
import os

# Adiciona o diretório pai ao path para importar os módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import DatabaseManager
from models import Venda, ItemVenda
from utils import (
    validar_codigo_barras, validar_quantidade, formatar_moeda, 
    limpar_entrada_texto, obter_timestamp_formatado
)
from cupom_fiscal import CupomFiscal

class VendasView(ctk.CTkFrame):
    """Interface para realização de vendas com design empresarial sóbrio"""
    
    def __init__(self, master, database: DatabaseManager, produtos_view_callback=None, **kwargs):
        super().__init__(master, **kwargs)
        self.database = database
        self.produtos_view_callback = produtos_view_callback  # Callback para atualizar lista de produtos
        self.venda_atual = None
        self.produtos_sugeridos = []
        self.cupom_fiscal = CupomFiscal(database)  # Instância do gerador de cupom fiscal
        self.setup_ui()
        self.nova_venda()
    
    def setup_ui(self):
        """Configura a interface do usuário com design empresarial sóbrio"""
        # Configuração do grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        # Título - Design empresarial sóbrio
        titulo = ctk.CTkLabel(
            self, 
            text="Sistema de Vendas", 
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color=("#2c3e50", "#ecf0f1")
        )
        titulo.grid(row=0, column=0, columnspan=2, pady=(30, 40))
        
        # Frame superior - Informações da venda
        info_frame = ctk.CTkFrame(
            self,
            fg_color=("#ffffff", "#34495e"),
            corner_radius=12,
            border_width=1,
            border_color=("#bdc3c7", "#2c3e50")
        )
        info_frame.grid(row=1, column=0, columnspan=2, padx=25, pady=20, sticky="ew")
        info_frame.grid_columnconfigure(1, weight=1)
        
        # Número da venda
        ctk.CTkLabel(
            info_frame, 
            text="Venda #:", 
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=("#34495e", "#ffffff")
        ).grid(row=0, column=0, padx=20, pady=10, sticky="w")
        
        self.venda_numero_label = ctk.CTkLabel(
            info_frame, 
            text="N/A", 
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=("#3498db", "#2980b9")
        )
        self.venda_numero_label.grid(row=0, column=1, padx=20, pady=10, sticky="w")
        
        # Data/Hora
        ctk.CTkLabel(
            info_frame, 
            text="Data/Hora:", 
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=("#34495e", "#ffffff")
        ).grid(row=1, column=0, padx=20, pady=10, sticky="w")
        
        self.data_hora_label = ctk.CTkLabel(
            info_frame, 
            text="N/A", 
            font=ctk.CTkFont(size=15),
            text_color=("#7f8c8d", "#95a5a6")
        )
        self.data_hora_label.grid(row=1, column=1, padx=20, pady=10, sticky="w")
        
        # Frame de entrada de produtos
        entrada_frame = ctk.CTkFrame(
            self,
            fg_color=("#ffffff", "#34495e"),
            corner_radius=12,
            border_width=1,
            border_color=("#bdc3c7", "#2c3e50")
        )
        entrada_frame.grid(row=2, column=0, padx=25, pady=20, sticky="nsew")
        entrada_frame.grid_columnconfigure(1, weight=1)
        
        # Título da entrada
        ctk.CTkLabel(
            entrada_frame, 
            text="Leitura de Produtos", 
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=("#2c3e50", "#ecf0f1")
        ).grid(row=0, column=0, columnspan=3, pady=(20, 30))
        
        # Campo de pesquisa por nome
        ctk.CTkLabel(
            entrada_frame, 
            text="Pesquisar por Nome:", 
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=("#34495e", "#ffffff")
        ).grid(row=1, column=0, padx=20, pady=10, sticky="w")
        
        self.pesquisa_entry = ctk.CTkEntry(
            entrada_frame, 
            placeholder_text="Digite o nome do produto para pesquisar",
            height=50,
            font=ctk.CTkFont(size=16),
            border_color=("#34495e", "#2c3e50"),
            border_width=2,
            fg_color=("#ffffff", "#34495e"),
            text_color=("#2c3e50", "#ecf0f1"),
            corner_radius=8
        )
        self.pesquisa_entry.grid(row=1, column=1, padx=20, pady=10, sticky="ew")
        self.pesquisa_entry.bind("<KeyRelease>", self.pesquisar_produtos)
        
        # Botão de pesquisa
        self.pesquisar_btn = ctk.CTkButton(
            entrada_frame, 
            text="🔍", 
            command=self.pesquisar_produtos,
            height=45,
            width=55,
            font=ctk.CTkFont(size=18),
            fg_color=("#34495e", "#2c3e50"),  # Cinza escuro sóbrio
            hover_color=("#2c3e50", "#1a252f"),
            corner_radius=10
        )
        self.pesquisar_btn.grid(row=1, column=2, padx=(0, 20), pady=10)
        
        # Lista de produtos sugeridos
        self.sugestoes_frame = ctk.CTkFrame(entrada_frame, fg_color="transparent")
        self.sugestoes_frame.grid(row=2, column=0, columnspan=3, pady=(0, 20), sticky="ew")
        
        # Campo de código de barras (simula leitor)
        ctk.CTkLabel(
            entrada_frame, 
            text="Código do Produto:", 
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=("#34495e", "#ffffff")
        ).grid(row=3, column=0, padx=20, pady=10, sticky="w")
        
        self.codigo_entry = ctk.CTkEntry(
            entrada_frame, 
            placeholder_text="Passe o código de barras ou digite manualmente",
            height=50,
            font=ctk.CTkFont(size=16),
            border_color=("#34495e", "#2c3e50"),
            border_width=2,
            fg_color=("#ffffff", "#34495e"),
            text_color=("#2c3e50", "#ecf0f1"),
            corner_radius=8
        )
        self.codigo_entry.grid(row=3, column=1, padx=20, pady=10, sticky="ew")
        self.codigo_entry.bind("<KeyRelease>", self.sugerir_codigos)
        
        # Campo de quantidade
        ctk.CTkLabel(
            entrada_frame, 
            text="Quantidade:", 
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=("#34495e", "#ffffff")
        ).grid(row=4, column=0, padx=20, pady=10, sticky="w")
        
        self.quantidade_entry = ctk.CTkEntry(
            entrada_frame, 
            placeholder_text="1",
            height=50,
            font=ctk.CTkFont(size=16),
            border_color=("#34495e", "#2c3e50"),
            border_width=2,
            fg_color=("#ffffff", "#34495e"),
            text_color=("#2c3e50", "#ecf0f1"),
            corner_radius=8
        )
        self.quantidade_entry.grid(row=4, column=1, padx=20, pady=10, sticky="ew")
        self.quantidade_entry.insert(0, "1")
        
        # Botão adicionar - Design empresarial sóbrio
        self.adicionar_btn = ctk.CTkButton(
            entrada_frame, 
            text="Adicionar Produto", 
            command=self.adicionar_produto,
            height=45,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color=("#34495e", "#2c3e50"),  # Cinza escuro sóbrio
            hover_color=("#2c3e50", "#1a252f"),
            corner_radius=10
        )
        self.adicionar_btn.grid(row=4, column=2, padx=20, pady=10)
        
        # Informações do produto
        self.produto_info_label = ctk.CTkLabel(
            entrada_frame, 
            text="", 
            font=ctk.CTkFont(size=14),
            text_color=("#7f8c8d", "#95a5a6")
        )
        self.produto_info_label.grid(row=5, column=0, columnspan=3, pady=10)
        
        # Frame da lista de itens
        itens_frame = ctk.CTkFrame(
            self,
            fg_color=("#ffffff", "#34495e"),
            corner_radius=12,
            border_width=1,
            border_color=("#bdc3c7", "#2c3e50")
        )
        itens_frame.grid(row=2, column=1, padx=25, pady=20, sticky="nsew")
        itens_frame.grid_columnconfigure(0, weight=1)
        itens_frame.grid_rowconfigure(1, weight=1)
        
        # Título da lista
        ctk.CTkLabel(
            itens_frame, 
            text="Itens da Venda", 
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=("#2c3e50", "#ecf0f1")
        ).grid(row=0, column=0, pady=(20, 20))
        
        # Treeview para lista de itens - Estilo empresarial sóbrio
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
        
        colunas = ("Código", "Nome", "Qtd", "Preço Unit.", "Subtotal")
        self.itens_tree = ttk.Treeview(itens_frame, columns=colunas, show="headings", height=18)
        
        # Configurar colunas
        for col in colunas:
            self.itens_tree.heading(col, text=col)
            self.itens_tree.column(col, width=140, anchor="center")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(itens_frame, orient="vertical", command=self.itens_tree.yview)
        self.itens_tree.configure(yscrollcommand=scrollbar.set)
        
        # Posicionar treeview e scrollbar
        self.itens_tree.grid(row=1, column=0, sticky="nsew", padx=(20, 0))
        scrollbar.grid(row=1, column=1, sticky="ns", padx=(0, 20))
        
        # Frame de totais
        totais_frame = ctk.CTkFrame(
            itens_frame,
            fg_color=("#ecf0f1", "#2c3e50"),
            corner_radius=10
        )
        totais_frame.grid(row=2, column=0, columnspan=2, pady=20, sticky="ew", padx=20)
        
        # Total da venda
        ctk.CTkLabel(
            totais_frame, 
            text="Total da Venda:", 
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=("#2c3e50", "#ecf0f1")
        ).pack(side="left", padx=25, pady=20)
        
        self.total_label = ctk.CTkLabel(
            totais_frame, 
            text="R$ 0,00", 
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color=("#27ae60", "#229954")  # Verde para total
        )
        self.total_label.pack(side="left", padx=35, pady=20)
        
        # Frame de botões de ação
        acoes_frame = ctk.CTkFrame(self, fg_color="transparent")
        acoes_frame.grid(row=3, column=0, columnspan=2, pady=30)
        
        # Botões com design empresarial sóbrio
        self.nova_venda_btn = ctk.CTkButton(
            acoes_frame, 
            text="Nova Venda", 
            command=self.nova_venda,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color=("#34495e", "#2c3e50"),  # Cinza escuro sóbrio
            hover_color=("#2c3e50", "#1a252f"),
            corner_radius=10
        )
        self.nova_venda_btn.pack(side="left", padx=15)
        
        self.finalizar_btn = ctk.CTkButton(
            acoes_frame, 
            text="Finalizar Venda", 
            command=self.finalizar_venda,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color=("#34495e", "#2c3e50"),  # Cinza escuro sóbrio
            hover_color=("#2c3e50", "#1a252f"),
            corner_radius=10
        )
        self.finalizar_btn.pack(side="left", padx=15)
        
        self.cancelar_btn = ctk.CTkButton(
            acoes_frame, 
            text="Cancelar Venda", 
            command=self.cancelar_venda,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color=("#7f8c8d", "#6c7b7d"),  # Cinza médio sóbrio
            hover_color=("#6c7b7d", "#5a6c7d"),
            corner_radius=10
        )
        self.cancelar_btn.pack(side="left", padx=15)
        
        self.limpar_lista_btn = ctk.CTkButton(
            acoes_frame, 
            text="Limpar Lista", 
            command=self.limpar_lista,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color=("#95a5a6", "#7f8c8d"),  # Cinza claro sóbrio
            hover_color=("#7f8c8d", "#6c7b7d"),
            corner_radius=10
        )
        self.limpar_lista_btn.pack(side="left", padx=15)
        
        # Botões de cupom fiscal
        self.cupom_btn = ctk.CTkButton(
            acoes_frame, 
            text="🧾 Cupom Fiscal", 
            command=self.gerar_cupom_fiscal,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color=("#27ae60", "#229954"),  # Verde para cupom fiscal
            hover_color=("#229954", "#1e8449"),
            corner_radius=10
        )
        self.cupom_btn.pack(side="left", padx=15)
        
        self.imprimir_btn = ctk.CTkButton(
            acoes_frame, 
            text="🖨️ Imprimir", 
            command=self.imprimir_cupom_fiscal,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color=("#3498db", "#2980b9"),  # Azul para impressão
            hover_color=("#2980b9", "#1f618d"),
            corner_radius=10
        )
        self.imprimir_btn.pack(side="left", padx=15)
        
        # Bind para Enter no campo de código
        self.codigo_entry.bind("<Return>", lambda e: self.adicionar_produto())
        self.quantidade_entry.bind("<Return>", lambda e: self.adicionar_produto())
        
        # Efeitos de foco para melhor UX
        self.codigo_entry.bind("<FocusIn>", lambda e: self.codigo_entry.configure(border_color=("#2c3e50", "#1a252f")))
        self.codigo_entry.bind("<FocusOut>", lambda e: self.codigo_entry.configure(border_color=("#34495e", "#2c3e50")))
        self.quantidade_entry.bind("<FocusIn>", lambda e: self.quantidade_entry.configure(border_color=("#2c3e50", "#1a252f")))
        self.quantidade_entry.bind("<FocusOut>", lambda e: self.quantidade_entry.configure(border_color=("#34495e", "#2c3e50")))
        self.pesquisa_entry.bind("<FocusIn>", lambda e: self.pesquisa_entry.configure(border_color=("#2c3e50", "#1a252f")))
        self.pesquisa_entry.bind("<FocusOut>", lambda e: self.pesquisa_entry.configure(border_color=("#34495e", "#2c3e50")))
        
        # Foco inicial no campo de código
        self.codigo_entry.focus()
    
    def pesquisar_produtos(self, event=None):
        """Pesquisa produtos por nome e mostra sugestões"""
        termo = limpar_entrada_texto(self.pesquisa_entry.get())
        
        # Limpar sugestões anteriores
        for widget in self.sugestoes_frame.winfo_children():
            widget.destroy()
        
        if len(termo) < 2:
            return
        
        # Buscar produtos no banco
        produtos = self.database.listar_produtos()
        resultados = []
        
        for produto in produtos:
            id_produto, codigo, nome, preco, estoque, data_cadastro = produto
            if termo.lower() in nome.lower():
                resultados.append((codigo, nome, preco, estoque))
        
        # Mostrar sugestões (máximo 5)
        if resultados:
            ctk.CTkLabel(
                self.sugestoes_frame,
                text="Produtos encontrados:",
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color=("#3498db", "#2980b9")
            ).pack(anchor="w", padx=20, pady=(0, 8))
            
            for i, (codigo, nome, preco, estoque) in enumerate(resultados[:5]):
                sugestao_frame = ctk.CTkFrame(
                    self.sugestoes_frame,
                    fg_color=("#ecf0f1", "#2c3e50"),
                    corner_radius=8
                )
                sugestao_frame.pack(fill="x", padx=20, pady=3)
                
                # Informações do produto
                info_text = f"{nome} - {formatar_moeda(preco)} - Estoque: {estoque}"
                ctk.CTkLabel(
                    sugestao_frame,
                    text=info_text,
                    font=ctk.CTkFont(size=13),
                    text_color=("#2c3e50", "#ecf0f1")
                ).pack(side="left", padx=15, pady=8)
                
                # Botão para selecionar
                ctk.CTkButton(
                    sugestao_frame,
                    text="Selecionar",
                    command=lambda c=codigo: self.selecionar_produto_pesquisa(c),
                    height=30,
                    font=ctk.CTkFont(size=12),
                    fg_color=("#34495e", "#2c3e50"),  # Cinza escuro sóbrio
                    hover_color=("#2c3e50", "#1a252f"),
                    corner_radius=6
                ).pack(side="right", padx=15, pady=8)
    
    def selecionar_produto_pesquisa(self, codigo):
        """Seleciona um produto da pesquisa e preenche o campo de código"""
        self.codigo_entry.delete(0, "end")
        self.codigo_entry.insert(0, codigo)
        self.codigo_entry.focus()
        
        # Limpar sugestões
        for widget in self.sugestoes_frame.winfo_children():
            widget.destroy()
        
        # Limpar campo de pesquisa
        self.pesquisa_entry.delete(0, "end")
    
    def sugerir_codigos(self, event=None):
        """Sugere códigos de produtos conforme o usuário digita"""
        codigo_digitado = limpar_entrada_texto(self.codigo_entry.get())
        
        if len(codigo_digitado) < 2:
            return
        
        # Buscar produtos no banco
        produtos = self.database.listar_produtos()
        sugestoes = []
        
        for produto in produtos:
            id_produto, codigo, nome, preco, estoque, data_cadastro = produto
            if codigo.startswith(codigo_digitado):
                sugestoes.append((codigo, nome, preco))
        
        # Mostrar sugestões de código
        if sugestoes:
            # Criar tooltip ou lista de sugestões
            self.mostrar_sugestoes_codigo(sugestoes)
    
    def mostrar_sugestoes_codigo(self, sugestoes):
        """Mostra sugestões de código de produtos"""
        # Implementar tooltip ou lista flutuante
        # Por enquanto, apenas mostrar no console
        if sugestoes:
            print("Sugestões de código:")
            for codigo, nome, preco in sugestoes[:3]:
                print(f"  {codigo} - {nome} - {formatar_moeda(preco)}")
    
    def nova_venda(self):
        """Inicia uma nova venda"""
        # Criar venda no banco
        venda_id = self.database.criar_venda()
        if venda_id == -1:
            messagebox.showerror("Erro", "❌ Erro ao criar nova venda!")
            return
        
        # Criar objeto venda
        self.venda_atual = Venda(id=venda_id, total=0.0, status="pendente", itens=[])
        
        # Atualizar interface
        self.venda_numero_label.configure(text=f"{venda_id:06d}")
        self.data_hora_label.configure(text=obter_timestamp_formatado())
        self.limpar_lista()
        self.codigo_entry.focus()
        
        print(f"🆕 Nova venda criada: #{venda_id}")
    
    def adicionar_produto(self):
        """Adiciona um produto à venda atual"""
        if not self.venda_atual:
            messagebox.showerror("Erro", "❌ Nenhuma venda ativa!")
            return
        
        # Obter valores
        codigo = limpar_entrada_texto(self.codigo_entry.get())
        quantidade_str = self.quantidade_entry.get()
        
        # Validações
        if not validar_codigo_barras(codigo):
            messagebox.showerror("Erro", "❌ Código de barras inválido!")
            return
        
        quantidade = validar_quantidade(quantidade_str)
        if quantidade is None:
            messagebox.showerror("Erro", "❌ Quantidade inválida!")
            return
        
        # Buscar produto no banco
        produto = self.database.buscar_produto_por_codigo(codigo)
        if not produto:
            messagebox.showerror("Erro", "❌ Produto não encontrado!")
            self.limpar_campos_produto()
            return
        
        id_produto, codigo_produto, nome, preco, estoque = produto
        
        # Verificar estoque
        if estoque < quantidade:
            messagebox.showerror("Erro", f"❌ Estoque insuficiente! Disponível: {estoque}")
            return
        
        # Criar item da venda
        item = ItemVenda.criar(codigo_produto, nome, quantidade, preco)
        
        # Adicionar à venda atual
        self.venda_atual.adicionar_item(item)
        
        # Adicionar ao banco
        if self.database.adicionar_item_venda(
            self.venda_atual.id, id_produto, codigo_produto, 
            nome, quantidade, preco
        ):
            # Atualizar interface
            self.adicionar_item_lista(item)
            self.atualizar_total()
            self.limpar_campos_produto()
            self.codigo_entry.focus()
            
            # Sincronizar objeto Venda com banco de dados
            self.sincronizar_venda_com_banco()
            
            # Mostrar confirmação
            self.produto_info_label.configure(
                text=f"✅ {nome} adicionado - Qtd: {quantidade} x {formatar_moeda(preco)}",
                text_color=("#27ae60", "#229954")
            )
            
            # Limpar mensagem após 3 segundos
            self.after(3000, lambda: self.produto_info_label.configure(text="", text_color=("#7f8c8d", "#95a5a6")))
        else:
            messagebox.showerror("Erro", "❌ Erro ao adicionar produto à venda!")
    
    def adicionar_item_lista(self, item: ItemVenda):
        """Adiciona um item à lista visual"""
        self.itens_tree.insert("", "end", values=(
            item.codigo,
            item.nome,
            item.quantidade,
            formatar_moeda(item.preco_unitario),
            formatar_moeda(item.subtotal)
        ))
    
    def atualizar_total(self):
        """Atualiza o total exibido na interface"""
        total = self.venda_atual.total if self.venda_atual else 0.0
        self.total_label.configure(text=formatar_moeda(total))
    
    def limpar_campos_produto(self):
        """Limpa os campos de entrada de produto"""
        self.codigo_entry.delete(0, "end")
        self.quantidade_entry.delete(0, "end")
        self.quantidade_entry.insert(0, "1")
        
        # Limpar sugestões
        for widget in self.sugestoes_frame.winfo_children():
            widget.destroy()
    
    def limpar_lista(self):
        """Limpa a lista de itens da venda"""
        for item in self.itens_tree.get_children():
            self.itens_tree.delete(item)
        
        if self.venda_atual:
            self.venda_atual.limpar_itens()
        
        self.atualizar_total()
        self.produto_info_label.configure(text="", text_color=("#7f8c8d", "#95a5a6"))
        
        # Limpar sugestões
        for widget in self.sugestoes_frame.winfo_children():
            widget.destroy()
    
    def finalizar_venda(self):
        """Finaliza a venda atual"""
        if not self.venda_atual or not self.venda_atual.itens:
            messagebox.showwarning("Aviso", "⚠️ Nenhum item na venda para finalizar!")
            return
        
        # Confirmar finalização
        if messagebox.askyesno("Confirmar", "✅ Deseja finalizar esta venda?"):
            if self.database.finalizar_venda(self.venda_atual.id):
                messagebox.showinfo("Sucesso", f"✅ Venda #{self.venda_atual.id} finalizada com sucesso!")
                
                # Mostrar resumo
                total = self.venda_atual.total
                qtd_itens = self.venda_atual.obter_quantidade_itens()
                
                resumo = f"""
Venda Finalizada com Sucesso!

Venda #{self.venda_atual.id:06d}
Data: {obter_timestamp_formatado()}
Total de Itens: {qtd_itens}
Total: {formatar_moeda(total)}

Obrigado pela compra!
                """
                
                messagebox.showinfo("Resumo da Venda", resumo)
                
                # Atualizar lista de produtos se callback disponível
                if self.produtos_view_callback:
                    self.produtos_view_callback()
                
                # Iniciar nova venda
                self.nova_venda()
            else:
                messagebox.showerror("Erro", "❌ Erro ao finalizar venda!")
    
    def cancelar_venda(self):
        """Cancela a venda atual"""
        if not self.venda_atual:
            return
        
        if messagebox.askyesno("Confirmar", "❌ Deseja cancelar esta venda?"):
            # Limpar lista
            self.limpar_lista()
            
            # Iniciar nova venda
            self.nova_venda()
            
            messagebox.showinfo("Info", "ℹ️ Venda cancelada. Nova venda iniciada.")
    
    def gerar_cupom_fiscal(self):
        """Gera cupom fiscal da venda atual"""
        if not self.venda_atual:
            messagebox.showwarning("Aviso", "⚠️ Nenhuma venda ativa para gerar cupom fiscal!")
            return
        
        if not self.venda_atual.itens:
            messagebox.showwarning("Aviso", "⚠️ Nenhum item na venda para gerar cupom fiscal!")
            return
        
        # Gerar cupom fiscal
        if self.cupom_fiscal.gerar_cupom_fiscal_dialog(self.venda_atual.id):
            messagebox.showinfo("Sucesso", "✅ Cupom fiscal gerado com sucesso!")
    
    def imprimir_cupom_fiscal(self):
        """Imprime cupom fiscal da venda atual"""
        if not self.venda_atual:
            messagebox.showwarning("Aviso", "⚠️ Nenhuma venda ativa para imprimir cupom fiscal!")
            return
        
        if not self.venda_atual.itens:
            messagebox.showwarning("Aviso", "⚠️ Nenhum item na venda para imprimir cupom fiscal!")
            return
        
        # Imprimir cupom fiscal
        if self.cupom_fiscal.imprimir_cupom_fiscal(self.venda_atual.id):
            messagebox.showinfo("Sucesso", "✅ Cupom fiscal enviado para impressão!")
    
    def sincronizar_venda_com_banco(self):
        """Sincroniza o objeto Venda com os dados do banco de dados"""
        if not self.venda_atual:
            return
        
        try:
            # Obter dados atualizados do banco
            venda_data = self.database.buscar_venda_por_id(self.venda_atual.id)
            if venda_data:
                venda_id, data_venda, total, status, qtd_itens = venda_data
                
                # Atualizar objeto Venda
                self.venda_atual.total = total
                self.venda_atual.status = status
                
                # Atualizar interface
                self.atualizar_total()
                
        except Exception as e:
            print(f"Erro ao sincronizar venda: {e}")
