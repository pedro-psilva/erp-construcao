# Sistema ERP - Construção

**Sistema ERP - Construção** - Desenvolvido com ❤️ para otimizar a gestão de lojas de construção civil.

## 📋 Descrição

Sistema completo de gestão empresarial desenvolvido especificamente para lojas de materiais de construção. O sistema oferece controle total sobre produtos, vendas e relatórios, com interface moderna e design profissional.

## 🚀 Funcionalidades Principais

### 🛒 **Módulo de Vendas**
- **Leitura de códigos de barras** - Suporte a leitores de código de barras
- **Pesquisa por nome** - Busca rápida de produtos por nome
- **Cálculo automático** - Totais e subtotais calculados automaticamente
- **Controle de estoque** - Atualização automática do estoque durante vendas
- **Finalização de vendas** - Processo completo de finalização com resumo
- **Cancelamento de vendas** - Possibilidade de cancelar vendas em andamento
- **Cupom fiscal** - Geração de cupom fiscal em PDF
- **Impressão direta** - Envio de cupom fiscal para impressora

### 📦 **Módulo de Produtos**
- **Cadastro completo** - Código, nome, preço e estoque inicial
- **Edição de produtos** - Modificação de dados existentes
- **Exclusão segura** - Remoção de produtos com validação
- **Controle de estoque** - Acompanhamento automático de movimentações
- **Histórico de alterações** - Registro de todas as modificações

### 📊 **Módulo de Relatórios**
- **Filtros por período** - Hoje, ontem, última semana, último mês, personalizado
- **Relatórios detalhados** - Lista completa de vendas com informações
- **Resumos estatísticos** - Totais de vendas, itens e valores
- **Exportação para Excel** - Relatórios exportados em formato XLSX profissional
- **Formatação avançada** - Planilhas com estilos e formatação empresarial

## 🎨 Design e Interface

### **Design Empresarial Sóbrio**
- **Paleta de cores neutra** - Tons de cinza para ambiente profissional
- **Interface limpa** - Layout organizado e intuitivo
- **Tipografia clara** - Fontes legíveis e hierarquia visual
- **Espaçamento adequado** - Elementos bem distribuídos na tela

### **Tela Cheia Sempre**
- **Modo fullscreen** - Sistema sempre em tela cheia
- **Responsivo** - Adaptação automática a diferentes resoluções
- **Navegação fluida** - Transições suaves entre módulos

### **Elementos Visuais**
- **Botões sóbrios** - Cores neutras e hover effects sutis
- **Inputs modernos** - Campos com bordas arredondadas e efeitos de foco
- **Feedback visual** - Confirmações e mensagens claras
- **Ícones informativos** - Emojis para melhor experiência do usuário

## 🛠️ Tecnologias Utilizadas

- **Python 3.8+** - Linguagem principal
- **CustomTkinter** - Interface gráfica moderna
- **SQLite** - Banco de dados local
- **Tkinter** - Framework base da interface
- **OpenPyXL** - Exportação para Excel
- **ReportLab** - Geração de cupom fiscal em PDF

## 📁 Estrutura do Projeto

```
ERP - Construção/
├── main.py                 # Aplicação principal
├── database.py             # Gerenciamento do banco de dados
├── models.py               # Modelos de dados
├── utils.py                # Funções utilitárias
├── cupom_fiscal.py         # Geração de cupom fiscal
├── teste_sistema.py        # Testes automatizados
├── loja.db                 # Banco de dados principal
├── backups/                # Diretório de backups
└── views/                  # Interfaces de usuário
    ├── __init__.py
    ├── produtos_view.py    # Interface de produtos
    ├── vendas_view.py      # Interface de vendas
    └── relatorios_view.py  # Interface de relatórios
```

## 🚀 Como Executar

### **Executar o Sistema Principal**
```bash
python main.py
```

### **Executar Testes Automatizados**
```bash
python teste_sistema.py
```

## 📊 Funcionalidades CRUD

### **Produtos**
- ✅ **Create** - Cadastrar novos produtos
- ✅ **Read** - Listar e buscar produtos
- ✅ **Update** - Editar dados de produtos
- ✅ **Delete** - Excluir produtos

### **Vendas**
- ✅ **Create** - Criar novas vendas
- ✅ **Read** - Visualizar vendas e itens
- ✅ **Update** - Modificar vendas em andamento
- ✅ **Delete** - Cancelar vendas

### **Relatórios**
- ✅ **Create** - Gerar relatórios por período
- ✅ **Read** - Visualizar dados de vendas
- ✅ **Update** - Atualizar filtros de relatório
- ✅ **Delete** - Limpar relatórios

## ⚙️ Configurações

### **Banco de Dados**
- **SQLite local** - Armazenamento local dos dados
- **Backup automático** - Sistema de backup integrado
- **Integridade** - Validação e consistência dos dados

### **Interface**
- **Tema claro** - Design otimizado para ambientes empresariais
- **Cores sóbrias** - Paleta neutra e profissional
- **Fontes** - Segoe UI para melhor legibilidade

## 🔧 Recursos Avançados

### **Validação de Dados**
- **Códigos de barras** - Validação de formato e comprimento
- **Preços** - Validação de valores monetários
- **Quantidades** - Validação de estoque disponível
- **Datas** - Formatação brasileira (DD/MM/AAAA)

### **Sistema de Backup**
- **Backup automático** - Realizado automaticamente
- **Arquivos de backup** - Nomenclatura com timestamp
- **Recuperação** - Sistema de restauração de dados

### **Exportação de Relatórios**
- **Formato XLSX** - Compatível com Microsoft Excel
- **Formatação profissional** - Cabeçalhos, bordas e estilos
- **Resumos incluídos** - Totais e estatísticas no relatório
- **Ajuste automático** - Largura das colunas otimizada

### **Cupom Fiscal**
- **Formato PDF** - Documento profissional e legível
- **Layout empresarial** - Cabeçalho com dados da empresa
- **Tabela de itens** - Lista completa com preços e quantidades
- **Informações da venda** - Data, hora, número da venda
- **Impressão direta** - Envio automático para impressora
- **Salvamento local** - Opção de salvar em local específico

## 🔒 Segurança e Validação

### **Validações Implementadas**
- **Entrada de dados** - Validação em tempo real
- **Estoque** - Verificação de disponibilidade
- **Preços** - Validação de valores positivos
- **Códigos** - Verificação de formato e unicidade

### **Tratamento de Erros**
- **Mensagens claras** - Feedback específico para cada erro
- **Recuperação** - Sistema continua funcionando após erros
- **Logs** - Registro de operações para auditoria

## 📈 Logs e Monitoramento

### **Sistema de Logs**
- **Operações** - Registro de todas as operações CRUD
- **Erros** - Log detalhado de erros e exceções
- **Performance** - Monitoramento de tempo de resposta

### **Feedback ao Usuário**
- **Mensagens informativas** - Confirmações de operações
- **Progresso** - Indicadores visuais de processamento
- **Status** - Informações sobre o estado do sistema

## 📝 Atualizações Recentes

### **v2.3 - Correção de Inconsistências Críticas**
- ✅ **Transações atômicas** - Correção da transação de vendas para ser atômica
- ✅ **Validação de datas** - Validação completa de datas personalizadas nos relatórios
- ✅ **Sincronização objeto-banco** - Sincronização entre objeto Venda e banco de dados
- ✅ **Prevenção de estoque negativo** - Validação para evitar estoque negativo
- ✅ **Verificação de integridade** - Sistema de verificação de integridade do banco
- ✅ **Tratamento de erros robusto** - Melhor tratamento de exceções e rollback

### **v2.2 - Correção de Edição de Produtos**
- ✅ **Método de atualização** - Adicionado método `atualizar_produto` no DatabaseManager
- ✅ **Interface corrigida** - Edição de produtos agora usa método do banco de dados
- ✅ **Validação melhorada** - Verificação de códigos duplicados durante edição
- ✅ **Tratamento de erros** - Mensagens de erro mais específicas

### **v2.1 - Exportação de Relatórios**
- ✅ **Exportação XLSX** - Relatórios em formato Excel profissional
- ✅ **Formatação avançada** - Estilos, bordas e cabeçalhos
- ✅ **Resumos incluídos** - Totais e estatísticas no relatório
- ✅ **Ajuste automático** - Largura das colunas otimizada

### **v2.0 - Design Empresarial**
- ✅ **Paleta sóbria** - Cores neutras e profissionais
- ✅ **Tela cheia** - Sistema sempre em tela cheia
- ✅ **Inputs melhorados** - Design moderno e responsivo
- ✅ **Efeitos visuais** - Feedback e hover effects

### **v1.0 - Funcionalidades Básicas**
- ✅ **CRUD completo** - Todas as operações básicas
- ✅ **Interface funcional** - Sistema operacional
- ✅ **Validações** - Sistema de validação robusto
- ✅ **Testes** - Testes automatizados

## 🤝 Contribuição

Para contribuir com o projeto:

1. **Fork** o repositório
2. **Crie** uma branch para sua feature
3. **Commit** suas mudanças
4. **Push** para a branch
5. **Abra** um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 📞 Suporte

Para suporte técnico ou dúvidas:

- **Email**: suporte@erp-construcao.com
- **Documentação**: Consulte este README
- **Issues**: Abra uma issue no GitHub

---

**Desenvolvido com ❤️ para otimizar a gestão de lojas de construção civil.**
