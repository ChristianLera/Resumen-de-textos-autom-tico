// ============================================
// LIMPIAR POR PESTAÑA (CADA UNA LIMPIA SU ÁREA)
// ============================================

// Limpiar todo el área de resultados global
function limpiarResultadosGlobales() {
    const resultadoArea = document.getElementById('resultadoArea');
    if (resultadoArea) {
        resultadoArea.innerHTML = '<div class="result-container"><div class="result-text" style="color: #94a3b8; text-align: center;">Selecciona una opción para comenzar...</div></div>';
    }
    document.getElementById('exportarPdfBtn').style.display = 'none';
    mostrarProgreso(false);
}

// ============================================
// LIMPIAR PESTAÑA: RESUMEN INDIVIDUAL
// ============================================
function limpiarIndividual() {
    // Limpiar campos de entrada
    document.getElementById('textoInput').value = '';
    document.getElementById('urlInput').value = '';
    document.getElementById('archivoInput').value = '';
    
    // Resetear selects a valores por defecto
    document.getElementById('modeloSelect').value = 'bart_cnn';
    document.getElementById('longitudSelect').value = '0.4';
    document.getElementById('modeloUrlSelect').value = 'bart_cnn';
    document.getElementById('longitudUrlSelect').value = '0.4';
    document.getElementById('modeloArchivoSelect').value = 'bart_cnn';
    document.getElementById('longitudArchivoSelect').value = '0.4';
    
    // Limpiar resultados globales
    limpiarResultadosGlobales();
    
    // Mostrar mensaje
    mostrarInfoTemporal('🧹 Campos y resultados limpiados');
}

// ============================================
// LIMPIAR PESTAÑA: PROCESAMIENTO POR LOTES
// ============================================
function limpiarLotes() {
    // Limpiar archivos subidos
    if (typeof limpiarArchivos === 'function') {
        limpiarArchivos();
    }
    
    // Limpiar textareas de URLs y textos
    const urlsInput = document.getElementById('batchUrlsInput');
    const textosInput = document.getElementById('batchTextosInput');
    if (urlsInput) urlsInput.value = '';
    if (textosInput) textosInput.value = '';
    
    // Limpiar resultados del batch
    if (typeof window.batchUnificado !== 'undefined') {
        window.batchUnificado.resultados = [];
        if (typeof renderizarResultadosBatch === 'function') {
            renderizarResultadosBatch();
        }
    }
    
    // Ocultar estadísticas y botones de exportación
    const statsDiv = document.getElementById('batchStats');
    const exportBtns = document.getElementById('batchExportBtns');
    const progressContainer = document.getElementById('batchProgressContainer');
    if (statsDiv) statsDiv.style.display = 'none';
    if (exportBtns) exportBtns.style.display = 'none';
    if (progressContainer) progressContainer.style.display = 'none';
    
    // Resetear progreso
    if (typeof actualizarProgresoBatch === 'function') {
        actualizarProgresoBatch(0, 'Esperando...');
    }
    
    // Limpiar resultados globales
    limpiarResultadosGlobales();
    
    // Mostrar mensaje
    mostrarInfoTemporal('🧹 Lotes, archivos y resultados limpiados');
}

// ============================================
// LIMPIAR PESTAÑA: RESUMEN JERÁRQUICO
// ============================================
function limpiarJerarquico() {
    // Limpiar campo de texto
    const hierTexto = document.getElementById('hierTexto');
    if (hierTexto) hierTexto.value = '';
    
    // Resetear select de modelo
    const hierModelo = document.getElementById('hierModelo');
    if (hierModelo) hierModelo.value = 'bart_cnn';
    
    // Limpiar resultados específicos de la pestaña
    const hierResultados = document.getElementById('hierResultados');
    if (hierResultados) hierResultados.innerHTML = '';
    
    // Limpiar resultados globales
    limpiarResultadosGlobales();
    
    // Mostrar mensaje
    mostrarInfoTemporal('🧹 Texto y resultados jerárquicos limpiados');
}

// ============================================
// LIMPIAR PESTAÑA: CARPETA COMPLETA
// ============================================
function limpiarCarpeta() {
    // Limpiar campo de ruta
    const folderPath = document.getElementById('folderPath');
    if (folderPath) folderPath.value = '';
    
    // Resetear selects
    const folderModelo = document.getElementById('folderModelo');
    const longitudSelectFolder = document.getElementById('longitudSelectFolder');
    if (folderModelo) folderModelo.value = 'bart_cnn';
    if (longitudSelectFolder) longitudSelectFolder.value = '0.4';
    
    // Limpiar resultados específicos de la pestaña
    const folderResultados = document.getElementById('folderResultados');
    if (folderResultados) folderResultados.innerHTML = '';
    
    // Limpiar resultados globales
    limpiarResultadosGlobales();
    
    // Mostrar mensaje
    mostrarInfoTemporal('🧹 Ruta y resultados de carpeta limpiados');
}

// ============================================
// LIMPIAR PESTAÑA: COMPARAR MODELOS
// ============================================
function limpiarComparar() {
    // Limpiar campo de texto
    const compareTexto = document.getElementById('compareTexto');
    if (compareTexto) compareTexto.value = '';
    
    // Resetear selector de proporción
    const longitudCompareSelect = document.getElementById('longitudCompareSelect');
    if (longitudCompareSelect) longitudCompareSelect.value = '0.4';
    
    // Limpiar resultados específicos de la pestaña
    const compareResultados = document.getElementById('compareResultados');
    if (compareResultados) compareResultados.innerHTML = '';
    
    // Limpiar resultados globales
    limpiarResultadosGlobales();
    
    // Mostrar mensaje
    mostrarInfoTemporal('🧹 Texto y resultados de comparación limpiados');
}

// ============================================
// FUNCIÓN ORIGINAL limpiar() (mantener compatibilidad)
// ============================================
function limpiar() {
    // Por defecto, limpiar la pestaña individual (que es la que usaba antes)
    limpiarIndividual();
}

// ============================================
// FUNCIÓN AUXILIAR: Mostrar mensaje temporal
// ============================================
function mostrarInfoTemporal(mensaje) {
    // Crear elemento de notificación temporal
    const notif = document.createElement('div');
    notif.textContent = mensaje;
    notif.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        background: #10b981;
        color: white;
        padding: 10px 20px;
        border-radius: 8px;
        font-size: 14px;
        z-index: 10000;
        animation: slideIn 0.3s ease;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    `;
    document.body.appendChild(notif);
    
    setTimeout(() => {
        notif.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => notif.remove(), 300);
    }, 2000);
}

// Añadir animaciones si no existen
if (!document.querySelector('#limpiarStyles')) {
    const style = document.createElement('style');
    style.id = 'limpiarStyles';
    style.textContent = `
        @keyframes slideIn {
            from { transform: translateX(100%); opacity: 0; }
            to { transform: translateX(0); opacity: 1; }
        }
        @keyframes slideOut {
            from { transform: translateX(0); opacity: 1; }
            to { transform: translateX(100%); opacity: 0; }
        }
    `;
    document.head.appendChild(style);
}