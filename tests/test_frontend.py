"""
Pruebas para validar la estructura del frontend
No ejecuta JavaScript, pero verifica que las funciones existan en los archivos
"""

import os
import re
import pytest


def get_js_files():
    """Obtiene la lista de archivos JS en static/js/"""
    js_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'js')
    if not os.path.exists(js_dir):
        return []
    return [f for f in os.listdir(js_dir) if f.endswith('.js')]


def get_html_file():
    """Obtiene el archivo index.html"""
    templates_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'templates')
    html_path = os.path.join(templates_dir, 'index.html')
    if os.path.exists(html_path):
        with open(html_path, 'r', encoding='utf-8') as f:
            return f.read()
    return ""


class TestFrontendEstructura:
    """Pruebas de estructura del frontend"""
    
    def test_archivos_js_existen(self):
        """Verifica que todos los archivos JS necesarios existan"""
        archivos_requeridos = [
            'main.js', 'individual.js', 'batch.js', 'hierarchical.js',
            'folder.js', 'compare.js', 'exports.js', 'limpiar.js'
        ]
        
        js_files = get_js_files()
        
        for archivo in archivos_requeridos:
            assert archivo in js_files, f"Falta el archivo: {archivo}"
    
    def test_html_tiene_todas_las_pestanas(self):
        """Verifica que el HTML tenga las 5 pestañas esperadas"""
        html = get_html_file()
        
        pestanas = ['individual', 'batch', 'hierarchical', 'folder', 'compare']
        
        for pestana in pestanas:
            assert f'tab-{pestana}' in html, f"Falta la pestaña: {pestana}"
    
    def test_html_tiene_selector_proporcion_en_todas_pestanas(self):
        """Verifica que todas las pestañas tengan selector de proporción"""
        html = get_html_file()
        
        # Selectores que deben existir
        selectores = [
            'longitudSelect',           # Individual
            'longitudBatchSelect',      # Batch
            'longitudSelectFolder',     # Carpeta
            'longitudCompareSelect'     # Comparar
        ]
        
        for selector in selectores:
            assert selector in html, f"Falta el selector: {selector}"
    
    def test_html_tiene_9_modelos_en_selectores(self):
        """Verifica que los selectores tengan los 9 modelos"""
        html = get_html_file()
        
        modelos = [
            't5_small', 'textrank', 'bart_cnn', 'pegasus', 't5_base',
            'long_t5', 'led_large', 'bigbird_pegasus', 'gpt2'
        ]
        
        # Verificar en el selector de batch
        for modelo in modelos:
            assert modelo in html, f"Falta el modelo {modelo} en el HTML"
    
    def test_html_tiene_checkboxes_jerarquicos(self):
        """Verifica que la pestaña jerárquica tenga los 7 checkboxes"""
        html = get_html_file()
        
        niveles = ['0.2', '0.3', '0.4', '0.5', '0.6', '0.7', '0.8']
        
        for nivel in niveles:
            assert f'value="{nivel}"' in html, f"Falta el nivel {nivel} en checkboxes"
    
    def test_html_tiene_boton_exportar_zip_jerarquico(self):
        """Verifica que exista el botón de exportar ZIP en jerárquico"""
        html = get_html_file()
        assert 'exportarJerarquicoZipBtn' in html
        assert 'Exportar todos los niveles a ZIP' in html
    
    def test_html_tiene_botones_limpiar(self):
        """Verifica que todas las pestañas tengan botón limpiar"""
        html = get_html_file()
        
        funciones_limpiar = [
            'limpiarIndividual()',
            'limpiarLotes()',
            'limpiarJerarquico()',
            'limpiarCarpeta()',
            'limpiarComparar()'
        ]
        
        for funcion in funciones_limpiar:
            assert funcion in html, f"Falta botón limpiar con: {funcion}"


class TestFrontendJavaScript:
    """Pruebas de las funciones JavaScript"""
    
    def test_batch_js_tiene_funciones_principales(self):
        """Verifica que batch.js tenga las funciones necesarias"""
        js_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'js')
        batch_path = os.path.join(js_dir, 'batch.js')
        
        if os.path.exists(batch_path):
            with open(batch_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            funciones = [
                'procesarBatch',
                'cancelarBatch',
                'limpiarBatch',
                'inicializarBatchUnificado',
                'exportarBatchCSV',
                'exportarBatchJSON',
                'exportarBatchZIP'
            ]
            
            for func in funciones:
                assert f'function {func}' in content or f'async function {func}' in content, f"Falta función: {func}"
    
    def test_hierarchical_js_tiene_funciones_principales(self):
        """Verifica que hierarchical.js tenga las funciones necesarias"""
        js_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'js')
        hier_path = os.path.join(js_dir, 'hierarchical.js')
        
        if os.path.exists(hier_path):
            with open(hier_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            funciones = [
                'resumirJerarquico',
                'limpiarJerarquico',
                'exportarJerarquicoZIP',
                'seleccionarTodosLosNiveles',
                'seleccionarNivelesDefault'
            ]
            
            for func in funciones:
                assert f'function {func}' in content or f'async function {func}' in content, f"Falta función: {func}"
    
    def test_compare_js_tiene_funcion_principal(self):
        """Verifica que compare.js tenga la función principal"""
        js_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'js')
        compare_path = os.path.join(js_dir, 'compare.js')
        
        if os.path.exists(compare_path):
            with open(compare_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            assert 'compararTodosModelos' in content
    
    def test_limpiar_js_tiene_todas_las_funciones(self):
        """Verifica que limpiar.js tenga todas las funciones de limpieza"""
        js_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'js')
        limpiar_path = os.path.join(js_dir, 'limpiar.js')
        
        if os.path.exists(limpiar_path):
            with open(limpiar_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            funciones = [
                'limpiarIndividual',
                'limpiarLotes',
                'limpiarJerarquico',
                'limpiarCarpeta',
                'limpiarComparar',
                'limpiarResultadosGlobales'
            ]
            
            for func in funciones:
                assert f'function {func}' in content, f"Falta función: {func}"


class TestFrontendEstilos:
    """Pruebas de estilos CSS"""
    
    def test_css_existe(self):
        """Verifica que el archivo CSS existe"""
        css_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'css')
        css_path = os.path.join(css_dir, 'style.css')
        
        assert os.path.exists(css_path), "Falta el archivo style.css"
    
    def test_css_tiene_clases_necesarias(self):
        """Verifica que el CSS tenga las clases necesarias"""
        css_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'css')
        css_path = os.path.join(css_dir, 'style.css')
        
        if os.path.exists(css_path):
            with open(css_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            clases = [
                '.drop-zone',
                '.file-list-container',
                '.file-list-item',
                '.batch-textarea',
                '.result-badge',
                '.result-title',
                '.result-text'
            ]
            
            for clase in clases:
                assert clase in content, f"Falta clase CSS: {clase}"
