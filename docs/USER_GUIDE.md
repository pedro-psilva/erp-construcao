# Guia do Usuário - Sistema ERP

## Visão Geral

O Sistema ERP é uma solução completa para gestão de lojas de materiais de construção, oferecendo funcionalidades para controle de produtos, vendas, relatórios e cupons fiscais.

## Primeiros Passos

### 1. Iniciando o Sistema

```bash
# Executar o sistema
python main.py

# Ou usar o script de inicialização
python deploy/start.py
```

### 2. Interface Principal

O sistema abre em tela cheia com uma interface moderna e profissional:

- **Barra Lateral**: Menu de navegação com ícones
- **Área Principal**: Conteúdo da funcionalidade selecionada
- **Tema Escuro**: Interface profissional e moderna

## Módulos do Sistema

### 1. Produtos

#### Cadastrar Produto

1. Clique em **"Produtos"** no menu lateral
2. Clique em **"Novo Produto"**
3. Preencha os campos:
   - **Código de Barras**: Código único do produto
   - **Nome**: Nome do produto
   - **Preço**: Preço de venda
   - **Estoque**: Quantidade em estoque
   - **Categoria**: Categoria do produto
   - **Descrição**: Descrição detalhada (opcional)
4. Clique em **"Salvar"**

#### Editar Produto

1. Na lista de produtos, clique no produto desejado
2. Clique em **"Editar"**
3. Modifique os campos necessários
4. Clique em **"Salvar"**

#### Buscar Produto

1. Use a barra de busca na parte superior
2. Digite o código de barras ou nome do produto
3. Pressione **Enter** ou clique na lupa

#### Excluir Produto

1. Selecione o produto na lista
2. Clique em **"Excluir"**
3. Confirme a exclusão

### 2. Vendas

#### Processar Venda

1. Clique em **"Vendas"** no menu lateral
2. **Adicionar Produto**:
   - Digite o código de barras do produto
   - Pressione **Enter** ou clique em **"Adicionar"**
   - Ajuste a quantidade se necessário
3. **Repetir** para adicionar mais produtos
4. **Finalizar Venda**:
   - Clique em **"Finalizar Venda"**
   - Confirme os dados
   - A venda será processada automaticamente

#### Cupom Fiscal

1. Após adicionar produtos à venda
2. Clique em **"Gerar Cupom Fiscal"**
3. O cupom será gerado em PDF
4. Clique em **"Imprimir Cupom"** para imprimir

#### Histórico de Vendas

- Todas as vendas são salvas automaticamente
- Acesse o histórico através do módulo de Relatórios

### 3. Relatórios

#### Relatórios de Vendas

1. Clique em **"Relatórios"** no menu lateral
2. **Selecionar Período**:
   - **Hoje**: Vendas do dia atual
   - **Esta Semana**: Vendas dos últimos 7 dias
   - **Este Mês**: Vendas do mês atual
   - **Últimos 3 Meses**: Vendas dos últimos 90 dias
   - **Personalizado**: Defina período específico
3. Clique em **"Gerar Relatório"**

#### Exportar Relatórios

1. Após gerar o relatório
2. Clique em **"Exportar XLSX"**
3. Escolha o local para salvar
4. O arquivo Excel será gerado com:
   - Lista detalhada de vendas
   - Resumo por período
   - Gráficos e estatísticas

#### Tipos de Relatórios

- **Vendas por Período**: Vendas em um período específico
- **Produtos Mais Vendidos**: Ranking de produtos
- **Vendas por Categoria**: Análise por categoria
- **Resumo Financeiro**: Totais e médias

## Funcionalidades Avançadas

### 1. Backup Automático

O sistema realiza backup automático:
- **Frequência**: Diária (produção) ou semanal (desenvolvimento)
- **Local**: Pasta `backups/`
- **Retenção**: 10 backups (produção) ou 5 (desenvolvimento)

### 2. Auditoria

Todas as ações são registradas:
- **Criação/Edição/Exclusão** de produtos
- **Processamento** de vendas
- **Acesso** aos relatórios
- **Logs** de segurança

### 3. Cache Inteligente

O sistema utiliza cache para:
- **Produtos** frequentemente acessados
- **Relatórios** gerados recentemente
- **Configurações** do sistema

## Atalhos de Teclado

### Navegação
- **Tab**: Navegar entre campos
- **Enter**: Confirmar ação
- **Escape**: Cancelar ou fechar

### Produtos
- **Ctrl+N**: Novo produto
- **Ctrl+E**: Editar produto selecionado
- **Delete**: Excluir produto selecionado
- **Ctrl+F**: Focar na busca

### Vendas
- **Enter**: Adicionar produto à venda
- **Ctrl+Enter**: Finalizar venda
- **Ctrl+P**: Imprimir cupom fiscal

### Relatórios
- **Ctrl+R**: Gerar relatório
- **Ctrl+E**: Exportar relatório

## Dicas e Boas Práticas

### 1. Cadastro de Produtos

- **Códigos Únicos**: Use códigos de barras únicos
- **Nomes Descritivos**: Use nomes claros e descritivos
- **Categorias**: Organize produtos por categorias
- **Estoque**: Mantenha o estoque sempre atualizado

### 2. Processamento de Vendas

- **Verificação**: Sempre verifique os produtos antes de finalizar
- **Quantidades**: Confirme as quantidades vendidas
- **Cupons**: Gere cupons fiscais para todas as vendas

### 3. Relatórios

- **Períodos**: Use períodos apropriados para análise
- **Exportação**: Exporte relatórios regularmente
- **Backup**: Mantenha backups dos relatórios importantes

### 4. Manutenção

- **Backups**: Verifique se os backups estão sendo realizados
- **Logs**: Monitore os logs para identificar problemas
- **Atualizações**: Mantenha o sistema atualizado

## Solução de Problemas

### Problemas Comuns

#### 1. Produto Não Encontrado

**Sintoma**: Produto não aparece na busca
**Solução**:
- Verifique se o código de barras está correto
- Confirme se o produto está cadastrado
- Verifique se não há espaços extras no código

#### 2. Erro ao Salvar

**Sintoma**: Erro ao salvar produto ou venda
**Solução**:
- Verifique se todos os campos obrigatórios estão preenchidos
- Confirme se não há caracteres inválidos
- Verifique se o banco de dados não está corrompido

#### 3. Interface Não Responde

**Sintoma**: Interface trava ou não responde
**Solução**:
- Aguarde alguns segundos (pode ser processamento)
- Feche e reabra o sistema
- Verifique se há processos Python em execução

#### 4. Erro de Impressão

**Sintoma**: Cupom fiscal não imprime
**Solução**:
- Verifique se a impressora está conectada
- Confirme se o driver da impressora está instalado
- Teste a impressão de outros documentos

### Logs de Erro

Para problemas mais complexos, verifique os logs:

```bash
# Visualizar logs
tail -f logs/erp.log

# Logs de erro
grep "ERROR" logs/erp.log
```

### Suporte

Para suporte técnico:
1. Verifique este guia primeiro
2. Consulte os logs de erro
3. Execute o teste de sistema: `python teste_sistema.py`
4. Documente o problema com detalhes

## Configurações

### Configurações da Empresa

Edite o arquivo `config.json`:

```json
{
  "business": {
    "company_name": "Sua Empresa",
    "company_address": "Endereço da Empresa",
    "company_phone": "(11) 99999-9999",
    "company_cnpj": "00.000.000/0001-00"
  }
}
```

### Configurações de Interface

```json
{
  "ui": {
    "theme": "dark",
    "color_theme": "blue",
    "fullscreen": true,
    "window_size": "1920x1080"
  }
}
```

### Configurações de Segurança

```json
{
  "security": {
    "session_timeout": 3600,
    "max_login_attempts": 3,
    "password_min_length": 8,
    "enable_audit": true
  }
}
```

## Backup e Restauração

### Backup Manual

```bash
# Criar backup
python deploy/backup.py create --type=full --description="Backup manual"

# Listar backups
python deploy/backup.py list

# Restaurar backup
python deploy/backup.py restore --backup-id=<ID_DO_BACKUP>
```

### Backup Automático

O sistema realiza backup automático:
- **Produção**: Diário às 2:00 AM
- **Desenvolvimento**: Semanal
- **Retenção**: Configurável (padrão 10 backups)

## Segurança

### Boas Práticas

1. **Backup Regular**: Mantenha backups atualizados
2. **Logs**: Monitore os logs de auditoria
3. **Acesso**: Limite o acesso ao sistema
4. **Atualizações**: Mantenha o sistema atualizado

### Auditoria

O sistema registra:
- **Ações do usuário**: Criação, edição, exclusão
- **Acessos**: Login e logout
- **Mudanças**: Alterações em dados críticos
- **Segurança**: Tentativas de acesso não autorizado

## Performance

### Otimizações

O sistema inclui:
- **Cache**: Para dados frequentemente acessados
- **Índices**: No banco de dados para consultas rápidas
- **Paginação**: Para listas grandes
- **Lazy Loading**: Para carregamento sob demanda

### Monitoramento

```bash
# Verificar performance
python -c "from infrastructure.monitoring import SystemMonitor; sm = SystemMonitor(); sm.get_system_stats()"

# Verificar integridade
python -c "from database import DatabaseManager; db = DatabaseManager(); print('Integridade:', db.verificar_integridade())"
```

## Atualizações

### Verificar Atualizações

```bash
# Verificar versão atual
python -c "import sys; print(f'Python: {sys.version}')"

# Verificar dependências
pip list
```

### Aplicar Atualizações

1. **Backup**: Faça backup antes de atualizar
2. **Dependências**: Atualize dependências se necessário
3. **Teste**: Execute testes após atualização
4. **Verificação**: Confirme se tudo funciona corretamente

Este guia fornece todas as informações necessárias para usar o sistema ERP de forma eficiente e segura.
