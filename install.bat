@echo off
title Instalador de TextSum Pro
echo ======================================================================
echo 📦 TEXTSUM PRO - INSTALADOR DE DEPENDENCIAS
echo ======================================================================
echo.

echo 🔍 Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python no encontrado. Por favor instala Python 3.8 o superior.
    echo    Descarga desde: https://www.python.org/downloads/
    pause
    exit /b 1
)
python --version
echo.

echo 🔍 Verificando pip...
pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Pip no encontrado. Instalando pip...
    python -m ensurepip --upgrade
)
pip --version
echo.

echo ======================================================================
echo 📦 Instalando dependencias principales...
echo ======================================================================
pip install flask transformers torch beautifulsoup4 requests nltk sumy PyPDF2 reportlab werkzeug python-dotenv

echo.
echo ======================================================================
echo 📦 Instalando dependencias para pruebas...
echo ======================================================================
pip install pytest pytest-cov pytest-timeout pytest-mock requests-mock

echo.
echo ======================================================================
echo 📦 Instalando dependencias opcionales...
echo ======================================================================
pip install newspaper3k rouge-score numpy lxml html5lib

echo.
echo ======================================================================
echo 🔧 Configurando NLTK...
echo ======================================================================
python -c "import nltk; nltk.download('punkt', quiet=True); nltk.download('punkt_tab', quiet=True); print('✅ NLTK datos descargados')"

echo.
echo ======================================================================
echo ✅ INSTALACION COMPLETADA
echo ======================================================================
echo.
echo Para iniciar la aplicacion, ejecuta: start.bat
echo.
pause