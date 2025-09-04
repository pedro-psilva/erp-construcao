import customtkinter as ctk
import sys
import os
from tkinter import messagebox

# Adiciona o diretório atual ao path para importar os módulos
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import DatabaseManager
from views.produtos_view import ProdutosView
from views.vendas_view import VendasView
from views.relatorios_view import RelatoriosView

class SistemaLoja(ctk.CTk):
    """Aplicação principal do sistema de loja com design empresarial sóbrio"""
    
    def __init__(self):
        super().__init__()
        
        # Configurações da janela - SEMPRE TELA CHEIA
        self.title("Sistema ERP - Construção")
        self.state('zoomed')  # Tela cheia no Windows
        self.attributes('-fullscreen', True)  # Tela cheia completa
        
        # Configurar tema mais sóbrio e empresarial
        ctk.set_appearance_mode("light")  # Tema claro para ambiente empresarial
        ctk.set_default_color_theme("blue")
        
        # Inicializar banco de dados
        try:
            self.database = DatabaseManager()
            print("✅ Sistema inicializado com sucesso!")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao inicializar banco de dados: {e}")
            sys.exit(1)
        
        # Configurar interface
        self.setup_ui()
        
        # Mostrar tela inicial (vendas)
        self.mostrar_vendas()
    
    def setup_ui(self):
        """Configura a interface principal com design empresarial sóbrio"""
        # Configurar grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Frame da barra lateral (menu) - Design sóbrio e profissional
        self.sidebar = ctk.CTkFrame(
            self, 
            width=250, 
            corner_radius=0,
            fg_color=("#2c3e50", "#34495e")  # Azul escuro sóbrio
        )
        self.sidebar.grid(row=0, column=0, rowspan=4, sticky="nsew")
        self.sidebar.grid_rowconfigure(5, weight=1)
        
        # Logo/Título - Design empresarial sóbrio
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.grid(row=0, column=0, padx=25, pady=(40, 30), sticky="ew")
        
        logo_label = ctk.CTkLabel(
            logo_frame, 
            text="🏢", 
            font=ctk.CTkFont(size=36)
        )
        logo_label.pack()
        
        titulo_label = ctk.CTkLabel(
            logo_frame, 
            text="Sistema ERP", 
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=("#ecf0f1", "#ffffff")
        )
        titulo_label.pack()
        
        subtitulo_label = ctk.CTkLabel(
            logo_frame, 
            text="Construção", 
            font=ctk.CTkFont(size=16),
            text_color=("#bdc3c7", "#95a5a6")
        )
        subtitulo_label.pack()
        
        # Separador
        separator1 = ctk.CTkFrame(self.sidebar, height=2, fg_color=("#34495e", "#2c3e50"))
        separator1.grid(row=1, column=0, padx=25, pady=25, sticky="ew")
        
        # Botões do menu - Cores sóbrias e profissionais
        self.vendas_btn = ctk.CTkButton(
            self.sidebar, 
            text="🛒 Vendas", 
            command=self.mostrar_vendas,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color=("#34495e", "#2c3e50"),  # Cinza escuro sóbrio
            hover_color=("#2c3e50", "#1a252f"),
            corner_radius=10
        )
        self.vendas_btn.grid(row=2, column=0, padx=25, pady=12)
        
        self.produtos_btn = ctk.CTkButton(
            self.sidebar, 
            text="📦 Produtos", 
            command=self.mostrar_produtos,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color=("#34495e", "#2c3e50"),  # Cinza escuro sóbrio
            hover_color=("#2c3e50", "#1a252f"),
            corner_radius=10
        )
        self.produtos_btn.grid(row=3, column=0, padx=25, pady=12)
        
        # Aba de relatórios
        self.relatorios_btn = ctk.CTkButton(
            self.sidebar, 
            text="📊 Relatórios", 
            command=self.mostrar_relatorios,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color=("#34495e", "#2c3e50"),  # Cinza escuro sóbrio
            hover_color=("#2c3e50", "#1a252f"),
            corner_radius=10
        )
        self.relatorios_btn.grid(row=4, column=0, padx=25, pady=12)
        
        # Separador
        separator2 = ctk.CTkFrame(self.sidebar, height=2, fg_color=("#34495e", "#2c3e50"))
        separator2.grid(row=5, column=0, padx=25, pady=25, sticky="ew")
        
        # Botão de sair - Cor sóbria
        self.sair_btn = ctk.CTkButton(
            self.sidebar, 
            text="🚪 Sair do Sistema", 
            command=self.sair_sistema,
            height=45,
            font=ctk.CTkFont(size=14),
            fg_color=("#7f8c8d", "#6c7b7d"),  # Cinza médio sóbrio
            hover_color=("#6c7b7d", "#5a6c7d"),
            corner_radius=8
        )
        self.sair_btn.grid(row=6, column=0, padx=25, pady=12)
        
        # Frame principal para conteúdo - Design limpo e profissional
        self.main_frame = ctk.CTkFrame(
            self, 
            corner_radius=0,
            fg_color=("#ecf0f1", "#2c3e50")  # Fundo claro/escuro sóbrio
        )
        self.main_frame.grid(row=0, column=1, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)
        
        # Inicializar views
        self.vendas_view = None
        self.produtos_view = None
        self.relatorios_view = None
        self.view_atual = None
    
    def mostrar_vendas(self):
        """Mostra a tela de vendas"""
        self.limpar_main_frame()
        
        # Criar view de vendas se não existir
        if not self.vendas_view:
            self.vendas_view = VendasView(
                self.main_frame, 
                self.database, 
                self.atualizar_produtos_callback
            )
        
        # Mostrar view
        self.vendas_view.grid(row=0, column=0, sticky="nsew", padx=25, pady=25)
        self.view_atual = self.vendas_view
        
        # Atualizar botões - Cores ativas mais escuras
        self.vendas_btn.configure(fg_color=("#2c3e50", "#1a252f"))
        self.produtos_btn.configure(fg_color=("#34495e", "#2c3e50"))
        self.relatorios_btn.configure(fg_color=("#34495e", "#2c3e50"))
        
        # Atualizar título da janela
        self.title("Sistema ERP - Vendas")
    
    def mostrar_produtos(self):
        """Mostra a tela de produtos"""
        self.limpar_main_frame()
        
        # Criar view de produtos se não existir
        if not self.produtos_view:
            self.produtos_view = ProdutosView(self.main_frame, self.database)
        
        # Mostrar view
        self.produtos_view.grid(row=0, column=0, sticky="nsew", padx=25, pady=25)
        self.view_atual = self.produtos_view
        
        # Atualizar botões
        self.produtos_btn.configure(fg_color=("#2c3e50", "#1a252f"))
        self.vendas_btn.configure(fg_color=("#34495e", "#2c3e50"))
        self.relatorios_btn.configure(fg_color=("#34495e", "#2c3e50"))
        
        # Atualizar título da janela
        self.title("Sistema ERP - Produtos")
    
    def mostrar_relatorios(self):
        """Mostra a tela de relatórios"""
        self.limpar_main_frame()
        
        # Criar view de relatórios se não existir
        if not self.relatorios_view:
            self.relatorios_view = RelatoriosView(self.main_frame, self.database)
        
        # Mostrar view
        self.relatorios_view.grid(row=0, column=0, sticky="nsew", padx=25, pady=25)
        self.view_atual = self.relatorios_view
        
        # Atualizar botões
        self.relatorios_btn.configure(fg_color=("#2c3e50", "#1a252f"))
        self.vendas_btn.configure(fg_color=("#34495e", "#2c3e50"))
        self.produtos_btn.configure(fg_color=("#34495e", "#2c3e50"))
        
        # Atualizar título da janela
        self.title("Sistema ERP - Relatórios")
    
    def limpar_main_frame(self):
        """Limpa o frame principal"""
        for widget in self.main_frame.winfo_children():
            widget.grid_remove()
    
    def atualizar_produtos_callback(self):
        """Callback para atualizar lista de produtos após vendas"""
        if self.produtos_view:
            self.produtos_view.carregar_produtos()
            print("🔄 Lista de produtos atualizada após venda")
    
    def sair_sistema(self):
        """Sai do sistema"""
        if messagebox.askyesno("Confirmar", "Deseja sair do sistema?"):
            self.quit()
    
    def on_closing(self):
        """Evento de fechamento da janela"""
        if messagebox.askyesno("Confirmar", "Deseja sair do sistema?"):
            self.quit()

def main():
    """Função principal"""
    try:
        app = SistemaLoja()
        app.protocol("WM_DELETE_WINDOW", app.on_closing)
        app.mainloop()
    except Exception as e:
        messagebox.showerror("Erro Fatal", f"❌ Erro ao inicializar sistema: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
