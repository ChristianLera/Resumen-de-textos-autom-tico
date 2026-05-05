@echo off
title TextSum Pro - Servidor de Resúmenes
echo ======================================================================
echo 📝 TEXTSUM PRO - INICIANDO SERVIDOR
echo ======================================================================
echo.

echo 🔍 Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python no encontrado. Ejecuta install.bat primero.
    pause
    exit /b 1
)
python --version
echo.

echo 🔍 Verificando dependencias...
python -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo ❌ Dependencias no instaladas. Ejecutando install.bat...
    call install.bat
)
echo.

echo ======================================================================
echo 🚀 INICIANDO SERVIDOR...
echo ======================================================================
echo.
echo 📍 Servidor disponible en: http://localhost:5000
echo 📍 Para detener: presiona CTRL + C
echo.
echo ======================================================================

python app.py

pause