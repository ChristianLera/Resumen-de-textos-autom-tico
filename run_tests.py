#!/usr/bin/env python
"""
Script para ejecutar todas las pruebas de TextSum Pro
Uso: python run_tests.py
"""

import subprocess
import sys
import os


def run_command(cmd, description):
    """Ejecuta un comando y muestra el resultado"""
    print(f"\n{'=' * 70}")
    print(f"📋 {description}")
    print(f"{'=' * 70}")
    
    result = subprocess.run(cmd, shell=True, capture_output=False)
    return result.returncode


def main():
    print("=" * 70)
    print("🧪 TEXTSUM PRO - SUITE DE PRUEBAS")
    print("=" * 70)
    
    # Verificar que estamos en el directorio correcto
    if not os.path.exists('app.py'):
        print("❌ Error: Ejecuta este script desde el directorio raíz del proyecto")
        sys.exit(1)
    
    # 1. Instalar dependencias de pruebas si es necesario
    print("\n📦 Verificando dependencias...")
    subprocess.run("pip install pytest pytest-cov -q", shell=True)
    
    # 2. Ejecutar pruebas del backend
    exit_code = run_command(
        "pytest tests/test_app.py -v --tb=short",
        "PRUEBAS DEL BACKEND (API y Modelos)"
    )
    
    # 3. Ejecutar pruebas del frontend
    exit_code2 = run_command(
        "pytest tests/test_frontend.py -v",
        "PRUEBAS DEL FRONTEND (Estructura HTML/JS/CSS)"
    )
    
    # 4. Ejecutar con cobertura
    print("\n" + "=" * 70)
    print("📊 REPORTE DE COBERTURA")
    print("=" * 70)
    subprocess.run(
        "pytest tests/ --cov=. --cov-report=term-missing --cov-report=html -v --tb=line",
        shell=True
    )
    
    print("\n" + "=" * 70)
    print("✅ TODAS LAS PRUEBAS COMPLETADAS")
    print("=" * 70)
    print("\n📁 Reporte de cobertura generado en: htmlcov/index.html")
    print("\n💡 Comandos útiles:")
    print("   - Ejecutar solo pruebas de backend: pytest tests/test_app.py -v")
    print("   - Ejecutar solo pruebas de frontend: pytest tests/test_frontend.py -v")
    print("   - Ejecutar prueba específica: pytest tests/test_app.py::TestResumirEndpoint -v")
    print("=" * 70)


if __name__ == '__main__':
    main()
