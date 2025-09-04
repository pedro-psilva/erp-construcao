#!/usr/bin/env python3
"""
Módulo para geração de cupom fiscal
Gera cupons fiscais em formato PDF com layout profissional
"""

import os
import sys
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas
from tkinter import messagebox, filedialog

class CupomFiscal:
    """Classe para geração de cupom fiscal"""
    
    def __init__(self, database_manager):
        self.database = database_manager
        self.empresa_info = {
            "nome": "LOJA DE MATERIAIS DE CONSTRUÇÃO LTDA",
            "cnpj": "12.345.678/0001-90",
            "endereco": "Rua das Construções, 123 - Centro",
            "cidade": "São Paulo - SP",
            "telefone": "(11) 1234-5678",
            "email": "contato@lojaconstrucao.com.br"
        }
    
    def gerar_cupom_fiscal(self, venda_id, filename=None):
        """Gera um cupom fiscal para a venda especificada"""
        try:
            # Buscar dados da venda
            venda_data = self.database.buscar_venda_por_id(venda_id)
            if not venda_data:
                messagebox.showerror("Erro", "❌ Venda não encontrada!")
                return False
            
            venda_id, data_venda, total, status, qtd_itens = venda_data
            
            # Buscar itens da venda
            itens = self.database.obter_itens_venda(venda_id)
            if not itens:
                messagebox.showerror("Erro", "❌ Nenhum item encontrado na venda!")
                return False
            
            # Definir nome do arquivo se não fornecido
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"cupom_fiscal_{venda_id:06d}_{timestamp}.pdf"
            
            # Criar documento PDF
            doc = SimpleDocTemplate(filename, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
            story = []
            
            # Estilos
            styles = getSampleStyleSheet()
            
            # Estilo para cabeçalho da empresa
            empresa_style = ParagraphStyle(
                'EmpresaStyle',
                parent=styles['Normal'],
                fontSize=14,
                alignment=TA_CENTER,
                spaceAfter=20,
                fontName='Helvetica-Bold'
            )
            
            # Estilo para título
            titulo_style = ParagraphStyle(
                'TituloStyle',
                parent=styles['Normal'],
                fontSize=16,
                alignment=TA_CENTER,
                spaceAfter=30,
                fontName='Helvetica-Bold'
            )
            
            # Estilo para informações da venda
            info_style = ParagraphStyle(
                'InfoStyle',
                parent=styles['Normal'],
                fontSize=12,
                alignment=TA_LEFT,
                spaceAfter=10,
                fontName='Helvetica'
            )
            
            # Estilo para rodapé
            rodape_style = ParagraphStyle(
                'RodapeStyle',
                parent=styles['Normal'],
                fontSize=10,
                alignment=TA_CENTER,
                spaceAfter=10,
                fontName='Helvetica'
            )
            
            # Cabeçalho da empresa
            story.append(Paragraph(self.empresa_info["nome"], empresa_style))
            story.append(Paragraph(f"CNPJ: {self.empresa_info['cnpj']}", info_style))
            story.append(Paragraph(self.empresa_info["endereco"], info_style))
            story.append(Paragraph(f"{self.empresa_info['cidade']} - Tel: {self.empresa_info['telefone']}", info_style))
            story.append(Paragraph(f"Email: {self.empresa_info['email']}", info_style))
            
            story.append(Spacer(1, 20))
            
            # Linha separadora
            story.append(Paragraph("=" * 50, info_style))
            story.append(Spacer(1, 20))
            
            # Título do cupom
            story.append(Paragraph("CUPOM FISCAL", titulo_style))
            story.append(Spacer(1, 20))
            
            # Informações da venda
            data_formatada = datetime.strptime(data_venda, "%Y-%m-%d %H:%M:%S").strftime("%d/%m/%Y às %H:%M:%S")
            
            story.append(Paragraph(f"<b>Venda #:</b> {venda_id:06d}", info_style))
            story.append(Paragraph(f"<b>Data/Hora:</b> {data_formatada}", info_style))
            story.append(Paragraph(f"<b>Status:</b> {status.capitalize()}", info_style))
            story.append(Paragraph(f"<b>Quantidade de Itens:</b> {qtd_itens}", info_style))
            
            story.append(Spacer(1, 20))
            
            # Tabela de itens
            story.append(Paragraph("<b>ITENS DA VENDA</b>", info_style))
            story.append(Spacer(1, 10))
            
            # Cabeçalho da tabela
            headers = ['Código', 'Produto', 'Qtd', 'Preço Unit.', 'Subtotal']
            data = [headers]
            
            # Adicionar itens à tabela
            for item in itens:
                codigo, nome, quantidade, preco_unitario, subtotal = item
                data.append([
                    codigo,
                    nome,
                    str(quantidade),
                    f"R$ {preco_unitario:.2f}",
                    f"R$ {subtotal:.2f}"
                ])
            
            # Criar tabela
            table = Table(data, colWidths=[2*cm, 8*cm, 1.5*cm, 2.5*cm, 2.5*cm])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('ALIGN', (1, 1), (1, -1), 'LEFT'),  # Alinhar nome do produto à esquerda
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
            ]))
            
            story.append(table)
            story.append(Spacer(1, 20))
            
            # Total da venda
            story.append(Paragraph(f"<b>TOTAL DA VENDA: R$ {total:.2f}</b>", titulo_style))
            
            story.append(Spacer(1, 30))
            
            # Linha separadora
            story.append(Paragraph("=" * 50, info_style))
            story.append(Spacer(1, 20))
            
            # Informações adicionais
            story.append(Paragraph("<b>INFORMAÇÕES IMPORTANTES:</b>", info_style))
            story.append(Paragraph("• Este documento é um comprovante de venda", rodape_style))
            story.append(Paragraph("• Guarde este cupom para eventuais trocas ou devoluções", rodape_style))
            story.append(Paragraph("• Prazo para troca: 30 dias após a compra", rodape_style))
            story.append(Paragraph("• Produtos devem estar em embalagem original", rodape_style))
            
            story.append(Spacer(1, 20))
            
            # Agradecimento
            story.append(Paragraph("Obrigado pela preferência!", empresa_style))
            story.append(Paragraph("Volte sempre!", rodape_style))
            
            # Gerar PDF
            doc.build(story)
            
            messagebox.showinfo("Sucesso", f"✅ Cupom fiscal gerado com sucesso!\nArquivo salvo em: {filename}")
            return True
            
        except Exception as e:
            messagebox.showerror("Erro", f"❌ Erro ao gerar cupom fiscal: {e}")
            print(f"Erro detalhado: {e}")
            return False
    
    def gerar_cupom_fiscal_dialog(self, venda_id):
        """Abre diálogo para salvar cupom fiscal"""
        try:
            # Verificar se a venda existe
            venda_data = self.database.buscar_venda_por_id(venda_id)
            if not venda_data:
                messagebox.showerror("Erro", "❌ Venda não encontrada!")
                return False
            
            # Solicitar local para salvar arquivo
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            default_filename = f"cupom_fiscal_{venda_id:06d}_{timestamp}.pdf"
            
            filename = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("Arquivos PDF", "*.pdf"), ("Todos os arquivos", "*.*")],
                title="Salvar Cupom Fiscal como",
                initialvalue=default_filename
            )
            
            if not filename:
                return False
            
            # Gerar cupom fiscal
            return self.gerar_cupom_fiscal(venda_id, filename)
            
        except Exception as e:
            messagebox.showerror("Erro", f"❌ Erro ao abrir diálogo: {e}")
            return False
    
    def imprimir_cupom_fiscal(self, venda_id):
        """Imprime o cupom fiscal diretamente"""
        try:
            # Gerar arquivo temporário
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            temp_filename = f"temp_cupom_{venda_id:06d}_{timestamp}.pdf"
            
            # Gerar cupom fiscal
            if self.gerar_cupom_fiscal(venda_id, temp_filename):
                # Tentar imprimir (implementação básica)
                try:
                    import subprocess
                    import platform
                    
                    if platform.system() == "Windows":
                        os.startfile(temp_filename, "print")
                    elif platform.system() == "Darwin":  # macOS
                        subprocess.run(["lpr", temp_filename])
                    else:  # Linux
                        subprocess.run(["xdg-open", temp_filename])
                    
                    messagebox.showinfo("Sucesso", "✅ Cupom fiscal enviado para impressão!")
                    
                    # Remover arquivo temporário após alguns segundos
                    import threading
                    import time
                    
                    def remove_temp_file():
                        time.sleep(5)  # Aguardar 5 segundos
                        try:
                            if os.path.exists(temp_filename):
                                os.remove(temp_filename)
                        except:
                            pass
                    
                    threading.Thread(target=remove_temp_file, daemon=True).start()
                    
                    return True
                    
                except Exception as print_error:
                    messagebox.showwarning("Aviso", f"⚠️ Não foi possível imprimir automaticamente.\nArquivo salvo em: {temp_filename}\nErro: {print_error}")
                    return True
            else:
                return False
                
        except Exception as e:
            messagebox.showerror("Erro", f"❌ Erro ao imprimir cupom fiscal: {e}")
            return False
