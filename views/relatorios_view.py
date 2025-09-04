import customtkinter as ctk
from tkinter import messagebox, ttk, filedialog
from typing import Optional, List
import sys
import os
from datetime import datetime, timedelta
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# Adiciona o diretório pai ao path para importar os módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import DatabaseManager
from utils import formatar_moeda, obter_timestamp_formatado

class RelatoriosView(ctk.CTkFrame):
    """Interface para relatórios de vendas com design empresarial sóbrio"""
    
    def __init__(self, master, database: DatabaseManager, **kwargs):
        super().__init__(master, **kwargs)
        self.database = database
        self.setup_ui()
        self.carregar_relatorios()
    
    def setup_ui(self):
        """Configura a interface do usuário com design empresarial sóbrio"""
        # Configuração do grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        # Título - Design empresarial sóbrio
        titulo = ctk.CTkLabel(
            self, 
            text="Relatórios de Vendas", 
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color=("#2c3e50", "#ecf0f1")
        )
        titulo.grid(row=0, column=0, columnspan=2, pady=(30, 40))
        
        # Frame de filtros - Design empresarial sóbrio
        filtros_frame = ctk.CTkFrame(
            self,
            fg_color=("#ffffff", "#34495e"),
            corner_radius=12,
            border_width=1,
            border_color=("#bdc3c7", "#2c3e50")
        )
        filtros_frame.grid(row=1, column=0, columnspan=2, padx=25, pady=20, sticky="ew")
        filtros_frame.grid_columnconfigure(1, weight=1)
        
        # Título dos filtros
        ctk.CTkLabel(
            filtros_frame, 
            text="Filtros de Relatório", 
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=("#2c3e50", "#ecf0f1")
        ).grid(row=0, column=0, columnspan=3, pady=(20, 25))
        
        # Filtro de período
        ctk.CTkLabel(
            filtros_frame, 
            text="Período:", 
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=("#34495e", "#ffffff")
        ).grid(row=1, column=0, padx=20, pady=10, sticky="w")
        
        # Combobox para período
        self.periodo_var = ctk.StringVar(value="hoje")
        self.periodo_combo = ctk.CTkComboBox(
            filtros_frame,
            values=["hoje", "ontem", "última_semana", "último_mês", "personalizado"],
            variable=self.periodo_var,
            command=self.on_periodo_change,
            height=50,
            font=ctk.CTkFont(size=16),
            border_color=("#34495e", "#2c3e50"),
            border_width=2,
            fg_color=("#ffffff", "#34495e"),
            text_color=("#2c3e50", "#ecf0f1"),
            corner_radius=8,
            button_color=("#34495e", "#2c3e50"),
            button_hover_color=("#2c3e50", "#1a252f")
        )
        self.periodo_combo.grid(row=1, column=1, padx=20, pady=10, sticky="ew")
        
        # Botão de gerar relatório
        self.gerar_btn = ctk.CTkButton(
            filtros_frame, 
            text="Gerar Relatório", 
            command=self.gerar_relatorio,
            height=45,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color=("#34495e", "#2c3e50"),  # Cinza escuro sóbrio
            hover_color=("#2c3e50", "#1a252f"),
            corner_radius=10
        )
        self.gerar_btn.grid(row=1, column=2, padx=20, pady=10)
        
        # Filtros de data personalizada (inicialmente ocultos)
        self.datas_frame = ctk.CTkFrame(filtros_frame, fg_color="transparent")
        self.datas_frame.grid(row=2, column=0, columnspan=3, pady=20, sticky="ew")
        
        # Data inicial
        ctk.CTkLabel(
            self.datas_frame, 
            text="Data Inicial:", 
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=("#34495e", "#ffffff")
        ).grid(row=0, column=0, padx=20, pady=10, sticky="w")
        
        self.data_inicial_entry = ctk.CTkEntry(
            self.datas_frame, 
            placeholder_text="DD/MM/AAAA",
            height=50,
            font=ctk.CTkFont(size=16),
            border_color=("#34495e", "#2c3e50"),
            border_width=2,
            fg_color=("#ffffff", "#34495e"),
            text_color=("#2c3e50", "#ecf0f1"),
            corner_radius=8
        )
        self.data_inicial_entry.grid(row=0, column=1, padx=20, pady=10, sticky="ew")
        
        # Data final
        ctk.CTkLabel(
            self.datas_frame, 
            text="Data Final:", 
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=("#34495e", "#ffffff")
        ).grid(row=0, column=2, padx=20, pady=10, sticky="w")
        
        self.data_final_entry = ctk.CTkEntry(
            self.datas_frame, 
            placeholder_text="DD/MM/AAAA",
            height=50,
            font=ctk.CTkFont(size=16),
            border_color=("#34495e", "#2c3e50"),
            border_width=2,
            fg_color=("#ffffff", "#34495e"),
            text_color=("#2c3e50", "#ecf0f1"),
            corner_radius=8
        )
        self.data_final_entry.grid(row=0, column=3, padx=20, pady=10, sticky="ew")
        
        # Ocultar frame de datas inicialmente
        self.datas_frame.grid_remove()
        
        # Frame dos relatórios - Design empresarial sóbrio
        relatorios_frame = ctk.CTkFrame(
            self,
            fg_color=("#ffffff", "#34495e"),
            corner_radius=12,
            border_width=1,
            border_color=("#bdc3c7", "#2c3e50")
        )
        relatorios_frame.grid(row=2, column=0, columnspan=2, padx=25, pady=20, sticky="nsew")
        relatorios_frame.grid_columnconfigure(0, weight=1)
        relatorios_frame.grid_rowconfigure(1, weight=1)
        
        # Título dos relatórios
        ctk.CTkLabel(
            relatorios_frame, 
            text="Resultados do Relatório", 
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=("#2c3e50", "#ecf0f1")
        ).grid(row=0, column=0, pady=(20, 20))
        
        # Treeview para relatórios - Estilo empresarial sóbrio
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
        
        colunas = ("Venda #", "Data", "Itens", "Total", "Status")
        self.relatorios_tree = ttk.Treeview(relatorios_frame, columns=colunas, show="headings", height=18)
        
        # Configurar colunas
        for col in colunas:
            self.relatorios_tree.heading(col, text=col)
            self.relatorios_tree.column(col, width=140, anchor="center")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(relatorios_frame, orient="vertical", command=self.relatorios_tree.yview)
        self.relatorios_tree.configure(yscrollcommand=scrollbar.set)
        
        # Posicionar treeview e scrollbar
        self.relatorios_tree.grid(row=1, column=0, sticky="nsew", padx=(20, 0))
        scrollbar.grid(row=1, column=1, sticky="ns", padx=(0, 20))
        
        # Frame de resumo - Design empresarial sóbrio
        resumo_frame = ctk.CTkFrame(
            relatorios_frame,
            fg_color=("#ecf0f1", "#2c3e50"),
            corner_radius=10
        )
        resumo_frame.grid(row=2, column=0, columnspan=2, pady=20, sticky="ew", padx=20)
        
        # Resumo do relatório
        self.resumo_label = ctk.CTkLabel(
            resumo_frame, 
            text="Nenhum relatório gerado", 
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=("#7f8c8d", "#95a5a6")
        )
        self.resumo_label.pack(pady=20)
        
        # Frame de botões de ação
        acoes_frame = ctk.CTkFrame(self, fg_color="transparent")
        acoes_frame.grid(row=3, column=0, columnspan=2, pady=30)
        
        # Botões com design empresarial sóbrio
        self.exportar_btn = ctk.CTkButton(
            acoes_frame, 
            text="📊 Exportar Relatório", 
            command=self.exportar_relatorio,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color=("#34495e", "#2c3e50"),  # Cinza escuro sóbrio
            hover_color=("#2c3e50", "#1a252f"),
            corner_radius=10
        )
        self.exportar_btn.pack(side="left", padx=15)
        
        self.limpar_btn = ctk.CTkButton(
            acoes_frame, 
            text="🗑️ Limpar Relatório", 
            command=self.limpar_relatorio,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color=("#7f8c8d", "#6c7b7d"),  # Cinza médio sóbrio
            hover_color=("#6c7b7d", "#5a6c7d"),
            corner_radius=10
        )
        self.limpar_btn.pack(side="left", padx=15)
        
        # Efeitos de foco para melhor UX
        self.data_inicial_entry.bind("<FocusIn>", lambda e: self.data_inicial_entry.configure(border_color=("#2c3e50", "#1a252f")))
        self.data_inicial_entry.bind("<FocusOut>", lambda e: self.data_inicial_entry.configure(border_color=("#34495e", "#2c3e50")))
        self.data_final_entry.bind("<FocusIn>", lambda e: self.data_final_entry.configure(border_color=("#2c3e50", "#1a252f")))
        self.data_final_entry.bind("<FocusOut>", lambda e: self.data_final_entry.configure(border_color=("#34495e", "#2c3e50")))
        
        # Bind para duplo clique na lista
        self.relatorios_tree.bind("<Double-1>", self.on_double_click)
        
        # Variáveis para armazenar dados do relatório
        self.vendas_atuais = []
        self.periodo_atual = None
    
    def on_periodo_change(self, value):
        """Manipula mudança no período selecionado"""
        if value == "personalizado":
            self.datas_frame.grid()
            # Definir datas padrão (últimos 30 dias)
            data_final = datetime.now()
            data_inicial = data_final - timedelta(days=30)
            
            self.data_inicial_entry.delete(0, "end")
            self.data_inicial_entry.insert(0, data_inicial.strftime("%d/%m/%Y"))
            
            self.data_final_entry.delete(0, "end")
            self.data_final_entry.insert(0, data_final.strftime("%d/%m/%Y"))
        else:
            self.datas_frame.grid_remove()
    
    def gerar_relatorio(self):
        """Gera o relatório baseado nos filtros selecionados"""
        periodo = self.periodo_var.get()
        
        try:
            if periodo == "personalizado":
                # Validar datas personalizadas
                data_inicial_str = self.data_inicial_entry.get()
                data_final_str = self.data_final_entry.get()
                
                if not data_inicial_str or not data_final_str:
                    messagebox.showerror("Erro", "❌ Preencha as datas inicial e final!")
                    return
                
                # Converter datas (implementar validação mais robusta)
                try:
                    data_inicial = datetime.strptime(data_inicial_str, "%d/%m/%Y")
                    data_final = datetime.strptime(data_final_str, "%d/%m/%Y")
                    
                    # Validar se data final é maior que inicial
                    if data_final < data_inicial:
                        messagebox.showerror("Erro", "❌ A data final deve ser maior que a data inicial!")
                        return
                    
                    # Validar se não é muito antiga (máximo 5 anos atrás)
                    data_limite = datetime.now() - timedelta(days=365*5)
                    if data_inicial < data_limite:
                        messagebox.showerror("Erro", "❌ A data inicial não pode ser muito antiga (máximo 5 anos atrás)!")
                        return
                    
                    # Validar se não é futura
                    if data_final > datetime.now():
                        messagebox.showerror("Erro", "❌ A data final não pode ser futura!")
                        return
                        
                except ValueError:
                    messagebox.showerror("Erro", "❌ Formato de data inválido! Use DD/MM/AAAA")
                    return
            else:
                # Calcular datas baseadas no período
                agora = datetime.now()
                
                if periodo == "hoje":
                    data_inicial = agora.replace(hour=0, minute=0, second=0, microsecond=0)
                    data_final = agora.replace(hour=23, minute=59, second=59, microsecond=999999)
                elif periodo == "ontem":
                    ontem = agora - timedelta(days=1)
                    data_inicial = ontem.replace(hour=0, minute=0, second=0, microsecond=0)
                    data_final = ontem.replace(hour=23, minute=59, second=59, microsecond=999999)
                elif periodo == "última_semana":
                    data_inicial = (agora - timedelta(days=7)).replace(hour=0, minute=0, second=0, microsecond=0)
                    data_final = agora.replace(hour=23, minute=59, second=59, microsecond=999999)
                elif periodo == "último_mês":
                    data_inicial = (agora - timedelta(days=30)).replace(hour=0, minute=0, second=0, microsecond=0)
                    data_final = agora.replace(hour=23, minute=59, second=59, microsecond=999999)
            
            # Gerar relatório (implementar busca no banco)
            self.carregar_relatorio_periodo(data_inicial, data_final)
            
        except Exception as e:
            messagebox.showerror("Erro", f"❌ Erro ao gerar relatório: {e}")
    
    def carregar_relatorio_periodo(self, data_inicial: datetime, data_final: datetime):
        """Carrega relatório para um período específico"""
        try:
            # Buscar vendas reais no banco de dados
            vendas = self.database.buscar_vendas_por_periodo(data_inicial, data_final)
            
            # Armazenar dados para exportação
            self.vendas_atuais = vendas
            self.periodo_atual = (data_inicial, data_final)
            
            # Limpar lista atual
            for item in self.relatorios_tree.get_children():
                self.relatorios_tree.delete(item)
            
            if not vendas:
                self.resumo_label.configure(
                    text=f"Período: {data_inicial.strftime('%d/%m/%Y')} a {data_final.strftime('%d/%m/%Y')}\nNenhuma venda encontrada neste período",
                    text_color=("#7f8c8d", "#95a5a6")
                )
                return
            
            # Processar vendas reais
            for venda in vendas:
                venda_id, data_venda, total, status, qtd_itens = venda
                
                # Converter data do SQLite para formato brasileiro
                try:
                    if isinstance(data_venda, str):
                        data_obj = datetime.strptime(data_venda, "%Y-%m-%d %H:%M:%S")
                    else:
                        data_obj = data_venda
                    data_formatada = data_obj.strftime("%d/%m/%Y")
                except:
                    data_formatada = "Data inválida"
                
                # Formatar valores
                venda_id_str = f"{venda_id:06d}"
                total_formatado = f"R$ {total:.2f}".replace(".", ",")
                status_formatado = status.capitalize()
                
                # Inserir na lista
                self.relatorios_tree.insert("", "end", values=(
                    venda_id_str,
                    data_formatada,
                    str(qtd_itens),
                    total_formatado,
                    status_formatado
                ))
            
            # Obter resumo real do banco
            total_vendas, total_itens, valor_total = self.database.obter_resumo_vendas_periodo(data_inicial, data_final)
            
            # Atualizar resumo
            periodo_texto = f"Período: {data_inicial.strftime('%d/%m/%Y')} a {data_final.strftime('%d/%m/%Y')}"
            resumo_texto = f"{periodo_texto}\nTotal de Vendas: {total_vendas} | Total de Itens: {total_itens} | Valor Total: R$ {valor_total:.2f}".replace(".", ",")
            
            self.resumo_label.configure(
                text=resumo_texto,
                text_color=("#2c3e50", "#ecf0f1")
            )
            
            messagebox.showinfo("Sucesso", f"✅ Relatório gerado com sucesso!\n{resumo_texto}")
            
        except Exception as e:
            messagebox.showerror("Erro", f"❌ Erro ao carregar relatório: {e}")
            print(f"Erro detalhado: {e}")
    
    def carregar_relatorios(self):
        """Carrega relatórios padrão"""
        # Por enquanto, apenas limpar
        pass
    
    def exportar_relatorio(self):
        """Exporta o relatório para arquivo XLSX"""
        if not self.vendas_atuais:
            messagebox.showwarning("Aviso", "⚠️ Nenhum relatório para exportar! Gere um relatório primeiro.")
            return
        
        try:
            # Solicitar local para salvar arquivo
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Planilhas Excel", "*.xlsx"), ("Todos os arquivos", "*.*")],
                title="Salvar Relatório como"
            )
            
            if not filename:
                return
            
            # Criar planilha
            wb = Workbook()
            ws = wb.active
            ws.title = "Relatório de Vendas"
            
            # Estilos
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="34495E", end_color="34495E", fill_type="solid")
            header_alignment = Alignment(horizontal="center", vertical="center")
            
            data_font = Font(size=11)
            data_alignment = Alignment(horizontal="center", vertical="center")
            
            # Bordas
            thin_border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
            
            # Título do relatório
            ws['A1'] = "RELATÓRIO DE VENDAS"
            ws['A1'].font = Font(bold=True, size=16)
            ws['A1'].alignment = Alignment(horizontal="center")
            ws.merge_cells('A1:E1')
            
            # Informações do período
            if self.periodo_atual:
                data_inicial, data_final = self.periodo_atual
                ws['A2'] = f"Período: {data_inicial.strftime('%d/%m/%Y')} a {data_final.strftime('%d/%m/%Y')}"
                ws['A2'].font = Font(bold=True, size=12)
                ws.merge_cells('A2:E2')
            
            # Data de geração
            ws['A3'] = f"Gerado em: {datetime.now().strftime('%d/%m/%Y às %H:%M:%S')}"
            ws['A3'].font = Font(size=10, color="666666")
            ws.merge_cells('A3:E3')
            
            # Cabeçalhos
            headers = ["Venda #", "Data", "Itens", "Total", "Status"]
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=5, column=col, value=header)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment
                cell.border = thin_border
            
            # Dados das vendas
            for row, venda in enumerate(self.vendas_atuais, 6):
                venda_id, data_venda, total, status, qtd_itens = venda
                
                # Formatar data
                try:
                    if isinstance(data_venda, str):
                        data_obj = datetime.strptime(data_venda, "%Y-%m-%d %H:%M:%S")
                    else:
                        data_obj = data_venda
                    data_formatada = data_obj.strftime("%d/%m/%Y")
                except:
                    data_formatada = "Data inválida"
                
                # Inserir dados
                ws.cell(row=row, column=1, value=f"{venda_id:06d}").border = thin_border
                ws.cell(row=row, column=2, value=data_formatada).border = thin_border
                ws.cell(row=row, column=3, value=qtd_itens).border = thin_border
                ws.cell(row=row, column=4, value=f"R$ {total:.2f}").border = thin_border
                ws.cell(row=row, column=5, value=status.capitalize()).border = thin_border
                
                # Aplicar estilos
                for col in range(1, 6):
                    cell = ws.cell(row=row, column=col)
                    cell.font = data_font
                    cell.alignment = data_alignment
            
            # Resumo
            if self.periodo_atual:
                data_inicial, data_final = self.periodo_atual
                total_vendas, total_itens, valor_total = self.database.obter_resumo_vendas_periodo(data_inicial, data_final)
                
                # Linha em branco
                ws.cell(row=len(self.vendas_atuais) + 7, column=1)
                
                # Resumo
                ws.cell(row=len(self.vendas_atuais) + 8, column=1, value="RESUMO DO PERÍODO")
                ws.cell(row=len(self.vendas_atuais) + 8, column=1).font = Font(bold=True, size=14)
                ws.merge_cells(f'A{len(self.vendas_atuais) + 8}:E{len(self.vendas_atuais) + 8}')
                
                ws.cell(row=len(self.vendas_atuais) + 9, column=1, value=f"Total de Vendas: {total_vendas}")
                ws.cell(row=len(self.vendas_atuais) + 10, column=1, value=f"Total de Itens: {total_itens}")
                ws.cell(row=len(self.vendas_atuais) + 11, column=1, value=f"Valor Total: R$ {valor_total:.2f}")
                
                for row in range(len(self.vendas_atuais) + 9, len(self.vendas_atuais) + 12):
                    ws.cell(row=row, column=1).font = Font(bold=True, size=12)
            
            # Ajustar largura das colunas
            for column in ws.columns:
                max_length = 0
                column_letter = get_column_letter(column[0].column)
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 20)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            # Salvar arquivo
            wb.save(filename)
            
            messagebox.showinfo("Sucesso", f"✅ Relatório exportado com sucesso!\nArquivo salvo em: {filename}")
            
        except Exception as e:
            messagebox.showerror("Erro", f"❌ Erro ao exportar relatório: {e}")
            print(f"Erro detalhado: {e}")
    
    def limpar_relatorio(self):
        """Limpa o relatório atual"""
        # Limpar lista
        for item in self.relatorios_tree.get_children():
            self.relatorios_tree.delete(item)
        
        # Limpar resumo
        self.resumo_label.configure(
            text="Nenhum relatório gerado",
            text_color=("#7f8c8d", "#95a5a6")
        )
        
        # Limpar filtros
        self.periodo_var.set("hoje")
        self.data_inicial_entry.delete(0, "end")
        self.data_final_entry.delete(0, "end")
        self.datas_frame.grid_remove()
        
        # Limpar dados de exportação
        self.vendas_atuais = []
        self.periodo_atual = None
        
        messagebox.showinfo("Info", "✅ Relatório limpo com sucesso!")
    
    def on_double_click(self, event):
        """Evento de duplo clique na lista de relatórios"""
        # Implementar visualização detalhada da venda
        messagebox.showinfo("Info", "👁️ Visualização detalhada será implementada em breve!")
