from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class Produto:
    """Modelo de dados para um produto"""
    id: Optional[int]
    codigo: str
    nome: str
    preco: float
    estoque: int
    data_cadastro: Optional[datetime] = None
    
    def __post_init__(self):
        if self.id is None:
            self.id = 0
        if self.data_cadastro is None:
            self.data_cadastro = datetime.now()

@dataclass
class ItemVenda:
    """Modelo de dados para um item de venda"""
    codigo: str
    nome: str
    quantidade: int
    preco_unitario: float
    subtotal: float
    
    @classmethod
    def criar(cls, codigo: str, nome: str, quantidade: int, preco_unitario: float):
        """Cria um item de venda calculando o subtotal automaticamente"""
        subtotal = quantidade * preco_unitario
        return cls(codigo, nome, quantidade, preco_unitario, subtotal)

@dataclass
class Venda:
    """Modelo de dados para uma venda"""
    id: Optional[int]
    total: float
    status: str
    itens: list[ItemVenda]
    data_venda: Optional[datetime] = None
    
    def __post_init__(self):
        if self.id is None:
            self.id = 0
        if self.data_venda is None:
            self.data_venda = datetime.now()
        if self.itens is None:
            self.itens = []
    
    def adicionar_item(self, item: ItemVenda):
        """Adiciona um item à venda e atualiza o total"""
        self.itens.append(item)
        self.total += item.subtotal
    
    def limpar_itens(self):
        """Limpa todos os itens da venda"""
        self.itens.clear()
        self.total = 0.0
    
    def obter_quantidade_itens(self) -> int:
        """Retorna a quantidade total de itens na venda"""
        return sum(item.quantidade for item in self.itens)
