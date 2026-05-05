# 📝 TextSum Pro - Sistema de Resumen Automático de Textos con IA

## 📋 Tabla de Contenidos
- [Descripción General](#descripción-general)
- [Características Principales](#características-principales)
- [Arquitectura del Sistema](#arquitectura-del-sistema)
- [Modelos de IA Incluidos](#modelos-de-ia-incluidos)
- [Instalación](#instalación)
- [Guía de Uso](#guía-de-uso)
- [Estructura del Proyecto](#estructura-del-proyecto)
- [API Endpoints](#api-endpoints)
- [Sistema de Pruebas](#sistema-de-pruebas)
- [Funcionamiento Interno](#funcionamiento-interno)
- [Solución de Problemas](#solución-de-problemas)
- [Requisitos Técnicos](#requisitos-técnicos)
- [Licencia](#licencia)

---

## 🎯 Descripción General

**TextSum Pro** es una aplicación web profesional de resumen automático de textos que utiliza **9 modelos diferentes de inteligencia artificial**, incluyendo transformers de última generación (BART, Pegasus, T5) y métodos extractivos (TextRank). La aplicación permite generar resúmenes con proporciones exactas del texto original (desde 20% hasta 80%) a través de una interfaz moderna e intuitiva.

### ¿Qué hace diferente a TextSum Pro?

| Característica | TextSum Pro | Otras soluciones |
|----------------|-------------|------------------|
| Proporción exacta del resumen | ✅ Sí (20%-80% ajustable) | ❌ Generalmente fijo |
| 9 modelos diferentes | ✅ Sí | ❌ 1-2 modelos máximo |
| Resumen jerárquico | ✅ Sí (7 niveles simultáneos) | ❌ No |
| Procesamiento por lotes | ✅ Sí (archivos+URLs+textos) | ❌ Limitado |
| Comparativa de modelos | ✅ Sí | ❌ No |
| Exportación múltiple | ✅ PDF/ZIP/CSV/JSON | ❌ Solo PDF |
| Interfaz drag & drop | ✅ Sí | ❌ No |

---

## ✨ Características Principales

### 1. Resumen Individual
- **Entrada de texto directo** - Pega cualquier texto y obtén un resumen inteligente
- **Extracción de URLs** - Resume artículos web completos automáticamente
- **Carga de archivos** - Soporta archivos TXT y PDF (hasta 50MB)
- **Selección de modelo** - Elige entre 9 modelos según calidad/velocidad
- **Proporción ajustable** - Controla exactamente qué porcentaje del original quieres (20% a 80%)

### 2. Procesamiento por Lotes (Unificado)
- **Drag & Drop** - Arrastra múltiples archivos PDF/TXT
- **URLs en lote** - Añade URLs línea por línea
- **Textos en lote** - Procesa múltiples textos simultáneamente
- **Todo en uno** - Mezcla archivos, URLs y textos en un mismo lote
- **Progreso en tiempo real** - Barra de progreso y estadísticas
- **Cancelación** - Puedes cancelar el procesamiento en cualquier momento

### 3. Resumen Jerárquico
- **Múltiples niveles simultáneos** - Genera resúmenes en 7 proporciones diferentes (20%, 30%, 40%, 50%, 60%, 70%, 80%)
- **Selección flexible** - Elige solo los niveles que necesitas
- **Exportación ZIP** - Descarga todos los niveles en un solo archivo ZIP

### 4. Procesamiento de Carpeta Completa
- **Escaneo recursivo** - Procesa todos los TXT y PDF de una carpeta
- **Límite de 50 archivos** - Para rendimiento óptimo
- **Resultados consolidados** - Todos los resúmenes en un solo lugar

### 5. Comparación de 9 Modelos
- **Mismo texto, múltiples modelos** - Compara resultados lado a lado
- **Misma proporción** - Todos los modelos aplican el mismo porcentaje
- **Métrica de compresión** - Muestra exactamente qué porcentaje obtuvo cada modelo

### 6. Exportaciones
- **PDF** - Exporta cualquier resumen a PDF profesional
- **CSV** - Exporta resultados de lote a CSV
- **JSON** - Exporta resultados para integración
- **ZIP** - Exporta múltiples resúmenes como PDFs en un ZIP

---

## 🏗️ Arquitectura del Sistema

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND (Flask Templates)              │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐   │
│  │Individual│ │  Batch  │ │Jerárquico│ │ Carpeta │ │Comparar │   │
│  └────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘   │
│       │           │           │           │           │          │
│       └───────────┴───────────┴───────────┴───────────┘          │
│                          │                                        │
│                    [JavaScript/CSS]                              │
└──────────────────────────┬──────────────────────────────────────┘
                           │ HTTP/JSON
┌──────────────────────────▼──────────────────────────────────────┐
│                         BACKEND (Flask)                          │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │                    API Endpoints                            │ │
│  │  /resumir │ /resumir_url │ /procesar_archivo │ /comparar   │ │
│  │  /batch/* │ /resumir_jerarquico │ /procesar_carpeta         │ │
│  └────────────────────────────────────────────────────────────┘ │
│                           │                                       │
│  ┌────────────────────────▼───────────────────────────────────┐ │
│  │              TextSummarizer (Clase Principal)               │ │
│  │  ┌─────────────────────────────────────────────────────┐   │ │
│  │  │           9 Modelos de IA                            │   │ │
│  │  │  BART │ Pegasus │ T5-Base │ T5-Small │ TextRank      │   │ │
│  │  │  LongT5 │ LED-Large │ BigBird │ GPT-2                │   │ │
│  │  └─────────────────────────────────────────────────────┘   │ │
│  └────────────────────────────────────────────────────────────┘ │
│                           │                                       │
│  ┌────────────────────────▼───────────────────────────────────┐ │
│  │              Componentes Auxiliares                         │ │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐   │ │
│  │  │WebScraper│ │TempManager│ │PDFGen    │ │ZIP Generator │   │ │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────────┘   │ │
│  └────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

### Flujo de Datos

1. **Usuario** interactúa con la interfaz web
2. **JavaScript** envía peticiones AJAX al backend Flask
3. **Flask** procesa la petición y llama al `TextSummarizer`
4. **TextSummarizer** selecciona el modelo apropiado y genera el resumen
5. **Resultado** se devuelve en JSON y se muestra en la interfaz
6. **Exportación** genera PDF/ZIP bajo demanda

---

## 🤖 Modelos de IA Incluidos

### Modelos Abstractivos (Generan texto nuevo)

| Modelo | ID interno | Calidad ⭐ | Velocidad | Contexto | Descripción |
|--------|------------|-----------|-----------|----------|-------------|
| **BART-Large-CNN** | `bart_cnn` | 5/5 | Media | 1024 tokens | Excelente balance calidad/velocidad |
| **Pegasus-CNN** | `pegasus` | 5/5 | Lenta | 1024 tokens | Calidad excepcional, más lento |
| **T5-Base** | `t5_base` | 4/5 | Media | 512 tokens | Buen balance |
| **T5-Small** | `t5_small` | 3/5 | Rápida | 512 tokens | Muy rápido, calidad aceptable |
| **LongT5** | `long_t5` | 4/5 | Media | 4096 tokens | Ideal para textos muy largos |
| **LED-Large** | `led_large` | 4/5 | Media | 16384 tokens | Máximo contexto (16k tokens) |
| **BigBird-Pegasus** | `bigbird_pegasus` | 4/5 | Media | 4096 tokens | Bueno para textos largos |

### Modelos Extractivos (Seleccionan frases del original)

| Modelo | ID interno | Calidad ⭐ | Velocidad | Contexto | Descripción |
|--------|------------|-----------|-----------|----------|-------------|
| **TextRank** | `textrank` | 3/5 | Muy rápida | Ilimitado | Sin GPU, sin límite de texto |

### Modelos Generativos

| Modelo | ID interno | Calidad ⭐ | Velocidad | Descripción |
|--------|------------|-----------|-----------|-------------|
| **GPT-2** | `gpt2` | 3/5 | Lenta | Generativo experimental |

### Comparativa de Rendimiento

```
Velocidad (ítems por minuto):
├── TextRank:     ⚡⚡⚡⚡⚡ (30-60 ítems/min)
├── T5-Small:     ⚡⚡⚡⚡   (15-20 ítems/min)
├── T5-Base:      ⚡⚡⚡     (8-12 ítems/min)
├── BART:         ⚡⚡⚡     (6-10 ítems/min)
├── LongT5:       ⚡⚡       (4-6 ítems/min)
├── LED-Large:    ⚡⚡       (4-6 ítems/min)
├── BigBird:      ⚡⚡       (4-6 ítems/min)
├── Pegasus:      ⚡         (3-4 ítems/min)
└── GPT-2:        ⚡         (3-4 ítems/min)

Calidad del resumen:
├── Pegasus:      ⭐⭐⭐⭐⭐
├── BART:         ⭐⭐⭐⭐⭐
├── LED-Large:    ⭐⭐⭐⭐
├── LongT5:       ⭐⭐⭐⭐
├── BigBird:      ⭐⭐⭐⭐
├── T5-Base:      ⭐⭐⭐⭐
├── T5-Small:     ⭐⭐⭐
├── GPT-2:        ⭐⭐⭐
└── TextRank:     ⭐⭐⭐
```

---

## 💻 Instalación

### Windows

#### Opción 1 - Usando los scripts automáticos (Recomendado)

```batch
# Abre PowerShell o CMD como administrador
# 1. Instalar dependencias
install.bat          # o .\install.ps1

# 2. Iniciar la aplicación
start.bat            # o .\start.ps1
```

#### Opción 2 - Instalación manual

```batch
# 1. Crear entorno virtual (opcional pero recomendado)
python -m venv venv
venv\Scripts\activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Iniciar la aplicación
python app.py
```

### Linux / macOS

```bash
# 1. Crear entorno virtual
python3 -m venv venv
source venv/bin/activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Iniciar la aplicación
python3 app.py
```

### Instalación con Docker

```bash
# Construir la imagen
docker build -t textsum-pro .

# Ejecutar el contenedor
docker run -p 5000:5000 textsum-pro
```

---

## 🚀 Guía de Uso

### 1. Resumen Individual

```
PASO 1: Selecciona el modelo IA (ej: BART-Large-CNN)
PASO 2: Elige la proporción (ej: 40% - Recomendado)
PASO 3: Ingresa texto, URL o sube archivo
PASO 4: Haz clic en "Generar Resumen"
PASO 5: Exporta a PDF si lo deseas
```

### 2. Procesamiento por Lotes

```
PASO 1: En la pestaña "Procesamiento por Lotes"
PASO 2: Arrastra archivos PDF/TXT al área de drop
PASO 3: Añade URLs (una por línea)
PASO 4: Añade textos largos (uno por línea)
PASO 5: Selecciona modelo y proporción
PASO 6: Haz clic en "Procesar Lote"
PASO 7: Espera a que termine (verás progreso)
PASO 8: Exporta resultados en CSV, JSON o ZIP
```

### 3. Resumen Jerárquico

```
PASO 1: En la pestaña "Resumen Jerárquico"
PASO 2: Selecciona los niveles deseados (20%, 40%, 60%, etc.)
PASO 3: Ingresa un texto largo (mínimo 100 caracteres)
PASO 4: Selecciona el modelo
PASO 5: Haz clic en "Generar Resumen Jerárquico"
PASO 6: Exporta todos los niveles a ZIP
```

### 4. Comparar Modelos

```
PASO 1: En la pestaña "Comparar Modelos"
PASO 2: Ingresa un texto de prueba (mínimo 100 caracteres)
PASO 3: Selecciona la proporción
PASO 4: Haz clic en "Comparar los 9 Modelos"
PASO 5: Espera ~30-60 segundos
PASO 6: Compara los resultados lado a lado
```

---

## 📁 Estructura del Proyecto

```
TextSum-Pro/
│
├── app.py                      # Aplicación Flask principal
├── summarizer.py               # Clase TextSummarizer (9 modelos)
├── web_scraper.py              # Extractor de contenido web
├── temp_file_manager.py        # Gestor de archivos temporales
│
├── requirements.txt            # Dependencias Python
├── install.bat / install.ps1   # Instaladores Windows
├── start.bat / start.ps1       # Iniciadores Windows
│
├── run_tests.py                # Ejecutor de pruebas
├── run_tests.bat / .ps1        # Scripts de prueba
│
├── static/                     # Archivos estáticos
│   ├── css/
│   │   └── style.css          # Estilos principales
│   └── js/
│       ├── main.js            # Funciones globales
│       ├── individual.js      # Resumen individual
│       ├── batch.js           # Procesamiento por lotes
│       ├── hierarchical.js    # Resumen jerárquico
│       ├── folder.js          # Procesamiento de carpetas
│       ├── compare.js         # Comparación de modelos
│       ├── exports.js         # Exportaciones
│       └── limpiar.js         # Limpieza por pestaña
│
├── templates/
│   └── index.html             # Interfaz principal
│
├── tests/                      # Pruebas
│   ├── conftest.py            # Configuración pytest
│   ├── test_app.py            # Pruebas backend (API)
│   ├── test_frontend.py       # Pruebas estructura frontend
│   └── test_summarizer.py     # Pruebas del summarizer
│
├── uploads/                    # Archivos temporales subidos
├── temp_batch_files/          # Archivos temporales batch
├── results/                    # Resultados guardados
└── historial.json             # Historial de resúmenes
```

---

## 📡 API Endpoints

### Resumen de Texto
```http
POST /resumir
Content-Type: application/json

{
    "texto": "Texto largo a resumir...",
    "modelo": "bart_cnn",
    "longitud": "0.4"
}

Respuesta:
{
    "exito": true,
    "resumen": "Texto resumido...",
    "modelo": "BART-Large-CNN",
    "compresion": "38.5%"
}
```

### Resumen de URL
```http
POST /resumir_url
Content-Type: application/json

{
    "url": "https://ejemplo.com/articulo",
    "modelo": "pegasus",
    "longitud": "0.3"
}
```

### Procesar Archivo
```http
POST /procesar_archivo
Content-Type: multipart/form-data

archivo: (binary)
modelo: bart_cnn
longitud: 0.4
```

### Procesamiento por Lotes Unificado
```http
POST /batch/procesar_unificado
Content-Type: application/json

{
    "archivos": [{"file_id": "abc123", "nombre": "doc.pdf"}],
    "urls": ["https://url1.com", "https://url2.com"],
    "textos": ["Texto largo 1", "Texto largo 2"],
    "modelo": "bart_cnn",
    "longitud": "0.4"
}
```

### Subir Archivos para Batch
```http
POST /batch/subir_archivos
Content-Type: multipart/form-data

files: (múltiples archivos)
```

### Resumen Jerárquico
```http
POST /resumir_jerarquico
Content-Type: application/json

{
    "texto": "Texto largo...",
    "modelo": "bart_cnn",
    "niveles": ["0.2", "0.4", "0.6", "0.8"]
}
```

### Comparar 9 Modelos
```http
POST /comparar
Content-Type: application/json

{
    "texto": "Texto de prueba...",
    "longitud": "0.4"
}
```

### Exportar a PDF
```http
POST /exportar_pdf
Content-Type: application/json

{
    "titulo": "Mi Resumen",
    "resumen": "Contenido del resumen...",
    "modelo": "BART-Large-CNN"
}

Respuesta: application/pdf (archivo binario)
```

### Exportar a ZIP
```http
POST /exportar_batch_zip
Content-Type: application/json

{
    "resumenes": [
        {"nombre": "Doc1", "resumen": "...", "modelo": "BART"},
        {"nombre": "Doc2", "resumen": "...", "modelo": "Pegasus"}
    ]
}

Respuesta: application/zip (archivo binario)
```

---

## 🧪 Sistema de Pruebas

### Ejecutar Pruebas

#### Windows
```batch
# Usando el script
run_tests.bat

# O manualmente
python run_tests.py
```

#### Linux/macOS
```bash
# Instalar dependencias de prueba
pip install pytest pytest-cov pytest-timeout pytest-mock

# Ejecutar todas las pruebas
pytest tests/ -v

# Ejecutar con cobertura
pytest tests/ --cov=. --cov-report=html

# Ejecutar solo pruebas de backend
pytest tests/test_app.py -v

# Ejecutar solo pruebas de frontend
pytest tests/test_frontend.py -v

# Ejecutar prueba específica
pytest tests/test_app.py::TestResumirEndpoint::test_resumir_texto_exitoso -v
```

### Tipos de Pruebas

#### 1. Pruebas del Backend (`test_app.py`)

| Grupo de pruebas | Qué prueba | Cantidad |
|-----------------|------------|----------|
| `TestResumirEndpoint` | Endpoint `/resumir` | 5 pruebas |
| `TestResumirURLEndpoint` | Endpoint `/resumir_url` | 3 pruebas |
| `TestBatchUnificadoEndpoint` | Procesamiento por lotes | 3 pruebas |
| `TestResumirJerarquicoEndpoint` | Resumen jerárquico | 3 pruebas |
| `TestCompararEndpoint` | Comparación de modelos | 2 pruebas |
| `TestExportarPDFEndpoint` | Exportación PDF | 2 pruebas |
| `TestExportarZIPEndpoint` | Exportación ZIP | 2 pruebas |
| `TestProcesarCarpetaEndpoint` | Procesamiento carpetas | 1 prueba |
| `TestTextSummarizerModelo` | Modelos directamente | 3 pruebas |
| `TestWebScraper` | Extracción de URLs | 2 pruebas |
| `TestIntegracion` | Flujos completos | 2 pruebas |
| `TestRendimiento` | Rendimiento básico | 2 pruebas |

**Total: ~30 pruebas de backend**

#### 2. Pruebas del Frontend (`test_frontend.py`)

| Grupo de pruebas | Qué prueba | Cantidad |
|-----------------|------------|----------|
| `TestFrontendEstructura` | Archivos JS, HTML, pestañas | 6 pruebas |
| `TestFrontendJavaScript` | Funciones JS principales | 3 pruebas |
| `TestFrontendEstilos` | Archivo CSS y clases | 2 pruebas |

**Total: ~11 pruebas de frontend**

### Cobertura de Pruebas

Las pruebas cubren:

- ✅ **API endpoints** - Todas las rutas principales
- ✅ **Modelos de IA** - Inicialización y resumen
- ✅ **Manejo de errores** - Textos cortos, URLs inválidas
- ✅ **Múltiples formatos** - JSON, FormData, archivos
- ✅ **Procesamiento por lotes** - Archivos, URLs, textos
- ✅ **Exportaciones** - PDF, ZIP, CSV, JSON
- ✅ **Frontend** - Estructura HTML, JS, CSS
- ✅ **Integración** - Flujos completos

### Ejemplo de Salida de Pruebas

```
======================================================================
🧪 TEXTSUM PRO - EJECUTANDO PRUEBAS
======================================================================

📋 PRUEBAS DEL BACKEND (API y Modelos)
======================================================================
test_app.py::TestResumirEndpoint::test_resumir_texto_exitoso PASSED
test_app.py::TestResumirEndpoint::test_resumir_texto_corto PASSED
test_app.py::TestResumirEndpoint::test_resumir_texto_vacio PASSED
test_app.py::TestResumirEndpoint::test_resumir_con_todos_los_modelos PASSED
test_app.py::TestResumirEndpoint::test_resumir_con_diferentes_longitudes PASSED
...
============================= 30 passed in 45.2s =============================

📋 PRUEBAS DEL FRONTEND (Estructura)
======================================================================
test_frontend.py::TestFrontendEstructura::test_archivos_js_existen PASSED
test_frontend.py::TestFrontendEstructura::test_html_tiene_todas_las_pestanas PASSED
test_frontend.py::TestFrontendEstructura::test_html_tiene_selector_proporcion PASSED
...
============================= 11 passed in 0.5s =============================

📊 REPORTE DE COBERTURA
======================================================================
Name                 Stmts   Miss  Cover
----------------------------------------
app.py                 450     30    93%
summarizer.py          280     20    93%
web_scraper.py          80     10    88%
temp_file_manager.py    90     15    83%
----------------------------------------
TOTAL                  900     75    92%
```

---

## ⚙️ Funcionamiento Interno

### Cómo se Calcula la Proporción Exacta

El sistema utiliza un algoritmo de fragmentación recursiva para garantizar que el resumen tenga exactamente el porcentaje deseado:

```python
# Ejemplo: Texto de 1000 palabras, proporción 40% → objetivo 400 palabras

def resumir_con_proporcion_exacta(texto, proporcion):
    # 1. Calcular palabras objetivo
    palabras_objetivo = len(texto.split()) * proporcion
    # 2. Determinar fragmentos necesarios
    fragmentos = dividir_texto(texto, palabras_objetivo)
    # 3. Resumir cada fragmento
    for fragmento in fragmentos:
        resumen_fragmento = modelo.resumir(fragmento, max_palabras)
    # 4. Combinar y ajustar
    resumen_final = combinar_resumenes()
    # 5. Truncar exactamente a objetivo
    return truncar_a_palabras(resumen_final, palabras_objetivo)
```

### Fragmentación Inteligente

Para textos largos, el sistema divide el texto en fragmentos semánticos (por oraciones):

```
Texto original: 10,000 palabras
Proporción: 40% → 4,000 palabras objetivo
Límite del modelo: 500 palabras por fragmento
Fragmentos necesarios: ceil(4000 / 500) = 8 fragmentos
Cada fragmento debe aportar ~500 palabras al resumen final
```

### Detección de Duplicados en Batch

El gestor de archivos temporales (`TempFileManager`) usa hashes SHA256:

```python
# Guardar archivo
file_hash = sha256(contenido).hexdigest()
if file_hash in existing_files:
    return duplicate_reference  # Reutilizar archivo existente
else:
    save_new_file()
```

---

## 🔧 Solución de Problemas

### Error: "Mínimo 50 caracteres"

**Causa:** El texto ingresado es demasiado corto.
**Solución:** Asegúrate de que el texto tenga al menos 50 caracteres (aproximadamente 1-2 oraciones).

### Error: "Modelo no cargado"

**Causa:** El modelo no pudo descargarse/cargarse.
**Solución:**
```bash
# Verificar conexión a internet
# Limpiar caché de transformers
rm -rf ~/.cache/huggingface/
# Reinstalar transformers
pip install --upgrade transformers
```

### Error de Memoria con Modelos Grandes

**Causa:** Modelos como LED-Large requieren mucha RAM.
**Solución:**
```python
# Usar modelos más ligeros
modelo = "t5_small"  # o "textrank"
# O limitar el tamaño del texto
```

### Error de Puerto en Uso (5000)

**Causa:** El puerto 5000 está ocupado.
**Solución:**
```bash
# En app.py, cambiar el puerto
app.run(port=5001)  # Usar puerto diferente
```

### Error de Codificación con PDFs

**Causa:** Algunos PDFs tienen codificaciones no estándar.
**Solución:** Convertir el PDF a TXT antes de procesar.

### Web Scraper No Extrae Texto

**Causa:** La página web puede bloquear scraping.
**Solución:**
- Verificar que la URL sea accesible
- Algunos sitios requieren User-Agent específico (ya incluido)
- Probar con una URL diferente

---

## 📋 Requisitos Técnicos

### Hardware Recomendado

| Componente | Mínimo | Recomendado |
|------------|--------|-------------|
| RAM | 4 GB | 8-16 GB |
| CPU | 2 cores | 4+ cores |
| Disco | 5 GB libre | 10 GB+ libre |
| GPU (opcional) | - | NVIDIA con 4GB+ VRAM |

### Software Requerido

| Software | Versión | Notas |
|----------|---------|-------|
| Python | 3.8 - 3.11 | 3.12 puede tener problemas con torch |
| pip | Última versión | - |
| Navegador | Moderno (Chrome, Firefox, Edge) | Para interfaz web |

### Dependencias Python

| Paquete | Versión | Propósito |
|---------|---------|-----------|
| flask | >=2.0 | Framework web |
| transformers | >=4.20 | Modelos de IA |
| torch | >=1.12 | Deep learning |
| beautifulsoup4 | >=4.10 | Web scraping |
| nltk | >=3.7 | Tokenización |
| sumy | >=0.11 | TextRank |
| PyPDF2 | >=2.0 | Extracción PDF |
| reportlab | >=3.6 | Generación PDF |
| pytest | >=7.0 | Pruebas |

### Tiempos de Descarga de Modelos

| Modelo | Tamaño | Tiempo (10 Mbps) |
|--------|--------|------------------|
| t5-small | ~300 MB | ~4 minutos |
| t5-base | ~900 MB | ~12 minutos |
| bart-large-cnn | ~1.6 GB | ~21 minutos |
| pegasus-cnn | ~2.3 GB | ~30 minutos |
| led-large | ~3.5 GB | ~46 minutos |

**Nota:** Los modelos se descargan automáticamente la primera vez que se usan.

---

## 📄 Licencia

Este proyecto está bajo licencia **MIT**. Esto significa que puedes:

- ✅ Usar el software comercialmente
- ✅ Modificar el código
- ✅ Distribuir copias
- ✅ Usarlo en proyectos privados

**Atribución requerida:** Incluir el aviso de copyright original.

---

## 👨‍💻 Autor

Desarrollado por **Christian Lera**

---

## 🙏 Agradecimientos

- **Hugging Face** - Por los modelos transformers
- **Google** - Por T5, Pegasus, LongT5
- **Facebook/Meta** - Por BART
- **AllenAI** - Por LED
- **NLTK** - Por herramientas de NLP

---

## 📞 Soporte

Para reportar problemas o sugerir mejoras:

1. Crear un issue en el repositorio
2. Incluir información del sistema (SO, Python version)
3. Adjuntar logs de error si es posible

---

## 📊 Estadísticas del Proyecto

| Métrica | Valor |
|---------|-------|
| Líneas de código (Python) | ~1,500 |
| Líneas de código (JS) | ~2,000 |
| Líneas de código (CSS/HTML) | ~1,000 |
| Total pruebas | 40+ |
| Cobertura de pruebas | ~92% |
| Modelos de IA | 9 |
| Endpoints API | 15+ |
| Tiempo de desarrollo | Completado |

---

## 🎯 Roadmap / Futuras Mejoras

- [ ] Soporte para más idiomas (actualmente español/inglés)
- [ ] Resúmenes multi-documento
- [ ] API REST completa con autenticación
- [ ] Modo oscuro
- [ ] Procesamiento asíncrono con Redis/Celery
- [ ] Integración con Google Drive / Dropbox
- [ ] Soporte para documentos DOCX
- [ ] Resumen por voz

---

**¡Disfruta de TextSum Pro! 📝✨**