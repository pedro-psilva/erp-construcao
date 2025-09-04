#!/bin/bash

# Sistema ERP - Inicializador (Linux/Mac)

echo "========================================"
echo "   Sistema ERP - Inicializador"
echo "========================================"
echo

# Verificar se Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 não encontrado!"
    echo "💡 Instale Python 3.8+ e tente novamente"
    exit 1
fi

echo "✅ Python encontrado: $(python3 --version)"
echo

# Verificar se estamos no diretório correto
if [ ! -f "main.py" ]; then
    echo "❌ Arquivo main.py não encontrado!"
    echo "💡 Execute este script no diretório do projeto"
    exit 1
fi

echo "✅ Arquivos do projeto encontrados"
echo

# Verificar dependências
echo "🔍 Verificando dependências..."
python3 -c "import customtkinter, openpyxl, reportlab" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  Algumas dependências estão faltando"
    echo "💡 Instalando dependências..."
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "❌ Erro ao instalar dependências"
        exit 1
    fi
    echo "✅ Dependências instaladas"
else
    echo "✅ Dependências OK"
fi

echo
echo "🚀 Iniciando Sistema ERP..."
echo "💡 Pressione Ctrl+C para encerrar"
echo

# Iniciar aplicação
python3 main.py

# Verificar se houve erro
if [ $? -ne 0 ]; then
    echo
    echo "❌ Erro ao executar o sistema"
    echo "💡 Verifique os logs para mais detalhes"
fi

echo
echo "👋 Sistema encerrado"
