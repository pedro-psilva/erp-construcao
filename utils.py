import re
from typing import Optional

def formatar_moeda(valor: float) -> str:
    """Formata um valor float para formato de moeda brasileira"""
    return f"R$ {valor:.2f}".replace(".", ",")

def formatar_codigo_barras(codigo: str) -> str:
    """Formata um código de barras para exibição"""
    # Remove espaços e caracteres especiais
    codigo_limpo = re.sub(r'[^\w]', '', codigo)
    return codigo_limpo.upper()

def validar_codigo_barras(codigo: str) -> bool:
    """Valida se um código de barras é válido"""
    if not codigo or len(codigo.strip()) < 3:
        return False
    
    # Verifica se contém apenas caracteres válidos
    codigo_limpo = re.sub(r'[^\w]', '', codigo)
    return len(codigo_limpo) >= 3

def validar_preco(preco: str) -> Optional[float]:
    """Valida e converte uma string de preço para float"""
    try:
        # Remove R$ e espaços, substitui vírgula por ponto
        preco_limpo = preco.replace('R$', '').replace(' ', '').replace(',', '.')
        valor = float(preco_limpo)
        
        if valor < 0:
            return None
        
        return valor
    except ValueError:
        return None

def validar_estoque(estoque: str) -> Optional[int]:
    """Valida e converte uma string de estoque para int"""
    try:
        valor = int(estoque)
        if valor < 0:
            return None
        return valor
    except ValueError:
        return None

def validar_quantidade(quantidade: str) -> Optional[int]:
    """Valida e converte uma string de quantidade para int"""
    try:
        valor = int(quantidade)
        if valor <= 0:
            return None
        return valor
    except ValueError:
        return None

def limpar_entrada_texto(texto: str) -> str:
    """Limpa uma entrada de texto removendo espaços extras"""
    return texto.strip()

def validar_nome_produto(nome: str) -> bool:
    """Valida se um nome de produto é válido"""
    nome_limpo = limpar_entrada_texto(nome)
    return len(nome_limpo) >= 2 and len(nome_limpo) <= 100

def obter_timestamp_formatado() -> str:
    """Retorna timestamp atual formatado para exibição"""
    from datetime import datetime
    return datetime.now().strftime("%d/%m/%Y %H:%M:%S")

def calcular_subtotal(quantidade: int, preco_unitario: float) -> float:
    """Calcula o subtotal de um item"""
    return quantidade * preco_unitario

def calcular_total_com_desconto(total: float, desconto_percentual: float) -> float:
    """Calcula o total com desconto aplicado"""
    if desconto_percentual < 0 or desconto_percentual > 100:
        return total
    
    desconto = total * (desconto_percentual / 100)
    return total - desconto
