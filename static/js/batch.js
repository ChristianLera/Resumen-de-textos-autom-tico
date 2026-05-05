// ============================================
// PROCESAMIENTO POR LOTES UNIFICADO
// Versión completa con exportación ZIP
// Soporta: Archivos (drag&drop) + URLs + Textos
// ============================================

window.batchUnificado = window.batchUnificado || {};
window.batchUnificado.activo = false;
window.batchUnificado.resultados = [];
window.batchUnificado.uploadedFiles = new Map();

document.addEventListener('DOMContentLoaded', () => { inicializarBatchUnificado(); });

function inicializarBatchUnificado() {
    console.log("✅ Inicializando batch unificado...");
    const dropZone = document.getElementById('dropZone');
    if (dropZone) setupDragAndDrop(dropZone);
    
    const fileInput = document.getElementById('batchFileInput');
    if (fileInput) {
        fileInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) subirArchivos(e.target.files);
            fileInput.value = '';
        });
    }
    
    setInterval(() => {
        const fc = document.getElementById('fileCount');
        if (fc) fc.textContent = window.batchUnificado.uploadedFiles.size;
    }, 500);
}

function setupDragAndDrop(dropZone) {
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(ev => {
        dropZone.addEventListener(ev, (e) => { e.preventDefault(); e.stopPropagation(); });
    });
    ['dragenter', 'dragover'].forEach(ev => dropZone.addEventListener(ev, () => dropZone.classList.add('drag-over')));
    ['dragleave', 'drop'].forEach(ev => dropZone.addEventListener(ev, () => dropZone.classList.remove('drag-over')));
    dropZone.addEventListener('drop', (e) => { if (e.dataTransfer.files.length) subirArchivos(e.dataTransfer.files); });
    dropZone.addEventListener('click', () => document.getElementById('batchFileInput').click());
}

async function subirArchivos(files) {
    const formData = new FormData();
    let validFiles = 0;
    for (const file of files) {
        const ext = file.name.split('.').pop().toLowerCase();
        if ((ext === 'txt' || ext === 'pdf') && file.size <= 50*1024*1024) {
            formData.append('files', file);
            validFiles++;
        } else {
            mostrarInfoBatch(`⚠️ Ignorado: ${file.name} (solo TXT/PDF, máx 50MB)`);
        }
    }
    if (!validFiles) return;
    mostrarInfoBatch(`📤 Subiendo ${validFiles} archivo(s)...`);
    try {
        const response = await fetch('/batch/subir_archivos', { method: 'POST', body: formData });
        const data = await response.json();
        if (data.exito) {
            for (const archivo of data.archivos) {
                if (archivo.exito) {
                    window.batchUnificado.uploadedFiles.set(archivo.file_id, archivo);
                    agregarArchivoALista(archivo);
                    if (archivo.is_duplicate) mostrarInfoBatch(`📎 Duplicado: ${archivo.nombre}`);
                } else {
                    mostrarInfoBatch(`❌ ${archivo.nombre}: ${archivo.error}`);
                }
            }
            mostrarInfoBatch(`✅ ${data.subidos} archivo(s) listo(s)`);
        }
    } catch (error) { mostrarErrorBatch('Error subiendo archivos: ' + error.message); }
}

function agregarArchivoALista(archivo) {
    const container = document.getElementById('fileListContainer');
    if (!container || document.getElementById(`file_${archivo.file_id}`)) return;
    const item = document.createElement('div');
    item.className = 'file-list-item';
    item.id = `file_${archivo.file_id}`;
    item.innerHTML = `<div class="file-info"><span>${archivo.nombre.endsWith('.pdf') ? '📄' : '📝'}</span><span>${archivo.nombre}</span><span style="font-size:11px;">(${archivo.size_mb.toFixed(2)}MB)</span>${archivo.is_duplicate ? '<span class="duplicate-badge">Duplicado</span>' : ''}</div><button class="remove-file-btn" onclick="eliminarArchivo(\'' + archivo.file_id + '\')">✖</button>`;
    container.appendChild(item);
}

function eliminarArchivo(fileId) {
    window.batchUnificado.uploadedFiles.delete(fileId);
    const item = document.getElementById(`file_${fileId}`);
    if (item) item.remove();
    mostrarInfoBatch(`🗑️ Archivo eliminado`);
}

function limpiarArchivos() {
    window.batchUnificado.uploadedFiles.clear();
    const container = document.getElementById('fileListContainer');
    if (container) container.innerHTML = '';
    const fc = document.getElementById('fileCount');
    if (fc) fc.textContent = '0';
}

function obtenerURLs() {
    const ta = document.getElementById('batchUrlsInput');
    if (!ta) return [];
    const lines = ta.value.split('\n');
    const urls = [];
    for (const line of lines) {
        let url = line.trim();
        if (url && (url.startsWith('http') || url.includes('.'))) {
            if (!url.startsWith('http')) url = 'https://' + url;
            urls.push(url);
        }
    }
    return urls;
}

function obtenerTextos() {
    const ta = document.getElementById('batchTextosInput');
    if (!ta) return [];
    const lines = ta.value.split('\n');
    const textos = [];
    for (const line of lines) {
        const t = line.trim();
        if (t && t.length >= 50 && !t.startsWith('http')) textos.push(t);
    }
    return textos;
}

function mostrarInfoBatch(msg) {
    const div = document.getElementById('batchResultados');
    if (div) { div.innerHTML = `<div class="result-container" style="text-align:center; color:#10b981; padding:20px;">${msg}</div>`; setTimeout(() => { if (!window.batchUnificado.activo && window.batchUnificado.resultados.length === 0) div.innerHTML = ''; }, 3000); }
}

function mostrarErrorBatch(msg) {
    const div = document.getElementById('batchResultados');
    if (div) div.innerHTML = `<div class="result-container" style="text-align:center; color:#dc2626; padding:20px;">❌ ${msg}</div>`;
}

function actualizarProgresoBatch(pct, msg, actual=null, total=null) {
    const fill = document.getElementById('batchProgressFill');
    const text = document.getElementById('batchProgressText');
    if (!fill || !text) return;
    pct = Math.min(100, Math.max(0, pct));
    fill.style.width = pct + '%';
    fill.textContent = Math.round(pct) + '%';
    text.textContent = msg + (actual !== null ? ` (${actual}/${total})` : '');
}

function actualizarEstadisticasBatch() {
    const res = window.batchUnificado.resultados;
    if (!res.length) return;
    const total = res.length, completados = res.filter(r => r.estado === 'completado').length, errores = res.filter(r => r.estado === 'error').length, pendientes = res.filter(r => r.estado === 'pendiente').length;
    const st = document.getElementById('statTotal'), se = document.getElementById('statExito'), ser = document.getElementById('statError'), sp = document.getElementById('statPendiente');
    if (st) st.textContent = total;
    if (se) se.textContent = completados;
    if (ser) ser.textContent = errores;
    if (sp) sp.textContent = pendientes;
}

function renderizarResultadosBatch() {
    const container = document.getElementById('batchResultados');
    if (!container) return;
    const res = window.batchUnificado.resultados;
    if (!res.length) { container.innerHTML = '<div class="result-container" style="text-align:center; padding:20px;">Los resultados aparecerán aquí...</div>'; return; }
    let html = '<div style="display:flex; flex-direction:column; gap:16px;">';
    for (const r of res) {
        const estadoIcono = r.estado === 'completado' ? '✅' : (r.estado === 'error' ? '❌' : '⏳');
        const estadoColor = r.estado === 'completado' ? '#10b981' : (r.estado === 'error' ? '#dc2626' : '#f59e0b');
        const tipoIcono = r.tipo === 'archivo' ? '📁' : (r.tipo === 'url' ? '🔗' : '📝');
        html += `<div style="background:white; border-radius:12px; padding:16px; border:1px solid #e2e8f0;"><div style="display:flex; justify-content:space-between; margin-bottom:12px;"><span style="color:${estadoColor};">${estadoIcono} <strong>${tipoIcono} ${r.nombre || r.tipo + ' ' + r.indice}</strong></span><span>${r.tiempo ? `⏱️ ${r.tiempo}s` : ''} ${r.compresion || ''}</span></div>${r.estado === 'completado' ? `<details><summary style="cursor:pointer; color:#2a5298;">📄 Ver resumen</summary><div style="margin-top:8px; padding:12px; background:#f8fafc; border-radius:8px; font-size:13px;">${(r.resumen || '').replace(/\n/g, '<br>')}</div></details>` : (r.estado === 'error' ? `<div style="color:#dc2626;">❌ Error: ${r.error}</div>` : `<div style="color:#f59e0b;">⏳ Pendiente...</div>`)}</div>`;
    }
    html += '</div>';
    container.innerHTML = html;
}

async function procesarBatch() {
    console.log("🚀 procesarBatch() llamado");
    if (window.batchUnificado.activo) { mostrarErrorBatch('Ya hay un proceso en ejecución'); return; }
    
    const archivosItems = [];
    for (const [fileId, archivo] of window.batchUnificado.uploadedFiles) archivosItems.push({ file_id: fileId, nombre: archivo.nombre });
    const urls = obtenerURLs();
    const textos = obtenerTextos();
    const totalItems = archivosItems.length + urls.length + textos.length;
    console.log(`📊 Items: ${archivosItems.length} archivos, ${urls.length} URLs, ${textos.length} textos`);
    if (totalItems === 0) { mostrarErrorBatch('No hay archivos, URLs o textos para procesar'); return; }
    
    const modelo = document.getElementById('batchModelo').value;
    const longitud = document.getElementById('longitudBatchSelect').value;
    
    window.batchUnificado.activo = true;
    window.batchUnificado.resultados = [];
    
    const procesarBtn = document.getElementById('batchProcesarBtn');
    const cancelarBtn = document.getElementById('batchCancelarBtn');
    const statsDiv = document.getElementById('batchStats');
    const exportBtns = document.getElementById('batchExportBtns');
    const progressContainer = document.getElementById('batchProgressContainer');
    if (procesarBtn) procesarBtn.style.display = 'none';
    if (cancelarBtn) cancelarBtn.style.display = 'inline-flex';
    if (statsDiv) statsDiv.style.display = 'block';
    if (exportBtns) exportBtns.style.display = 'none';
    if (progressContainer) progressContainer.style.display = 'block';
    
    let idx = 1;
    for (const a of archivosItems) window.batchUnificado.resultados.push({ indice: idx++, tipo: 'archivo', nombre: a.nombre, estado: 'pendiente' });
    for (const url of urls) window.batchUnificado.resultados.push({ indice: idx++, tipo: 'url', nombre: url.length > 60 ? url.substring(0,57)+'...' : url, estado: 'pendiente' });
    for (const texto of textos) window.batchUnificado.resultados.push({ indice: idx++, tipo: 'texto', nombre: texto.substring(0,50)+(texto.length>50?'...':''), estado: 'pendiente' });
    
    renderizarResultadosBatch();
    actualizarEstadisticasBatch();
    actualizarProgresoBatch(0, 'Iniciando...');
    
    const inicio = Date.now();
    try {
        const response = await fetch('/batch/procesar_unificado', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ archivos: archivosItems, urls: urls, textos: textos, modelo: modelo, longitud: longitud })
        });
        const data = await response.json();
        if (data.exito) {
            for (let i = 0; i < data.resultados.length && i < window.batchUnificado.resultados.length; i++) {
                const res = data.resultados[i];
                window.batchUnificado.resultados[i] = { ...window.batchUnificado.resultados[i], estado: res.exito ? 'completado' : 'error', resumen: res.resumen, error: res.error, compresion: res.compresion, tiempo: res.tiempo, modelo: modelo };
            }
            renderizarResultadosBatch();
            actualizarEstadisticasBatch();
            const exitosos = window.batchUnificado.resultados.filter(r => r.estado === 'completado').length;
            const errores = window.batchUnificado.resultados.filter(r => r.estado === 'error').length;
            mostrarInfoBatch(`✅ Completado: ${exitosos} éxitos, ${errores} errores`);
            for (const r of window.batchUnificado.resultados) {
                if (r.estado === 'completado' && r.resumen && typeof mostrarResultadoGlobal === 'function') {
                    mostrarResultadoGlobal(r.resumen, modelo, r.compresion || 'N/A', `${r.tipo === 'archivo' ? '📁' : (r.tipo === 'url' ? '🔗' : '📝')} ${r.nombre}`, `Tipo: ${r.tipo}`, true);
                }
            }
        } else throw new Error(data.error);
    } catch (error) {
        console.error('Error:', error);
        mostrarErrorBatch('Error: ' + error.message);
    } finally {
        window.batchUnificado.activo = false;
        const pb = document.getElementById('batchProcesarBtn');
        const cb = document.getElementById('batchCancelarBtn');
        const eb = document.getElementById('batchExportBtns');
        if (pb) pb.style.display = 'inline-flex';
        if (cb) cb.style.display = 'none';
        if (eb && window.batchUnificado.resultados.some(r => r.estado === 'completado')) eb.style.display = 'flex';
        actualizarProgresoBatch(100, 'Completado');
    }
}

function cancelarBatch() {
    if (window.batchUnificado.activo) {
        window.batchUnificado.activo = false;
        mostrarInfoBatch('🛑 Cancelado');
        const pb = document.getElementById('batchProcesarBtn');
        const cb = document.getElementById('batchCancelarBtn');
        if (pb) pb.style.display = 'inline-flex';
        if (cb) cb.style.display = 'none';
    }
}

function limpiarBatch() {
    if (window.batchUnificado.activo) { cancelarBatch(); setTimeout(() => limpiarBatch(), 1000); return; }
    limpiarArchivos();
    const urlsTa = document.getElementById('batchUrlsInput');
    const textosTa = document.getElementById('batchTextosInput');
    if (urlsTa) urlsTa.value = '';
    if (textosTa) textosTa.value = '';
    window.batchUnificado.resultados = [];
    renderizarResultadosBatch();
    const statsDiv = document.getElementById('batchStats');
    const exportBtns = document.getElementById('batchExportBtns');
    const progressContainer = document.getElementById('batchProgressContainer');
    if (statsDiv) statsDiv.style.display = 'none';
    if (exportBtns) exportBtns.style.display = 'none';
    if (progressContainer) progressContainer.style.display = 'none';
    const resultadoArea = document.getElementById('resultadoArea');
    if (resultadoArea) resultadoArea.innerHTML = '<div class="batch-results-accumulated"></div><div class="result-container"><div class="result-text" style="color:#94a3b8; text-align:center;">Selecciona una opción para comenzar...</div></div>';
    actualizarProgresoBatch(0, 'Esperando...');
    mostrarInfoBatch('🧹 Todo limpiado');
}

async function exportarBatchCSV() {
    const completados = window.batchUnificado.resultados.filter(r => r.estado === 'completado');
    if (!completados.length) { mostrarErrorBatch('No hay resultados para exportar'); return; }
    let csv = '"Índice","Tipo","Nombre","Resumen","Compresión","Tiempo (s)"\n';
    for (const r of completados) csv += `"${r.indice}","${r.tipo}","${(r.nombre||'').replace(/"/g,'""')}","${(r.resumen||'').replace(/"/g,'""').substring(0,500)}","${r.compresion||''}","${r.tiempo||''}"\n`;
    const blob = new Blob(["\uFEFF" + csv], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `batch_resultados_${new Date().toISOString().slice(0,19).replace(/:/g,'-')}.csv`;
    a.click();
    URL.revokeObjectURL(url);
    mostrarInfoBatch('✅ CSV exportado');
}

async function exportarBatchJSON() {
    const completados = window.batchUnificado.resultados.filter(r => r.estado === 'completado');
    if (!completados.length) { mostrarErrorBatch('No hay resultados para exportar'); return; }
    const data = completados.map(r => ({ indice: r.indice, tipo: r.tipo, nombre: r.nombre, resumen: r.resumen, compresion: r.compresion, tiempo_segundos: r.tiempo, fecha: new Date().toISOString() }));
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `batch_resultados_${new Date().toISOString().slice(0,19).replace(/:/g,'-')}.json`;
    a.click();
    URL.revokeObjectURL(url);
    mostrarInfoBatch('✅ JSON exportado');
}

// ============================================
// EXPORTAR BATCH A ZIP (CORREGIDO)
// ============================================

async function exportarBatchZIP() {
    const completados = window.batchUnificado.resultados.filter(r => r.estado === 'completado');
    if (completados.length === 0) {
        mostrarErrorBatch('No hay resultados para exportar');
        return;
    }
    
    mostrarInfoBatch('📦 Generando ZIP con todos los PDFs...');
    
    const resumenesParaZip = completados.map(r => ({
        nombre: `${r.tipo === 'archivo' ? '📁' : (r.tipo === 'url' ? '🔗' : '📝')} ${r.nombre || `Item_${r.indice}`}`,
        resumen: r.resumen,
        modelo: r.modelo || 'Desconocido'
    }));
    
    try {
        const response = await fetch('/exportar_batch_zip', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ resumenes: resumenesParaZip })
        });
        
        if (response.ok) {
            const blob = await response.blob();
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `resumenes_lote_${new Date().toISOString().slice(0,19).replace(/:/g,'-')}.zip`;
            a.click();
            URL.revokeObjectURL(url);
            mostrarInfoBatch(`✅ ZIP exportado con ${completados.length} PDFs`);
        } else {
            throw new Error('Error al generar ZIP');
        }
    } catch (error) {
        console.error('Error exportando ZIP:', error);
        mostrarErrorBatch('Error al generar ZIP: ' + error.message);
    }
}

function mostrarInfoModelo() {
    const modelo = document.getElementById('batchModelo').value;
    const info = { 
        't5_small':'⚡ T5-Small: Muy rápido (~2-3s/ítem)',
        'textrank':'📋 TextRank: Extractivo (~1-2s/ítem)',
        'bart_cnn':'🎯 BART: Excelente calidad (~5-10s/ítem)',
        'pegasus':'🌟 Pegasus: Calidad excepcional (~8-15s/ítem)',
        't5_base':'📊 T5-Base: Balance (~5-8s/ítem)',
        'long_t5':'📖 LongT5: Ideal para textos largos (~10-15s)',
        'led_large':'📑 LED-Large: Hasta 16k tokens (~10-15s)',
        'bigbird_pegasus':'🦜 BigBird-Pegasus: Contexto 4k tokens (~8-12s)',
        'gpt2':'🤖 GPT-2: Generativo experimental (~5-10s)'
    };
    const div = document.getElementById('infoModeloBatch');
    if (div) div.innerHTML = info[modelo] || 'Selecciona un modelo';
}