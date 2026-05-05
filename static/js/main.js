// ============================================
// VARIABLES GLOBALES
// ============================================
let ultimoResumen = null;
let ultimoModelo = null;
let ultimoTitulo = null;
let ultimoPreview = null;

let batchActivo = false;
let batchCancelado = false;
let batchResultados = [];
let batchItems = [];

// ============================================
// FUNCIONES GENERALES
// ============================================

function showTab(tabName) {
    document.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    document.getElementById(`tab-${tabName}`).classList.add('active');
    if (event && event.target) event.target.classList.add('active');
}

function mostrarLoader(mostrar) {
    document.getElementById('loader').style.display = mostrar ? 'flex' : 'none';
    if (!mostrar) {
        mostrarProgreso(false);
    }
}

function mostrarProgreso(mostrar, mensaje = "Procesando...") {
    const container = document.getElementById('progressContainer');
    if (mostrar) {
        container.style.display = 'block';
        actualizarProgreso(0, mensaje);
    } else {
        container.style.display = 'none';
        actualizarProgreso(0, "");
    }
}

function actualizarProgreso(porcentaje, mensaje = null) {
    const fill = document.getElementById('progressFill');
    const text = document.getElementById('progressText');
    porcentaje = Math.min(100, Math.max(0, porcentaje));
    fill.style.width = porcentaje + '%';
    fill.textContent = Math.round(porcentaje) + '%';
    if (mensaje) text.textContent = mensaje;
}

function mostrarResultadoGlobal(resumen, modelo, compresion, tituloMostrar, preview, esAcumulativo = false) {
    const resultadoArea = document.getElementById('resultadoArea');
    
    const resultadoHTML = `
        <div class="batch-result-item">
            <div class="result-header">
                <div class="result-badges">
                    <span class="result-badge result-badge-info">🧠 ${modelo}</span>
                    <span class="result-badge result-badge-success">📊 Compresión: ${compresion}</span>
                </div>
            </div>
            <div class="result-title">${tituloMostrar}</div>
            <div class="result-original-preview">${(preview || '').replace(/\n/g, ' ').substring(0, 300)}${(preview || '').length > 300 ? '...' : ''}</div>
            <div class="result-text">${(resumen || "No se generó resumen").replace(/\n/g, '<br>')}</div>
        </div>
    `;
    
    if (esAcumulativo) {
        const existingContainer = resultadoArea.querySelector('.batch-results-accumulated');
        if (existingContainer) {
            existingContainer.insertAdjacentHTML('beforeend', resultadoHTML);
        } else {
            resultadoArea.innerHTML = `<div class="batch-results-accumulated">${resultadoHTML}</div>`;
        }
    } else {
        resultadoArea.innerHTML = `<div class="batch-results-accumulated">${resultadoHTML}</div>`;
    }
    
    document.getElementById('exportarPdfBtn').style.display = 'inline-flex';
    ultimoResumen = resumen;
    ultimoModelo = modelo;
    ultimoTitulo = tituloMostrar;
    ultimoPreview = preview;
}

function limpiarResultadosAcumulados() {
    const resultadoArea = document.getElementById('resultadoArea');
    resultadoArea.innerHTML = '<div class="result-container"><div class="result-text" style="color: #94a3b8; text-align: center;">Procesando lote... Los resultados aparecerán aquí al finalizar cada ítem</div></div>';
}

function mostrarErrorGlobal(error) {
    document.getElementById('resultadoArea').innerHTML = `
        <div class="result-container">
            <div class="result-text" style="color: #dc2626;">❌ Error: ${error}</div>
        </div>
    `;
    document.getElementById('exportarPdfBtn').style.display = 'none';
    mostrarProgreso(false);
}