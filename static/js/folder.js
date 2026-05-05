// ============================================
// PROCESAR CARPETA
// ============================================

async function procesarCarpeta() {
    const carpeta = document.getElementById('folderPath').value;
    const modelo = document.getElementById('folderModelo').value;
    const longitud = document.getElementById('longitudSelect').value;
    if (!carpeta) {
        mostrarErrorGlobal('Ingresa la ruta de la carpeta');
        return;
    }
    mostrarLoader(true);
    mostrarProgreso(true, "Procesando carpeta...");
    
    try {
        const response = await fetch('/procesar_carpeta', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ carpeta_path: carpeta, modelo, longitud })
        });
        const data = await response.json();
        if (data.exito) {
            actualizarProgreso(100, "¡Completado!");
            let resumenCompleto = `<strong>✅ Procesados:</strong> ${data.exitosos}/${data.total} archivos<br><br>`;
            data.resultados.slice(0, 5).forEach(r => {
                if (r.exito) {
                    resumenCompleto += `<strong>📄 ${r.archivo}:</strong><br>${r.resumen.substring(0, 300)}...<br><br>`;
                }
            });
            let tituloMostrar = "📁 Procesamiento de carpeta";
            let preview = `Carpeta: ${carpeta} - ${data.total} archivos`;
            mostrarResultadoGlobal(resumenCompleto, modelo, `${data.exitosos}/${data.total} archivos`, tituloMostrar, preview, false);
            document.getElementById('folderResultados').innerHTML = `<div class="result-container">✅ Carpeta procesada - ver arriba</div>`;
        }
    } catch (error) {
        mostrarErrorGlobal('Error: ' + error.message);
    } finally {
        setTimeout(() => {
            mostrarProgreso(false);
            mostrarLoader(false);
        }, 500);
    }
}