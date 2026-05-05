# install.ps1 - Instalador de TextSum Pro para PowerShell
# Ejecutar como: .\install.ps1
# Si da error de ejecución, primero ejecutar: Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "📦 TEXTSUM PRO - INSTALADOR DE DEPENDENCIAS" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

# Verificar Python
Write-Host "🔍 Verificando Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python no encontrado. Por favor instala Python 3.8 o superior." -ForegroundColor Red
    Write-Host "   Descarga desde: https://www.python.org/downloads/" -ForegroundColor Yellow
    Read-Host "Presiona Enter para salir"
    exit 1
}
Write-Host ""

# Verificar pip
Write-Host "🔍 Verificando pip..." -ForegroundColor Yellow
try {
    $pipVersion = pip --version 2>&1
    Write-Host "✅ $pipVersion" -ForegroundColor Green
} catch {
    Write-Host "⚠️ Pip no encontrado. Instalando pip..." -ForegroundColor Yellow
    python -m ensurepip --upgrade
}
Write-Host ""

# Instalar dependencias
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "📦 Instalando dependencias principales..." -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
pip install flask transformers torch beautifulsoup4 requests nltk sumy PyPDF2 reportlab werkzeug python-dotenv

Write-Host ""
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "📦 Instalando dependencias para pruebas..." -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
pip install pytest pytest-cov pytest-timeout pytest-mock requests-mock

Write-Host ""
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "📦 Instalando dependencias opcionales..." -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
pip install newspaper3k rouge-score numpy lxml html5lib

Write-Host ""
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "🔧 Configurando NLTK..." -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
python -c "import nltk; nltk.download('punkt', quiet=True); nltk.download('punkt_tab', quiet=True); print('✅ NLTK datos descargados')"

Write-Host ""
Write-Host "======================================================================" -ForegroundColor Green
Write-Host "✅ INSTALACION COMPLETADA" -ForegroundColor Green
Write-Host "======================================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Para iniciar la aplicacion, ejecuta: .\start.ps1" -ForegroundColor Yellow
Write-Host ""
Read-Host "Presiona Enter para salir"