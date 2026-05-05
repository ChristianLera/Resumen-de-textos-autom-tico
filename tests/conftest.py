"""
Configuración común para todas las pruebas
"""

import os
import sys
import pytest

# Añadir el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def pytest_configure(config):
    """Configuración de pytest"""
    config.addinivalue_line(
        "markers", "slow: marca pruebas que son lentas"
    )
    config.addinivalue_line(
        "markers", "network: pruebas que requieren conexión a internet"
    )


@pytest.fixture
def sample_text():
    """Texto de ejemplo para pruebas"""
    return """
    La inteligencia artificial está transformando radicalmente la forma en que vivimos y trabajamos.
    Desde asistentes virtuales hasta sistemas de diagnóstico médico, la IA está presente en múltiples
    aspectos de nuestra vida cotidiana. Los avances en aprendizaje profundo y redes neuronales han
    permitido crear sistemas capaces de reconocer imágenes, traducir idiomas y generar texto con
    una calidad sorprendente. Sin embargo, también existen desafíos éticos importantes relacionados
    con la privacidad, el sesgo algorítmico y el impacto en el empleo. Es fundamental desarrollar
    una IA responsable que beneficie a toda la humanidad.
    """


@pytest.fixture
def sample_url():
    """URL de ejemplo para pruebas"""
    return "https://www.example.com"


def pytest_report_header(config):
    """Encabezado del reporte de pruebas"""
    return f"TextSum Pro - Suite de pruebas"
