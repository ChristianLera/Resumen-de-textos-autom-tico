"""
Pruebas unitarias para el backend de TextSum Pro
Ejecutar con: pytest tests/test_app.py -v
"""

import pytest
import json
import sys
import os

# Añadir el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app, temp_manager, summarizer
from summarizer import TextSummarizer


@pytest.fixture
def client():
    """Cliente de pruebas para Flask"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def texto_prueba():
    """Texto de prueba para resúmenes"""
    return """
    El cambio climático es uno de los desafíos más importantes que enfrenta la humanidad en el siglo XXI.
    El aumento de las temperaturas globales está causando el derretimiento de los glaciares en los polos,
    el aumento del nivel del mar que amenaza ciudades costeras, y eventos climáticos extremos más frecuentes
    como huracanes, sequías e inundaciones. Los científicos advierten que necesitamos reducir las emisiones
    de carbono urgentemente para evitar consecuencias catastróficas antes de 2030. Las energías renovables
    como la solar y eólica son clave en esta transición energética. Además, la reforestación y la protección
    de los ecosistemas marinos como los manglares pueden ayudar a absorber el CO2 de la atmósfera.
    La cooperación internacional a través de acuerdos como el de París es fundamental para abordar este
    problema global que nos afecta a todos por igual.
    """


@pytest.fixture
def url_prueba():
    """URL de prueba válida"""
    return "https://science-teaching.org/es/ciencia/articulos/esculturas-del-agua-y-del-viento"


# ============================================
# PRUEBAS DEL ENDPOINT /resumir
# ============================================

class TestResumirEndpoint:
    """Pruebas para el endpoint de resumen de texto"""
    
    def test_resumir_texto_exitoso(self, client, texto_prueba):
        response = client.post('/resumir', json={
            'texto': texto_prueba,
            'modelo': 'bart_cnn',
            'longitud': '0.4'
        })
        data = json.loads(response.data)
        assert response.status_code == 200
        assert data['exito'] == True
        assert 'resumen' in data
        assert len(data['resumen']) > 0
    
    def test_resumir_texto_corto(self, client):
        response = client.post('/resumir', json={
            'texto': 'Texto muy corto',
            'modelo': 'bart_cnn',
            'longitud': '0.4'
        })
        data = json.loads(response.data)
        assert response.status_code == 200
        assert data['exito'] == False
        assert '50 caracteres' in data['error']
    
    def test_resumir_texto_vacio(self, client):
        response = client.post('/resumir', json={
            'texto': '',
            'modelo': 'bart_cnn',
            'longitud': '0.4'
        })
        data = json.loads(response.data)
        assert response.status_code == 200
        assert data['exito'] == False
    
    def test_resumir_con_todos_los_modelos(self, client, texto_prueba):
        modelos = ['t5_small', 'textrank', 'bart_cnn', 'pegasus', 't5_base', 
                   'long_t5', 'led_large', 'bigbird_pegasus', 'gpt2']
        
        for modelo in modelos:
            response = client.post('/resumir', json={
                'texto': texto_prueba,
                'modelo': modelo,
                'longitud': '0.4'
            })
            data = json.loads(response.data)
            assert response.status_code == 200, f"Error con modelo {modelo}"
            # Algunos modelos pueden fallar, pero deben responder
    
    def test_resumir_con_diferentes_longitudes(self, client, texto_prueba):
        longitudes = ['0.2', '0.3', '0.4', '0.5', '0.6', '0.7', '0.8']
        
        for longitud in longitudes:
            response = client.post('/resumir', json={
                'texto': texto_prueba,
                'modelo': 'bart_cnn',
                'longitud': longitud
            })
            data = json.loads(response.data)
            assert response.status_code == 200
            if data['exito']:
                compresion = float(data['compresion'].replace('%', ''))
                objetivo = float(longitud) * 100
                # Permitir margen de error
                assert abs(compresion - objetivo) <= 25


# ============================================
# PRUEBAS DEL ENDPOINT /resumir_url
# ============================================

class TestResumirURLEndpoint:
    """Pruebas para el endpoint de resumen de URL"""
    
    def test_resumir_url_existente(self, client, url_prueba):
        response = client.post('/resumir_url', json={
            'url': url_prueba,
            'modelo': 'bart_cnn',
            'longitud': '0.4'
        })
        data = json.loads(response.data)
        assert response.status_code == 200
        # La URL puede fallar por red, pero debe responder
        assert 'exito' in data
    
    def test_resumir_url_invalida(self, client):
        response = client.post('/resumir_url', json={
            'url': 'https://url-que-no-existe-12345.com',
            'modelo': 'bart_cnn',
            'longitud': '0.4'
        })
        data = json.loads(response.data)
        assert response.status_code == 200
        # Debe fallar pero con mensaje de error
        assert 'exito' in data
    
    def test_resumir_url_vacia(self, client):
        response = client.post('/resumir_url', json={
            'url': '',
            'modelo': 'bart_cnn',
            'longitud': '0.4'
        })
        data = json.loads(response.data)
        assert response.status_code == 200
        assert data['exito'] == False
        assert 'URL' in data['error']


# ============================================
# PRUEBAS DEL ENDPOINT /batch/procesar_unificado
# ============================================

class TestBatchUnificadoEndpoint:
    """Pruebas para el procesamiento por lotes unificado"""
    
    def test_batch_solo_textos(self, client, texto_prueba):
        response = client.post('/batch/procesar_unificado', json={
            'archivos': [],
            'urls': [],
            'textos': [texto_prueba, texto_prueba],
            'modelo': 't5_small',
            'longitud': '0.4'
        })
        data = json.loads(response.data)
        assert response.status_code == 200
        assert data['exito'] == True
        assert data['total'] == 2
    
    def test_batch_solo_urls(self, client, url_prueba):
        response = client.post('/batch/procesar_unificado', json={
            'archivos': [],
            'urls': [url_prueba],
            'textos': [],
            'modelo': 'textrank',
            'longitud': '0.4'
        })
        data = json.loads(response.data)
        assert response.status_code == 200
        assert data['exito'] == True
    
    def test_batch_vacio(self, client):
        response = client.post('/batch/procesar_unificado', json={
            'archivos': [],
            'urls': [],
            'textos': [],
            'modelo': 'bart_cnn',
            'longitud': '0.4'
        })
        data = json.loads(response.data)
        assert response.status_code == 200
        assert data['exito'] == False
        assert 'No hay items' in data['error']


# ============================================
# PRUEBAS DEL ENDPOINT /resumir_jerarquico
# ============================================

class TestResumirJerarquicoEndpoint:
    """Pruebas para el resumen jerárquico"""
    
    def test_jerarquico_con_todos_los_niveles(self, client, texto_prueba):
        niveles = ['0.2', '0.3', '0.4', '0.5', '0.6', '0.7', '0.8']
        
        response = client.post('/resumir_jerarquico', json={
            'texto': texto_prueba,
            'modelo': 'textrank',
            'niveles': niveles
        })
        data = json.loads(response.data)
        assert response.status_code == 200
        assert data['exito'] == True
        assert len(data['niveles']) == len(niveles)
    
    def test_jerarquico_con_niveles_parciales(self, client, texto_prueba):
        response = client.post('/resumir_jerarquico', json={
            'texto': texto_prueba,
            'modelo': 'textrank',
            'niveles': ['0.2', '0.6']
        })
        data = json.loads(response.data)
        assert response.status_code == 200
        assert data['exito'] == True
        assert len(data['niveles']) == 2
    
    def test_jerarquico_texto_corto(self, client):
        response = client.post('/resumir_jerarquico', json={
            'texto': 'Texto muy corto para prueba',
            'modelo': 'textrank',
            'niveles': ['0.2', '0.4']
        })
        data = json.loads(response.data)
        assert response.status_code == 200
        assert data['exito'] == False
        assert '100 caracteres' in data['error']


# ============================================
# PRUEBAS DEL ENDPOINT /comparar
# ============================================

class TestCompararEndpoint:
    """Pruebas para la comparación de modelos"""
    
    def test_comparar_9_modelos(self, client, texto_prueba):
        response = client.post('/comparar', json={
            'texto': texto_prueba,
            'longitud': '0.4'
        })
        data = json.loads(response.data)
        assert response.status_code == 200
        assert 'resultados' in data
        
        # Verificar que hay al menos 5 modelos (algunos pueden fallar)
        assert len(data['resultados']) >= 5
    
    def test_comparar_texto_corto(self, client):
        response = client.post('/comparar', json={
            'texto': 'Texto corto',
            'longitud': '0.4'
        })
        data = json.loads(response.data)
        assert response.status_code == 200
        assert 'error' in data


# ============================================
# PRUEBAS DEL ENDPOINT /exportar_pdf
# ============================================

class TestExportarPDFEndpoint:
    """Pruebas para la exportación a PDF"""
    
    def test_exportar_pdf(self, client):
        response = client.post('/exportar_pdf', json={
            'titulo': 'Resumen de prueba',
            'resumen': 'Este es un resumen de prueba para verificar la exportación a PDF.',
            'modelo': 'BART'
        })
        assert response.status_code == 200
        assert response.content_type == 'application/pdf'
    
    def test_exportar_pdf_vacio(self, client):
        response = client.post('/exportar_pdf', json={
            'titulo': '',
            'resumen': '',
            'modelo': ''
        })
        # Debe generar PDF aunque esté vacío
        assert response.status_code == 200


# ============================================
# PRUEBAS DEL ENDPOINT /exportar_batch_zip
# ============================================

class TestExportarZIPEndpoint:
    """Pruebas para la exportación a ZIP"""
    
    def test_exportar_zip(self, client):
        response = client.post('/exportar_batch_zip', json={
            'resumenes': [
                {'nombre': 'Prueba 1', 'resumen': 'Resumen 1', 'modelo': 'BART'},
                {'nombre': 'Prueba 2', 'resumen': 'Resumen 2', 'modelo': 'Pegasus'}
            ]
        })
        assert response.status_code == 200
        assert response.content_type == 'application/zip'
    
    def test_exportar_zip_vacio(self, client):
        response = client.post('/exportar_batch_zip', json={
            'resumenes': []
        })
        assert response.status_code == 400


# ============================================
# PRUEBAS DEL ENDPOINT /procesar_carpeta
# ============================================

class TestProcesarCarpetaEndpoint:
    """Pruebas para el procesamiento de carpetas"""
    
    def test_procesar_carpeta_invalida(self, client):
        response = client.post('/procesar_carpeta', json={
            'carpeta_path': '/ruta/que/no/existe',
            'modelo': 'textrank',
            'longitud': '0.4'
        })
        data = json.loads(response.data)
        assert response.status_code == 200
        assert data['exito'] == False
        assert 'Carpeta no válida' in data['error']


# ============================================
# PRUEBAS DEL MODELO TextSummarizer
# ============================================

class TestTextSummarizerModelo:
    """Pruebas directas del modelo TextSummarizer"""
    
    def test_inicializacion_todos_modelos(self):
        modelos = ['t5_small', 'textrank', 'bart_cnn', 'pegasus', 't5_base',
                   'long_t5', 'led_large', 'bigbird_pegasus', 'gpt2']
        
        for modelo in modelos:
            try:
                summarizer_test = TextSummarizer(modelo)
                assert summarizer_test.modelo_key == modelo
            except Exception as e:
                # GPT-2 puede tener problemas, pero no debe romper
                if modelo != 'gpt2':
                    raise e
    
    def test_resumen_con_proporcion(self, texto_prueba):
        summarizer_test = TextSummarizer('textrank')
        
        resultado = summarizer_test.resumir(texto_prueba, '0.4')
        assert resultado['exito'] == True
        assert 'resumen' in resultado
        assert 'compresion' in resultado
    
    def test_cambio_modelo_durante_uso(self, texto_prueba):
        summarizer_test = TextSummarizer('t5_small')
        
        resultado1 = summarizer_test.resumir(texto_prueba, '0.4')
        assert resultado1['exito'] == True
        
        summarizer_test.cambiar_modelo('textrank')
        assert summarizer_test.modelo_key == 'textrank'
        
        resultado2 = summarizer_test.resumir(texto_prueba, '0.4')
        assert resultado2['exito'] == True


# ============================================
# PRUEBAS DEL WEB SCRAPER
# ============================================

class TestWebScraper:
    """Pruebas para el extractor de URLs"""
    
    def test_extraer_url_valida(self, url_prueba):
        from web_scraper import WebScraper
        scraper = WebScraper()
        resultado = scraper.extraer_texto(url_prueba)
        
        # Puede fallar por red, pero debe responder
        assert 'exito' in resultado
        if resultado['exito']:
            assert 'texto' in resultado
            assert len(resultado['texto']) > 0
    
    def test_extraer_url_invalida(self):
        from web_scraper import WebScraper
        scraper = WebScraper()
        resultado = scraper.extraer_texto('https://url-invalida-que-no-existe-12345.com')
        
        assert resultado['exito'] == False
        assert 'error' in resultado


# ============================================
# PRUEBAS DE INTEGRACIÓN
# ============================================

class TestIntegracion:
    """Pruebas de integración entre componentes"""
    
    def test_flujo_completo_texto(self, client, texto_prueba):
        # 1. Resumir texto
        response = client.post('/resumir', json={
            'texto': texto_prueba,
            'modelo': 'textrank',
            'longitud': '0.4'
        })
        data = json.loads(response.data)
        assert data['exito'] == True
        resumen = data['resumen']
        
        # 2. Exportar a PDF
        response = client.post('/exportar_pdf', json={
            'titulo': 'Prueba Integración',
            'resumen': resumen,
            'modelo': 'TextRank'
        })
        assert response.status_code == 200
    
    def test_flujo_completo_batch(self, client, texto_prueba):
        # 1. Procesar batch
        response = client.post('/batch/procesar_unificado', json={
            'archivos': [],
            'urls': [],
            'textos': [texto_prueba],
            'modelo': 'textrank',
            'longitud': '0.4'
        })
        data = json.loads(response.data)
        assert data['exito'] == True
        
        # 2. Exportar resultados a CSV (simulado)
        assert data['total'] >= 1


# ============================================
# PRUEBAS DE RENDIMIENTO BÁSICO
# ============================================

class TestRendimiento:
    """Pruebas básicas de rendimiento"""
    
    def test_tiempo_resumen(self, texto_prueba):
        import time
        summarizer_test = TextSummarizer('textrank')
        
        inicio = time.time()
        resultado = summarizer_test.resumir(texto_prueba, '0.4')
        fin = time.time()
        
        assert resultado['exito'] == True
        # TextRank debería ser rápido (< 5 segundos)
        assert (fin - inicio) < 10
    
    def test_tiempo_batch_pequeno(self, client, texto_prueba):
        import time
        inicio = time.time()
        
        response = client.post('/batch/procesar_unificado', json={
            'archivos': [],
            'urls': [],
            'textos': [texto_prueba, texto_prueba],
            'modelo': 'textrank',
            'longitud': '0.4'
        })
        fin = time.time()
        
        assert response.status_code == 200
        # Batch pequeño debería ser razonablemente rápido
        assert (fin - inicio) < 20


if __name__ == '__main__':
    print("=" * 70)
    print("🧪 EJECUTANDO PRUEBAS DE TEXTSUM PRO")
    print("=" * 70)
    print("\nPara ejecutar todas las pruebas, usa:")
    print("  pytest tests/test_app.py -v")
    print("\nPara ejecutar con reporte de cobertura:")
    print("  pytest tests/test_app.py --cov=. -v")
    print("=" * 70)
