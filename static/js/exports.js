// ============================================
// EXPORTACIONES
// ============================================

function exportarItemPDF(index) {
    const item = batchResultados[index];
    if (!item || item.estado !== 'completado') return;
    
    fetch('/exportar_pdf', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            titulo: `${item.tipo === 'text' ? 'Texto' : 'URL'} ${item.indice}`,
            resumen: item.resumen,
            modelo: item.modelo
        })
    }).then(response => response.blob()).then(blob => {
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `resumen_${item.indice}.pdf`;
        a.click();
        window.URL.revokeObjectURL(url);
    }).catch(error => console.error(error));
}

async function exportarBatchCSV() {
    const completados = batchResultados.filter(r => r.estado === 'completado');
    if (completados.length === 0) {
        mostrarErrorBatch('No hay resultados para exportar');
        return;
    }
    
    let csv = '"Índice","Tipo","Contenido/Título","Resumen","Compresión","Tiempo (s)"\n';
    for (const r of completados) {
        const contenido = r.tipo === 'url' ? (r.titulo || r.contenido) : r.contenido.substring(0, 100);
        csv += `"${r.indice}","${r.tipo}","${contenido.replace(/"/g, '""')}","${r.resumen.replace(/"/g, '""').substring(0, 500)}","${r.compresion}","${r.tiempo}"\n`;
    }
    
    const blob = new Blob(["\uFEFF" + csv], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `batch_resultados_${new Date().toISOString().slice(0, 19).replace(/:/g, '-')}.csv`;
    a.click();
    URL.revokeObjectURL(url);
    mostrarInfoBatch('✅ CSV exportado');
}

async function exportarBatchJSON() {
    const completados = batchResultados.filter(r => r.estado === 'completado');
    if (completados.length === 0) {
        mostrarErrorBatch('No hay resultados para exportar');
        return;
    }
    
    const exportData = completados.map(r => ({
        indice: r.indice,
        tipo: r.tipo,
        contenido: r.tipo === 'url' ? r.contenido : r.contenido.substring(0, 200),
        titulo: r.titulo || null,
        resumen: r.resumen,
        compresion: r.compresion,
        tiempo_segundos: r.tiempo,
        modelo: r.modelo,
        fecha: new Date().toISOString()
    }));
    
    const blob = new Blob([JSON.stringify(exportData, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `batch_resultados_${new Date().toISOString().slice(0, 19).replace(/:/g, '-')}.json`;
    a.click();
    URL.revokeObjectURL(url);
    mostrarInfoBatch('✅ JSON exportado');
}

async function exportarBatchZIP() {
    const completados = batchResultados.filter(r => r.estado === 'completado');
    if (completados.length === 0) {
        mostrarErrorBatch('No hay resultados para exportar');
        return;
    }
    
    mostrarInfoBatch('📦 Generando ZIP...');
    
    if (typeof JSZip === 'undefined') {
        const script = document.createElement('script');
        script.src = 'https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js';
        script.onload = () => exportarBatchZIP();
        document.head.appendChild(script);
        return;
    }
    
    const zip = new JSZip();
    for (const r of completados) {
        const response = await fetch('/exportar_pdf', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                titulo: `${r.tipo === 'text' ? 'Texto' : 'URL'} ${r.indice}`,
                resumen: r.resumen,
                modelo: r.modelo
            })
        });
        const blob = await response.blob();
        zip.file(`resumen_${r.indice}.pdf`, blob);
    }
    
    const content = await zip.generateAsync({ type: 'blob' });
    const url = URL.createObjectURL(content);
    const a = document.createElement('a');
    a.href = url;
    a.download = `batch_pdfs_${new Date().toISOString().slice(0, 19).replace(/:/g, '-')}.zip`;
    a.click();
    URL.revokeObjectURL(url);
    mostrarInfoBatch(`✅ ZIP exportado con ${completados.length} PDFs`);
}

async function exportarPDF() {
    if (!ultimoResumen) {
        mostrarErrorGlobal('No hay resumen para exportar');
        return;
    }
    try {
        const response = await fetch('/exportar_pdf', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ titulo: ultimoTitulo || 'Resumen', resumen: ultimoResumen, modelo: ultimoModelo })
        });
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `resumen_${new Date().toISOString().slice(0, 19).replace(/:/g, '-')}.pdf`;
            a.click();
            window.URL.revokeObjectURL(url);
        }
    } catch (error) {
        console.error(error);
    }
}