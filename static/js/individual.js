// ============================================
// RESUMEN INDIVIDUAL (TEXTO)
// ============================================

async function resumirTexto() {
    const texto = document.getElementById('textoInput').value;
    const modelo = document.getElementById('modeloSelect').value;
    const longitud = document.getElementById('longitudSelect').value;

    if (!texto || texto.length < 50) {
        mostrarErrorGlobal('El texto debe tener al menos 50 caracteres');
        return;
    }

    mostrarLoader(true);
    mostrarProgreso(true, "Analizando texto...");
    
    let progresoInterval = setInterval(() => {
        const fill = document.getElementById('progressFill');
        let currentWidth = parseInt(fill.style.width) || 0;
        if (currentWidth < 90) {
            const nuevoWidth = currentWidth + 10;
            fill.style.width = nuevoWidth + '%';
            fill.textContent = nuevoWidth + '%';
            document.getElementById('progressText').textContent = `Procesando... ${nuevoWidth}%`;
        }
    }, 500);
    
    try {
        const response = await fetch('/resumir', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ texto, modelo, longitud })
        });
        const data = await response.json();
        clearInterval(progresoInterval);
        actualizarProgreso(100, "¡Completado!");

        if (data.exito) {
            let tituloMostrar = "📝 Texto original (inicio):";
            let preview = texto.substring(0, 300) + (texto.length > 300 ? '...' : '');
            mostrarResultadoGlobal(data.resumen, data.modelo, data.comprension, tituloMostrar, preview, false);
        } else {
            mostrarErrorGlobal(data.error);
        }
    } catch (error) {
        clearInterval(progresoInterval);
        mostrarErrorGlobal('Error de conexión: ' + error.message);
    } finally {
        setTimeout(() => {
            mostrarProgreso(false);
            mostrarLoader(false);
        }, 500);
    }
}

// ============================================
// RESUMEN URL
// ============================================

async function resumirURL() {
    const url = document.getElementById('urlInput').value;
    const modelo = document.getElementById('modeloUrlSelect').value;
    const longitud = document.getElementById('longitudUrlSelect').value;

    if (!url) {
        mostrarErrorGlobal('Ingresa una URL válida');
        return;
    }

    mostrarLoader(true);
    mostrarProgreso(true, "Conectando con la URL...");
    actualizarProgreso(10, "Extrayendo contenido...");

    setTimeout(() => actualizarProgreso(30, "Analizando contenido..."), 500);
    setTimeout(() => actualizarProgreso(50, "Procesando texto..."), 1000);

    try {
        const response = await fetch('/resumir_url', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url, modelo, longitud })
        });
        actualizarProgreso(80, "Generando resumen...");
        const data = await response.json();

        if (data.exito) {
            actualizarProgreso(100, "¡Completado!");
            let tituloMostrar = `🔗 URL: ${data.titulo || 'Sin título'}`;
            let preview = url;
            mostrarResultadoGlobal(data.resumen, data.modelo, data.comprension, tituloMostrar, preview, false);
        } else {
            mostrarErrorGlobal(data.error || "Error al procesar la URL");
        }
    } catch (error) {
        mostrarErrorGlobal('Error de conexión: ' + error.message);
    } finally {
        setTimeout(() => {
            mostrarProgreso(false);
            mostrarLoader(false);
        }, 800);
    }
}

// ============================================
// RESUMEN ARCHIVO
// ============================================

async function resumirArchivo() {
    const archivo = document.getElementById('archivoInput').files[0];
    const modelo = document.getElementById('modeloArchivoSelect').value;
    const longitud = document.getElementById('longitudArchivoSelect').value;

    if (!archivo) {
        mostrarErrorGlobal('Selecciona un archivo');
        return;
    }

    mostrarLoader(true);
    mostrarProgreso(true, "Cargando archivo...");
    actualizarProgreso(10, "Leyendo archivo...");

    const formData = new FormData();
    formData.append('archivo', archivo);
    formData.append('modelo', modelo);
    formData.append('longitud', longitud);

    const tamanoMB = archivo.size / (1024 * 1024);
    const tiempoEstimado = Math.min(30000, Math.max(5000, tamanoMB * 2000));
    let progresoInterval = setInterval(() => {
        const fill = document.getElementById('progressFill');
        let currentWidth = parseInt(fill.style.width) || 10;
        if (currentWidth < 80) {
            const nuevoWidth = currentWidth + 5;
            fill.style.width = nuevoWidth + '%';
            fill.textContent = nuevoWidth + '%';
            document.getElementById('progressText').textContent = `Procesando archivo (${Math.round(nuevoWidth)}%)...`;
        }
    }, tiempoEstimado / 15);

    try {
        const response = await fetch('/procesar_archivo', { method: 'POST', body: formData });
        clearInterval(progresoInterval);
        actualizarProgreso(90, "Generando resumen final...");
        const data = await response.json();

        if (data.exito) {
            actualizarProgreso(100, "¡Completado!");
            let tituloMostrar = `📁 Archivo: ${archivo.name}`;
            let preview = `Nombre: ${archivo.name} (${(archivo.size / 1024).toFixed(2)} KB)`;
            mostrarResultadoGlobal(data.resumen, data.modelo, data.comprension, tituloMostrar, preview, false);
        } else {
            mostrarErrorGlobal(data.error || "Error procesando archivo");
        }
    } catch (error) {
        clearInterval(progresoInterval);
        mostrarErrorGlobal('Error: ' + error.message);
    } finally {
        setTimeout(() => {
            mostrarProgreso(false);
            mostrarLoader(false);
        }, 500);
    }
}