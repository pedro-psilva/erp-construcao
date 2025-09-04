@echo off
title Sistema ERP - Inicializador
echo.
echo ========================================
echo    Sistema ERP - Inicializador
echo ========================================
echo.

REM Verificar se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python não encontrado!
    echo 💡 Instale Python 3.8+ e tente novamente
    pause
    exit /b 1
)

echo ✅ Python encontrado
echo.

REM Verificar se estamos no diretório correto
if not exist "main.py" (
    echo ❌ Arquivo main.py não encontrado!
    echo 💡 Execute este script no diretório do projeto
    pause
    exit /b 1
)

echo ✅ Arquivos do projeto encontrados
echo.

REM Verificar dependências
echo 🔍 Verificando dependências...
python -c "import customtkinter, openpyxl, reportlab" >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Algumas dependências estão faltando
    echo 💡 Instalando dependências...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ❌ Erro ao instalar dependências
        pause
        exit /b 1
    )
    echo ✅ Dependências instaladas
) else (
    echo ✅ Dependências OK
)

echo.
echo 🚀 Iniciando Sistema ERP...
echo 💡 Pressione Ctrl+C para encerrar
echo.

REM Iniciar aplicação
python main.py

REM Verificar se houve erro
if errorlevel 1 (
    echo.
    echo ❌ Erro ao executar o sistema
    echo 💡 Verifique os logs para mais detalhes
    pause
)

echo.
echo 👋 Sistema encerrado
pause
