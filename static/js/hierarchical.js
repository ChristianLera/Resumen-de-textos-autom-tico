// ============================================
// RESUMEN JERÁRQUICO - 7 NIVELES (20% a 80%)
// CON EXPORTACIÓN ZIP
// ============================================

let ultimosNivelesJerarquicos = [];

async function resumirJerarquico() {
    console.log("🚀 resumirJerarquico() llamado");
    
    const texto = document.getElementById('hierTexto').value;
    const modelo = document.getElementById('hierModelo').value;
    
    // Obtener niveles seleccionados
    const nivelesSeleccionados = [];
    const checkboxes = document.querySelectorAll('input[name="nivelJerarquico"]:checked');
    checkboxes.forEach(cb => {
        nivelesSeleccionados.push(cb.value);
    });
    
    console.log("📊 Niveles seleccionados:", nivelesSeleccionados);
    
    if (nivelesSeleccionados.length === 0) {
        mostrarErrorGlobal('Selecciona al menos un nivel de resumen');
        return;
    }
    
    if (!texto || texto.length < 100) {
        mostrarErrorGlobal('El texto debe tener al menos 100 caracteres');
        return;
    }
    
    mostrarLoader(true);
    mostrarProgreso(true, `Generando resumen jerárquico en ${nivelesSeleccionados.length} niveles...`);
    
    try {
        const response = await fetch('/resumir_jerarquico', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                texto: texto, 
                modelo: modelo, 
                niveles: nivelesSeleccionados 
            })
        });
        
        const data = await response.json();
        console.log("📥 Respuesta recibida:", data);
        
        if (data.exito) {
            actualizarProgreso(100, "¡Completado!");
            
            // Limpiar acumulados anteriores
            ultimosNivelesJerarquicos = [];
            
            // Limpiar el área de resultados jerárquicos específicos
            const hierResultados = document.getElementById('hierResultados');
            if (hierResultados) {
                hierResultados.innerHTML = '<div class="result-container" style="text-align: center; background: #f0fdf4; color: #10b981;">✅ Resúmenes generados correctamente. Los resultados están en el área inferior.</div>';
            }
            
            // Preparar área de resultados globales
            const resultadoArea = document.getElementById('resultadoArea');
            let existingContainer = resultadoArea.querySelector('.batch-results-accumulated');
            if (!existingContainer) {
                resultadoArea.innerHTML = '<div class="batch-results-accumulated"></div>';
                existingContainer = resultadoArea.querySelector('.batch-results-accumulated');
            }
            
            // Añadir cada nivel al área de resultados y guardar para exportación
            const modeloNombre = getModeloNombre(modelo);
            
            for (const [nivel, contenido] of Object.entries(data.niveles)) {
                const porcentaje = Math.round(parseFloat(nivel) * 100);
                
                if (contenido.exito !== false) {
                    // Guardar para exportación ZIP
                    ultimosNivelesJerarquicos.push({
                        nombre: `Jerarquico_${modeloNombre}_${porcentaje}%`,
                        resumen: contenido.resumen,
                        modelo: modeloNombre
                    });
                    
                    // Mostrar en el área de resultados
                    const resultadoHTML = `
                        <div class="batch-result-item">
                            <div class="result-header">
                                <div class="result-badges">
                                    <span class="result-badge result-badge-info">🧠 ${modeloNombre}</span>
                                    <span class="result-badge result-badge-success">📊 ${contenido.compresion}</span>
                                    <span class="result-badge" style="background: #e0f2fe; color: #0369a1;">🎯 ${porcentaje}%</span>
                                </div>
                            </div>
                            <div class="result-title">📊 Resumen Jerárquico - ${modeloNombre} - ${porcentaje}%</div>
                            <div class="result-original-preview">Texto original: ${texto.length} caracteres (~${Math.round(texto.length/5)} palabras)</div>
                            <div class="result-text">${contenido.resumen.replace(/\n/g, '<br>')}</div>
                        </div>
                    `;
                    existingContainer.insertAdjacentHTML('beforeend', resultadoHTML);
                }
            }
            
            // Mostrar botón de exportar ZIP si hay resultados
            const exportZipBtn = document.getElementById('exportarJerarquicoZipBtn');
            if (exportZipBtn && ultimosNivelesJerarquicos.length > 0) {
                exportZipBtn.style.display = 'inline-flex';
            }
            
            // Ocultar botón de PDF individual
            const exportBtn = document.getElementById('exportarPdfBtn');
            if (exportBtn) exportBtn.style.display = 'none';
            
            mostrarInfoTemporal(`✅ ${data.exitosos}/${data.total_niveles} niveles generados correctamente`);
            
        } else {
            mostrarErrorGlobal(data.error || 'Error desconocido');
        }
    } catch (error) {
        console.error('❌ Error en resumen jerárquico:', error);
        mostrarErrorGlobal('Error de conexión: ' + error.message);
    } finally {
        setTimeout(() => {
            if (typeof mostrarProgreso === 'function') mostrarProgreso(false);
            if (typeof mostrarLoader === 'function') mostrarLoader(false);
        }, 500);
    }
}

// Función para exportar todos los niveles jerárquicos a ZIP
async function exportarJerarquicoZIP() {
    console.log("📦 exportarJerarquicoZIP() llamado");
    
    if (!ultimosNivelesJerarquicos || ultimosNivelesJerarquicos.length === 0) {
        mostrarErrorGlobal('No hay resúmenes jerárquicos para exportar. Genera primero un resumen jerárquico.');
        return;
    }
    
    mostrarInfoTemporal('📦 Generando ZIP con todos los niveles...');
    
    try {
        const response = await fetch('/exportar_batch_zip', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ resumenes: ultimosNivelesJerarquicos })
        });
        
        if (response.ok) {
            const blob = await response.blob();
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `resumen_jerarquico_${new Date().toISOString().slice(0,19).replace(/:/g,'-')}.zip`;
            a.click();
            URL.revokeObjectURL(url);
            mostrarInfoTemporal(`✅ ZIP exportado con ${ultimosNivelesJerarquicos.length} PDFs`);
        } else {
            throw new Error('Error al generar ZIP');
        }
    } catch (error) {
        console.error('Error exportando ZIP jerárquico:', error);
        mostrarErrorGlobal('Error al exportar ZIP: ' + error.message);
    }
}

// Función auxiliar para obtener nombre del modelo
function getModeloNombre(modeloKey) {
    const nombres = {
        't5_small': 'T5-Small',
        'textrank': 'TextRank',
        'bart_cnn': 'BART',
        'pegasus': 'Pegasus',
        't5_base': 'T5-Base',
        'long_t5': 'LongT5',
        'led_large': 'LED-Large',
        'bigbird_pegasus': 'BigBird-Pegasus',
        'gpt2': 'GPT-2'
    };
    return nombres[modeloKey] || modeloKey;
}

// Función para limpiar la pestaña jerárquico
function limpiarJerarquico() {
    console.log("🧹 limpiarJerarquico() llamado");
    
    const hierTexto = document.getElementById('hierTexto');
    if (hierTexto) hierTexto.value = '';
    
    const hierModelo = document.getElementById('hierModelo');
    if (hierModelo) hierModelo.value = 'bart_cnn';
    
    const hierResultados = document.getElementById('hierResultados');
    if (hierResultados) hierResultados.innerHTML = '';
    
    // Limpiar niveles guardados
    ultimosNivelesJerarquicos = [];
    
    // Ocultar botón de exportar ZIP
    const exportZipBtn = document.getElementById('exportarJerarquicoZipBtn');
    if (exportZipBtn) exportZipBtn.style.display = 'none';
    
    // Restablecer checkboxes
    const checkboxes = document.querySelectorAll('input[name="nivelJerarquico"]');
    const nivelesDefault = ['0.2', '0.4', '0.6'];
    checkboxes.forEach(cb => {
        cb.checked = nivelesDefault.includes(cb.value);
    });
    
    // Limpiar área de resultados globales
    const resultadoArea = document.getElementById('resultadoArea');
    if (resultadoArea) {
        resultadoArea.innerHTML = '<div class="batch-results-accumulated"></div>';
    }
    
    const exportBtn = document.getElementById('exportarPdfBtn');
    if (exportBtn) exportBtn.style.display = 'none';
    
    mostrarInfoTemporal('🧹 Todo limpiado');
}

function seleccionarTodosLosNiveles() {
    const checkboxes = document.querySelectorAll('input[name="nivelJerarquico"]');
    const allChecked = Array.from(checkboxes).every(cb => cb.checked);
    checkboxes.forEach(cb => cb.checked = !allChecked);
}

function seleccionarNivelesDefault() {
    const nivelesDefault = ['0.2', '0.4', '0.6'];
    const checkboxes = document.querySelectorAll('input[name="nivelJerarquico"]');
    checkboxes.forEach(cb => {
        cb.checked = nivelesDefault.includes(cb.value);
    });
}

function mostrarInfoTemporal(mensaje) {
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