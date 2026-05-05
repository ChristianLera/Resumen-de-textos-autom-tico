# run_tests.ps1 - Ejecuta las pruebas

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "🧪 TEXTSUM PRO - EJECUTANDO PRUEBAS" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

python run_tests.py

Write-Host ""
Write-Host "======================================================================" -ForegroundColor Green
Write-Host "✅ PRUEBAS COMPLETADAS" -ForegroundColor Green
Write-Host "======================================================================" -ForegroundColor Green
Read-Host "Presiona Enter para salir"