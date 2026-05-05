# start.ps1 - Iniciador de TextSum Pro para PowerShell
# Ejecutar como: .\start.ps1

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "📝 TEXTSUM PRO - INICIANDO SERVIDOR" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

# Verificar Python
Write-Host "🔍 Verificando Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python no encontrado. Ejecuta install.ps1 primero." -ForegroundColor Red
    Read-Host "Presiona Enter para salir"
    exit 1
}
Write-Host ""

# Verificar dependencias
Write-Host "🔍 Verificando dependencias..." -ForegroundColor Yellow
try {
    python -c "import flask" 2>$null
    if ($LASTEXITCODE -ne 0) { throw "Flask no instalado" }
    Write-Host "✅ Dependencias OK" -ForegroundColor Green
} catch {
    Write-Host "⚠️ Dependencias no instaladas. Ejecutando install.ps1..." -ForegroundColor Yellow
    & .\install.ps1
}
Write-Host ""

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "🚀 INICIANDO SERVIDOR..." -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📍 Servidor disponible en: http://localhost:5000" -ForegroundColor Green
Write-Host "📍 Para detener: presiona CTRL + C" -ForegroundColor Yellow
Write-Host ""
Write-Host "======================================================================" -ForegroundColor Cyan

python app.py

Read-Host "Presiona Enter para salir"