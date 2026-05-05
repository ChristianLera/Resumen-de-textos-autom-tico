"""
Aplicación Flask para Resumen Automático de Textos
Versión COMPLETA con:
- Procesamiento por lotes UNIFICADO (archivos + URLs + textos)
- 9 Modelos de IA
- Carpetas completas
- Comparación de 9 modelos
- Resumen jerárquico
- Exportación a PDF y ZIP
- SIN cola asíncrona
"""

from flask import Flask, render_template, request, jsonify, send_file
from summarizer import TextSummarizer
from web_scraper import WebScraper
import os
import json
from datetime import datetime
import webbrowser
import threading
from werkzeug.utils import secure_filename
import PyPDF2
import io
import time
import glob
import hashlib
import logging
import zipfile
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.urandom(24)
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max

# Carpetas
UPLOAD_FOLDER = 'uploads'
PROCESSING_FOLDER = 'processing'
RESULTS_FOLDER = 'results'
TEMP_FOLDER = 'temp_batch_files'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSING_FOLDER, exist_ok=True)
os.makedirs(RESULTS_FOLDER, exist_ok=True)
os.makedirs(TEMP_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Inicializar summarizer
summarizer = TextSummarizer(modelo_key="bart_cnn")

# ============================================
# GESTOR DE ARCHIVOS TEMPORALES
# ============================================

from datetime import timedelta

class TempFileManager:
    """Gestiona archivos temporales con limpieza automática"""
    
    def __init__(self, temp_dir: str = "temp_batch_files", expiration_hours: int = 24):
        self.temp_dir = temp_dir
        self.expiration_hours = expiration_hours
        self.metadata_file = os.path.join(temp_dir, "metadata.json")
        self._lock = threading.Lock()
        os.makedirs(self.temp_dir, exist_ok=True)
        self.metadata = self._load_metadata()
        self._start_cleanup_thread()
        logger.info(f"✅ TempFileManager: {temp_dir}, expiración: {expiration_hours}h")
    
    def _load_metadata(self) -> dict:
        if os.path.exists(self.metadata_file):
            with open(self.metadata_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"files": {}}
    
    def _save_metadata(self):
        with open(self.metadata_file, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, ensure_ascii=False, indent=2)
    
    def _get_file_hash(self, content: bytes) -> str:
        return hashlib.sha256(content).hexdigest()
    
    def save_file(self, filename: str, content: bytes, original_name: str) -> dict:
        with self._lock:
            file_hash = self._get_file_hash(content)
            
            for file_id, info in self.metadata["files"].items():
                if info.get("hash") == file_hash:
                    info["expires_at"] = (datetime.now() + timedelta(hours=self.expiration_hours)).isoformat()
                    info["last_accessed"] = datetime.now().isoformat()
                    self._save_metadata()
                    return {
                        "file_id": file_id,
                        "file_path": info["file_path"],
                        "is_duplicate": True,
                        "original_name": original_name
                    }
            
            file_id = hashlib.md5(f"{filename}_{time.time()}".encode()).hexdigest()[:12]
            safe_filename = f"{file_id}_{os.path.basename(original_name)}"
            file_path = os.path.join(self.temp_dir, safe_filename)
            
            with open(file_path, 'wb') as f:
                f.write(content)
            
            expires_at = datetime.now() + timedelta(hours=self.expiration_hours)
            
            self.metadata["files"][file_id] = {
                "file_id": file_id,
                "original_name": original_name,
                "file_path": file_path,
                "hash": file_hash,
                "size": len(content),
                "created_at": datetime.now().isoformat(),
                "expires_at": expires_at.isoformat(),
                "last_accessed": datetime.now().isoformat()
            }
            
            self._save_metadata()
            
            return {
                "file_id": file_id,
                "file_path": file_path,
                "is_duplicate": False,
                "size": len(content),
                "expires_at": expires_at.isoformat()
            }
    
    def get_file_path(self, file_id: str):
        file_info = self.metadata["files"].get(file_id)
        if file_info and os.path.exists(file_info["file_path"]):
            file_info["last_accessed"] = datetime.now().isoformat()
            self._save_metadata()
            return file_info["file_path"]
        return None
    
    def cleanup_expired(self):
        with self._lock:
            now = datetime.now()
            expired = []
            for file_id, info in self.metadata["files"].items():
                expires_at = datetime.fromisoformat(info["expires_at"])
                if now > expires_at:
                    expired.append(file_id)
                    if os.path.exists(info["file_path"]):
                        os.remove(info["file_path"])
            
            for file_id in expired:
                del self.metadata["files"][file_id]
            
            if expired:
                self._save_metadata()
                logger.info(f"🧹 Limpieza: {len(expired)} archivos eliminados")
    
    def _start_cleanup_thread(self):
        def cleanup_loop():
            while True:
                time.sleep(3600)
                self.cleanup_expired()
        thread = threading.Thread(target=cleanup_loop, daemon=True)
        thread.start()
    
    def get_stats(self) -> dict:
        total_size = sum(info["size"] for info in self.metadata["files"].values())
        return {
            "total_files": len(self.metadata["files"]),
            "total_size_mb": total_size / (1024 * 1024)
        }

temp_manager = TempFileManager(temp_dir=TEMP_FOLDER, expiration_hours=24)

# ============================================
# FUNCIONES AUXILIARES
# ============================================

def extraer_texto_de_archivo(filepath: str) -> tuple:
    nombre = os.path.basename(filepath)
    extension = nombre.split('.')[-1].lower()
    
    if extension == 'txt':
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read(), nombre
    elif extension == 'pdf':
        texto = []
        with open(filepath, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    texto.append(page_text)
        return '\n'.join(texto), nombre
    else:
        raise ValueError(f"Formato no soportado: {extension}")

def generar_pdf(titulo: str, resumen: str, modelo: str) -> bytes:
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    c.setFont("Helvetica", 16)
    c.drawString(50, height - 50, titulo[:80])
    
    c.setFont("Helvetica", 10)
    c.drawString(50, height - 80, f"Generado con: {modelo}")
    c.drawString(50, height - 95, f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    
    c.setFont("Helvetica", 11)
    y = height - 130
    line_height = 14
    max_width = width - 100
    
    palabras = resumen.split()
    linea = ""
    for palabra in palabras:
        test_linea = linea + " " + palabra if linea else palabra
        if c.stringWidth(test_linea, "Helvetica", 11) <= max_width:
            linea = test_linea
        else:
            c.drawString(50, y, linea)
            y -= line_height
            linea = palabra
            if y < 50:
                c.showPage()
                c.setFont("Helvetica", 11)
                y = height - 50
    
    if linea:
        c.drawString(50, y, linea)
    
    c.save()
    buffer.seek(0)
    return buffer.getvalue()

def guardar_historial(entrada: dict):
    historial = []
    HISTORIAL_FILE = "historial.json"
    if os.path.exists(HISTORIAL_FILE):
        with open(HISTORIAL_FILE, 'r', encoding='utf-8') as f:
            historial = json.load(f)
    historial.insert(0, entrada)
    historial = historial[:100]
    with open(HISTORIAL_FILE, 'w', encoding='utf-8') as f:
        json.dump(historial, f, ensure_ascii=False, indent=2)

# ============================================
# RUTAS DE LA API
# ============================================

@app.route('/')
def index():
    modelos = TextSummarizer.get_modelos_disponibles()
    return render_template('index.html', 
                         modelos=modelos,
                         modelo_actual=summarizer.modelo_key)

@app.route('/resumir', methods=['POST'])
def resumir():
    try:
        data = request.get_json()
        texto = data.get('texto', '')
        modelo = data.get('modelo', summarizer.modelo_key)
        longitud = data.get('longitud', '0.4')
        
        if not texto or len(texto.strip()) < 50:
            return jsonify({"exito": False, "error": "Mínimo 50 caracteres"})
        
        if modelo != summarizer.modelo_key:
            summarizer.cambiar_modelo(modelo)
        
        resultado = summarizer.resumir(texto, longitud)
        
        if resultado.get('exito'):
            guardar_historial({
                "timestamp": datetime.now().isoformat(),
                "tipo": "texto",
                "modelo": resultado.get('modelo'),
                "resumen": resultado.get('resumen')
            })
        
        return jsonify(resultado)
    except Exception as e:
        return jsonify({"exito": False, "error": str(e)}), 500

@app.route('/resumir_url', methods=['POST'])
def resumir_url():
    try:
        data = request.get_json()
        url = data.get('url', '')
        
        if not url:
            return jsonify({"exito": False, "error": "URL no proporcionada"})
        
        scraper = WebScraper()
        resultado_scraper = scraper.extraer_texto(url)
        
        if not resultado_scraper['exito']:
            return jsonify({"exito": False, "error": resultado_scraper['error']})
        
        modelo = data.get('modelo', summarizer.modelo_key)
        longitud = data.get('longitud', '0.4')
        
        if modelo != summarizer.modelo_key:
            summarizer.cambiar_modelo(modelo)
        
        resultado = summarizer.resumir(resultado_scraper['texto'], longitud)
        
        if resultado.get('exito'):
            resultado['titulo'] = resultado_scraper.get('titulo', 'Sin título')
            resultado['url'] = url
            guardar_historial({
                "timestamp": datetime.now().isoformat(),
                "tipo": "url",
                "url": url,
                "resumen": resultado.get('resumen')
            })
        
        return jsonify(resultado)
    except Exception as e:
        return jsonify({"exito": False, "error": str(e)}), 500

@app.route('/procesar_archivo', methods=['POST'])
def procesar_archivo():
    try:
        if 'archivo' not in request.files:
            return jsonify({"exito": False, "error": "No se envió archivo"})
        
        archivo = request.files['archivo']
        if archivo.filename == '':
            return jsonify({"exito": False, "error": "Archivo vacío"})
        
        filename = secure_filename(archivo.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        archivo.save(filepath)
        
        try:
            texto, nombre = extraer_texto_de_archivo(filepath)
        finally:
            if os.path.exists(filepath):
                os.remove(filepath)
        
        if len(texto) < 50:
            return jsonify({"exito": False, "error": "El archivo tiene menos de 50 caracteres"})
        
        modelo = request.form.get('modelo', summarizer.modelo_key)
        longitud = request.form.get('longitud', '0.4')
        
        if modelo != summarizer.modelo_key:
            summarizer.cambiar_modelo(modelo)
        
        resultado = summarizer.resumir(texto, longitud)
        resultado['nombre_archivo'] = filename
        
        return jsonify(resultado)
    except Exception as e:
        return jsonify({"exito": False, "error": str(e)}), 500

@app.route('/resumir_batch', methods=['POST'])
def resumir_batch():
    try:
        data = request.get_json()
        tipo = data.get('tipo', 'textos')
        items = data.get('textos' if tipo == 'textos' else 'urls', [])
        modelo = data.get('modelo', summarizer.modelo_key)
        longitud = data.get('longitud', '0.4')
        
        resultados = []
        scraper = WebScraper()
        
        for i, item in enumerate(items):
            if tipo == 'textos':
                if len(item) >= 50:
                    if modelo != summarizer.modelo_key:
                        summarizer.cambiar_modelo(modelo)
                    resultado = summarizer.resumir(item, longitud)
                    resultado['indice'] = i + 1
                    resultados.append(resultado)
            else:
                texto_data = scraper.extraer_texto(item)
                if texto_data['exito']:
                    if modelo != summarizer.modelo_key:
                        summarizer.cambiar_modelo(modelo)
                    resultado = summarizer.resumir(texto_data['texto'], longitud)
                    resultado['indice'] = i + 1
                    resultado['url'] = item
                    resultados.append(resultado)
        
        return jsonify({"exito": True, "resultados": resultados, "total": len(resultados)})
    except Exception as e:
        return jsonify({"exito": False, "error": str(e)}), 500

@app.route('/batch/subir_archivos', methods=['POST'])
def batch_subir_archivos():
    try:
        if 'files' not in request.files:
            return jsonify({"exito": False, "error": "No se enviaron archivos"})
        
        files = request.files.getlist('files')
        resultados = []
        
        for file in files:
            if file.filename == '':
                continue
            
            extension = file.filename.split('.')[-1].lower()
            if extension not in ['txt', 'pdf']:
                resultados.append({
                    "nombre": file.filename,
                    "exito": False,
                    "error": f"Formato no soportado. Solo TXT y PDF"
                })
                continue
            
            file.seek(0, 2)
            size = file.tell()
            file.seek(0)
            
            if size > 50 * 1024 * 1024:
                resultados.append({
                    "nombre": file.filename,
                    "exito": False,
                    "error": f"Archivo demasiado grande: {size/(1024*1024):.1f}MB (máx 50MB)"
                })
                continue
            
            content = file.read()
            temp_info = temp_manager.save_file(file.filename, content, file.filename)
            
            resultados.append({
                "nombre": file.filename,
                "exito": True,
                "file_id": temp_info["file_id"],
                "size_mb": size / (1024 * 1024),
                "is_duplicate": temp_info.get("is_duplicate", False)
            })
        
        return jsonify({
            "exito": True,
            "archivos": resultados,
            "subidos": len([r for r in resultados if r["exito"]])
        })
    except Exception as e:
        logger.error(f"Error en batch_subir_archivos: {e}")
        return jsonify({"exito": False, "error": str(e)}), 500


@app.route('/batch/procesar_unificado', methods=['POST'])
def batch_procesar_unificado():
    try:
        data = request.get_json()
        archivos = data.get('archivos', [])
        urls = data.get('urls', [])
        textos = data.get('textos', [])
        modelo = data.get('modelo', summarizer.modelo_key)
        longitud = data.get('longitud', '0.4')
        
        items = []
        
        for archivo in archivos:
            items.append({
                "tipo": "archivo",
                "file_id": archivo['file_id'],
                "nombre": archivo['nombre']
            })
        
        for url in urls:
            items.append({
                "tipo": "url",
                "contenido": url,
                "nombre": url[:50] + ("..." if len(url) > 50 else "")
            })
        
        for texto in textos:
            if len(texto) >= 50:
                items.append({
                    "tipo": "texto",
                    "contenido": texto,
                    "nombre": texto[:50] + ("..." if len(texto) > 50 else "")
                })
        
        if not items:
            return jsonify({"exito": False, "error": "No hay items para procesar"})
        
        resultados = []
        scraper = WebScraper()
        
        for idx, item in enumerate(items):
            try:
                start_time = time.time()
                
                if item['tipo'] == 'archivo':
                    file_path = temp_manager.get_file_path(item['file_id'])
                    if not file_path:
                        resultados.append({
                            "indice": idx + 1, "tipo": "archivo", "nombre": item['nombre'],
                            "exito": False, "error": "Archivo no encontrado"
                        })
                        continue
                    
                    texto, _ = extraer_texto_de_archivo(file_path)
                    
                    if len(texto) < 50:
                        resultados.append({
                            "indice": idx + 1, "tipo": "archivo", "nombre": item['nombre'],
                            "exito": False, "error": "El archivo tiene menos de 50 caracteres"
                        })
                        continue
                    
                    if modelo != summarizer.modelo_key:
                        summarizer.cambiar_modelo(modelo)
                    
                    resultado = summarizer.resumir(texto, longitud)
                    resultado["indice"] = idx + 1
                    resultado["tipo"] = "archivo"
                    resultado["nombre"] = item['nombre']
                    resultado["tiempo"] = round(time.time() - start_time, 2)
                    resultados.append(resultado)
                
                elif item['tipo'] == 'url':
                    texto_data = scraper.extraer_texto(item['contenido'])
                    
                    if not texto_data['exito']:
                        resultados.append({
                            "indice": idx + 1, "tipo": "url", "nombre": item['nombre'],
                            "exito": False, "error": texto_data['error']
                        })
                        continue
                    
                    if modelo != summarizer.modelo_key:
                        summarizer.cambiar_modelo(modelo)
                    
                    resultado = summarizer.resumir(texto_data['texto'], longitud)
                    resultado["indice"] = idx + 1
                    resultado["tipo"] = "url"
                    resultado["nombre"] = item['nombre']
                    resultado["titulo"] = texto_data.get('titulo', 'Sin título')
                    resultado["tiempo"] = round(time.time() - start_time, 2)
                    resultados.append(resultado)
                
                elif item['tipo'] == 'texto':
                    if modelo != summarizer.modelo_key:
                        summarizer.cambiar_modelo(modelo)
                    
                    resultado = summarizer.resumir(item['contenido'], longitud)
                    resultado["indice"] = idx + 1
                    resultado["tipo"] = "texto"
                    resultado["nombre"] = item['nombre']
                    resultado["tiempo"] = round(time.time() - start_time, 2)
                    resultados.append(resultado)
                
            except Exception as e:
                resultados.append({
                    "indice": idx + 1, "tipo": item.get('tipo', 'desconocido'),
                    "nombre": item.get('nombre', 'Desconocido'),
                    "exito": False, "error": str(e)
                })
        
        exitosos = sum(1 for r in resultados if r.get('exito'))
        
        return jsonify({
            "exito": True,
            "resultados": resultados,
            "total": len(resultados),
            "exitosos": exitosos,
            "fallidos": len(resultados) - exitosos
        })
        
    except Exception as e:
        logger.error(f"Error en batch_procesar_unificado: {e}")
        return jsonify({"exito": False, "error": str(e)}), 500


@app.route('/exportar_pdf', methods=['POST'])
def exportar_pdf():
    try:
        data = request.get_json()
        titulo = data.get('titulo', 'Resumen')
        resumen = data.get('resumen', '')
        modelo = data.get('modelo', '')
        
        pdf_bytes = generar_pdf(titulo, resumen, modelo)
        
        return send_file(
            io.BytesIO(pdf_bytes),
            as_attachment=True,
            download_name=f"resumen_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
            mimetype='application/pdf'
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/exportar_batch_zip', methods=['POST'])
def exportar_batch_zip():
    try:
        data = request.get_json()
        resumenes = data.get('resumenes', [])
        
        if not resumenes:
            return jsonify({"exito": False, "error": "No hay resúmenes para exportar"}), 400
        
        zip_buffer = io.BytesIO()
        
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for i, res in enumerate(resumenes):
                titulo = res.get('nombre', f'Resumen_{i+1}')
                modelo = res.get('modelo', 'Desconocido')
                resumen_texto = res.get('resumen', '')
                
                pdf_bytes = generar_pdf(titulo, resumen_texto, modelo)
                nombre_archivo = f"resumen_{i+1}_{titulo.replace('/', '_')[:30]}.pdf"
                zip_file.writestr(nombre_archivo, pdf_bytes)
        
        zip_buffer.seek(0)
        
        return send_file(
            zip_buffer,
            as_attachment=True,
            download_name=f"resumenes_lote_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip",
            mimetype='application/zip'
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/resumir_jerarquico', methods=['POST'])
def resumir_jerarquico():
    """Genera resúmenes en múltiples niveles: 20%, 30%, 40%, 50%, 60%, 70%, 80%"""
    try:
        data = request.get_json()
        texto = data.get('texto', '')
        modelo = data.get('modelo', summarizer.modelo_key)
        # Niveles permitidos: todos los porcentajes de 20 a 80 en pasos de 10
        niveles = data.get('niveles', ['0.2', '0.3', '0.4', '0.5', '0.6', '0.7', '0.8'])
        
        if not texto or len(texto) < 100:
            return jsonify({"exito": False, "error": "El texto debe tener al menos 100 caracteres"})
        
        if modelo != summarizer.modelo_key:
            summarizer.cambiar_modelo(modelo)
        
        resultados = {}
        nombres_niveles = {
            '0.2': '20% (Muy corto)',
            '0.3': '30%',
            '0.4': '40% (Recomendado)',
            '0.5': '50%',
            '0.6': '60% (Largo)',
            '0.7': '70%',
            '0.8': '80% (Muy largo)'
        }
        
        for nivel in niveles:
            resultado = summarizer.resumir(texto, nivel)
            if resultado.get('exito'):
                resultados[nivel] = {
                    'resumen': resultado['resumen'],
                    'compresion': resultado['compresion'],
                    'longitud_resumen': len(resultado['resumen']),
                    'nombre': nombres_niveles.get(nivel, f"{int(float(nivel)*100)}%")
                }
            else:
                resultados[nivel] = {
                    'exito': False,
                    'error': resultado.get('error', 'Error desconocido'),
                    'nombre': nombres_niveles.get(nivel, f"{int(float(nivel)*100)}%")
                }
        
        # Calcular estadísticas
        exitosos = sum(1 for r in resultados.values() if r.get('exito'))
        
        return jsonify({
            "exito": True,
            "niveles": resultados,
            "modelo": modelo,
            "total_niveles": len(niveles),
            "exitosos": exitosos,
            "texto_original_longitud": len(texto)
        })
    except Exception as e:
        logger.error(f"Error en resumir_jerarquico: {e}")
        return jsonify({"exito": False, "error": str(e)}), 500

@app.route('/procesar_carpeta', methods=['POST'])
def procesar_carpeta():
    try:
        data = request.get_json()
        carpeta_path = data.get('carpeta_path', '')
        modelo = data.get('modelo', summarizer.modelo_key)
        longitud = data.get('longitud', '0.4')
        
        if not carpeta_path or not os.path.exists(carpeta_path):
            return jsonify({"exito": False, "error": "Carpeta no válida"})
        
        archivos = glob.glob(f"{carpeta_path}/**/*.txt", recursive=True)
        archivos.extend(glob.glob(f"{carpeta_path}/**/*.pdf", recursive=True))
        
        resultados = []
        for i, archivo_path in enumerate(archivos[:50]):
            try:
                texto, nombre = extraer_texto_de_archivo(archivo_path)
                if len(texto) >= 50:
                    if modelo != summarizer.modelo_key:
                        summarizer.cambiar_modelo(modelo)
                    resultado = summarizer.resumir(texto, longitud)
                    resultado['archivo'] = nombre
                    resultado['indice'] = i + 1
                    resultados.append(resultado)
            except Exception as e:
                resultados.append({
                    'exito': False, 'archivo': os.path.basename(archivo_path),
                    'error': str(e), 'indice': i + 1
                })
        
        return jsonify({"exito": True, "resultados": resultados, "total": len(resultados)})
    except Exception as e:
        return jsonify({"exito": False, "error": str(e)}), 500

# ============================================
# COMPARAR 9 MODELOS (CORREGIDO)
# ============================================
# ============================================
# COMPARAR 9 MODELOS (CON PROPORCIÓN)
# ============================================
@app.route('/comparar', methods=['POST'])
def comparar_modelos():
    """Compara los 9 modelos disponibles en el mismo texto con la proporción seleccionada"""
    try:
        data = request.get_json()
        texto = data.get('texto', '')
        longitud = data.get('longitud', '0.4')  # Proporción seleccionada por el usuario
        
        if not texto or len(texto) < 100:
            return jsonify({"exito": False, "error": "El texto debe tener al menos 100 caracteres"})
        
        # Los 9 modelos completos
        modelos = [
            'bart_cnn',
            'pegasus', 
            't5_base',
            't5_small',
            'textrank',
            'long_t5',
            'led_large',
            'bigbird_pegasus',
            'gpt2'
        ]
        
        nombres_modelos = {
            'bart_cnn': '🎯 BART-Large-CNN',
            'pegasus': '🌟 Pegasus-CNN',
            't5_base': '📊 T5-Base',
            't5_small': '⚡ T5-Small',
            'textrank': '📋 TextRank',
            'long_t5': '📖 LongT5',
            'led_large': '📑 LED-Large',
            'bigbird_pegasus': '🦜 BigBird-Pegasus',
            'gpt2': '🤖 GPT-2'
        }
        
        resultados = {}
        modelo_original = summarizer.modelo_key
        
        # Calcular porcentaje para mostrar
        porcentaje = round(float(longitud) * 100)
        logger.info(f"Comparando {len(modelos)} modelos con {porcentaje}% de proporción")
        
        for modelo in modelos:
            try:
                if modelo != summarizer.modelo_key:
                    summarizer.cambiar_modelo(modelo)
                
                resultado = summarizer.resumir(texto, longitud)
                
                if resultado.get('exito'):
                    resultados[nombres_modelos[modelo]] = {
                        'exito': True,
                        'resumen': resultado['resumen'],
                        'compresion': resultado['compresion'],
                        'longitud_original': resultado.get('longitud_original', len(texto)),
                        'longitud_resumen': resultado.get('longitud_resumen', len(resultado['resumen'])),
                        'proporcion_aplicada': f"{porcentaje}%"
                    }
                else:
                    resultados[nombres_modelos[modelo]] = {
                        'exito': False,
                        'error': resultado.get('error', 'Error desconocido')
                    }
            except Exception as e:
                logger.error(f"Error con modelo {modelo}: {e}")
                resultados[nombres_modelos[modelo]] = {
                    'exito': False,
                    'error': str(e)
                }
        
        # Restaurar modelo original
        if modelo_original != summarizer.modelo_key:
            summarizer.cambiar_modelo(modelo_original)
        
        return jsonify({
            "exito": True,
            "resultados": resultados,
            "total_modelos": len(modelos),
            "modelos_exitosos": sum(1 for r in resultados.values() if r.get('exito')),
            "proporcion_aplicada": f"{porcentaje}%"
        })
        
    except Exception as e:
        logger.error(f"Error en comparar_modelos: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/modelos', methods=['GET'])
def listar_modelos():
    modelos = TextSummarizer.get_modelos_disponibles()
    return jsonify({"modelos": modelos, "modelo_actual": summarizer.modelo_key})

@app.route('/cambiar_modelo', methods=['POST'])
def cambiar_modelo():
    try:
        data = request.get_json()
        nuevo_modelo = data.get('modelo')
        summarizer.cambiar_modelo(nuevo_modelo)
        return jsonify({"exito": True, "modelo_actual": summarizer.modelo_key})
    except Exception as e:
        return jsonify({"exito": False, "error": str(e)}), 500

@app.route('/historial', methods=['GET'])
def ver_historial():
    historial = []
    HISTORIAL_FILE = "historial.json"
    if os.path.exists(HISTORIAL_FILE):
        with open(HISTORIAL_FILE, 'r', encoding='utf-8') as f:
            historial = json.load(f)
    return jsonify({"historial": historial})

if __name__ == '__main__':
    def abrir_navegador():
        webbrowser.open('http://localhost:5000')
    
    threading.Timer(1.5, abrir_navegador).start()
    
    print("=" * 70)
    print("📝 SISTEMA DE RESUMEN AUTOMÁTICO DE TEXTOS")
    print("=" * 70)
    print(f"📍 Servidor: http://localhost:5000")
    print(f"🎯 Modelo: {summarizer.modelo_info['nombre']}")
    print(f"📊 Modelos disponibles: {len(TextSummarizer.get_modelos_disponibles())}")
    print("=" * 70)
    print("✨ FUNCIONALIDADES:")
    print("   ✅ Resumen individual (texto/URL/archivo)")
    print("   ✅ Procesamiento por lotes (archivos+URLs+textos)")
    print("   ✅ Resumen jerárquico (múltiples niveles)")
    print("   ✅ Procesamiento de carpetas completas")
    print("   ✅ Comparación de 9 modelos")
    print("   ✅ Exportación a PDF/ZIP/CSV/JSON")
    print("=" * 70)
    
    app.run(debug=True, port=5000, use_reloader=False, threaded=True)
