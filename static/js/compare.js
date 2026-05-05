// ============================================
// COMPARAR 9 MODELOS CON PROPORCIÓN SELECCIONABLE
// ============================================

async function compararTodosModelos() {
    const texto = document.getElementById('compareTexto').value;
    const longitud = document.getElementById('longitudCompareSelect').value;
    
    if (!texto || texto.length < 100) {
        mostrarErrorGlobal('Ingresa texto para comparar (mínimo 100 caracteres)');
        return;
    }
    
    const porcentaje = Math.round(parseFloat(longitud) * 100);
    
    mostrarLoader(true);
    mostrarProgreso(true, `Comparando 9 modelos con ${porcentaje}% de proporción... Esto puede tomar un minuto`);
    
    try {
        const response = await fetch('/comparar', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                texto: texto,
                longitud: longitud
            })
        });
        const data = await response.json();
        
        if (data.error) {
            mostrarErrorGlobal(data.error);
            return;
        }
        
        let html = `
            <div style="margin-bottom: 20px; padding: 15px; background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); border-radius: 12px; color: white; text-align: center;">
                <strong>📊 Comparando 9 modelos con ${porcentaje}% del texto original</strong>
                <div style="font-size: 12px; margin-top: 5px;">Texto original: ${texto.length} caracteres (~${Math.round(texto.length/5)} palabras)</div>
            </div>
        `;
        
        html += '<div class="comparison-grid" style="display: grid; grid-template-columns: repeat(auto-fill, minmax(350px, 1fr)); gap: 20px;">';
        
        for (const [nombre, resultado] of Object.entries(data.resultados)) {
            if (resultado.exito === false) {
                html += `
                    <div class="model-card" style="border-left: 4px solid #dc2626;">
                        <div class="model-name">${nombre}</div>
                        <div class="model-summary" style="color: #dc2626;">❌ Error: ${resultado.error}</div>
                    </div>
                `;
            } else {
                html += `
                    <div class="model-card">
                        <div class="model-name">${nombre}</div>
                        <div class="model-type">📊 Compresión: ${resultado.compresion}</div>
                        <div class="model-summary">${resultado.resumen.substring(0, 200)}...</div>
                        <details style="margin-top: 10px;">
                            <summary style="cursor: pointer; color: #2a5298; font-size: 12px;">📄 Ver resumen completo (${resultado.longitud_resumen} caracteres)</summary>
                            <div style="margin-top: 8px; padding: 10px; background: #f8fafc; border-radius: 8px; font-size: 12px; line-height: 1.5;">
                                ${resultado.resumen.replace(/\n/g, '<br>')}
                            </div>
                        </details>
                    </div>
                `;
            }
        }
        html += '</div>';
        
        html += `<div style="margin-top: 20px; padding: 15px; background: #f1f5f9; border-radius: 12px; text-align: center;">
                    <strong>📊 Estadísticas:</strong> ${data.modelos_exitosos}/${data.total_modelos} modelos exitosos
                    <span style="margin-left: 20px;">🎯 Proporción aplicada: ${porcentaje}%</span>
                </div>`;
        
        document.getElementById('compareResultados').innerHTML = html;
        
        // Mostrar también en el área global
        let resumenComparacion = `📊 COMPARACIÓN DE 9 MODELOS (${porcentaje}% del original):\n\n`;
        for (const [nombre, resultado] of Object.entries(data.resultados)) {
            if (resultado.exito !== false) {
                resumenComparacion += `【${nombre}】 (${resultado.compresion})\n${resultado.resumen.substring(0, 300)}...\n\n`;
            }
        }
        
        mostrarResultadoGlobal(
            resumenComparacion.replace(/\n/g, '<br>'),
            "9 Modelos",
            `${data.modelos_exitosos}/${data.total_modelos} exitosos - ${porcentaje}%`,
            "🔄 Comparación completa de 9 modelos",
            texto.substring(0, 300) + (texto.length > 300 ? '...' : ''),
            false
        );
        
    } catch (error) {
        mostrarErrorGlobal('Error: ' + error.message);
    } finally {
        setTimeout(() => {
            mostrarProgreso(false);
            mostrarLoader(false);
        }, 500);
    }
}