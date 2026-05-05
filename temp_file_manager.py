"""
Gestor de archivos temporales con limpieza automática
Para procesamiento por lotes con persistencia temporal
"""

import os
import hashlib
import threading
import time
import shutil
from datetime import datetime, timedelta
from typing import Optional, Dict, List
import logging

logger = logging.getLogger(__name__)

class TempFileManager:
    """Gestiona archivos temporales con limpieza automática después de X horas"""
    
    def __init__(self, temp_dir: str = "temp_batch_files", expiration_hours: int = 24):
        self.temp_dir = temp_dir
        self.expiration_hours = expiration_hours
        self.metadata_file = os.path.join(temp_dir, "metadata.json")
        self._lock = threading.Lock()
        
        # Crear directorio si no existe
        os.makedirs(self.temp_dir, exist_ok=True)
        
        # Cargar o crear metadatos
        self.metadata = self._load_metadata()
        
        # Iniciar hilo de limpieza
        self._start_cleanup_thread()
        
        logger.info(f"✅ TempFileManager inicializado: {temp_dir}, expiración: {expiration_hours}h")
    
    def _load_metadata(self) -> Dict:
        """Carga metadatos de archivos temporales"""
        if os.path.exists(self.metadata_file):
            import json
            with open(self.metadata_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"files": {}, "next_cleanup": None}
    
    def _save_metadata(self):
        """Guarda metadatos"""
        import json
        with open(self.metadata_file, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, ensure_ascii=False, indent=2)
    
    def _get_file_hash(self, file_content: bytes) -> str:
        """Calcula hash SHA256 del contenido para detectar duplicados"""
        return hashlib.sha256(file_content).hexdigest()
    
    def save_file(self, filename: str, content: bytes, original_name: str) -> Dict:
        """
        Guarda un archivo temporalmente
        
        Returns:
            Dict con: file_id, file_path, hash, size, expires_at
        """
        with self._lock:
            file_hash = self._get_hash(content)
            
            # Verificar si ya existe (detección de duplicados)
            for file_id, info in self.metadata["files"].items():
                if info.get("hash") == file_hash:
                    logger.info(f"📎 Archivo duplicado detectado: {original_name} -> {info['original_name']}")
                    # Actualizar expiry para mantenerlo vivo
                    info["expires_at"] = (datetime.now() + timedelta(hours=self.expiration_hours)).isoformat()
                    info["last_accessed"] = datetime.now().isoformat()
                    self._save_metadata()
                    return {
                        "file_id": file_id,
                        "file_path": info["file_path"],
                        "hash": file_hash,
                        "size": info["size"],
                        "expires_at": info["expires_at"],
                        "is_duplicate": True
                    }
            
            # Crear nuevo archivo
            file_id = hashlib.md5(f"{filename}_{time.time()}".encode()).hexdigest()[:12]
            safe_filename = f"{file_id}_{os.path.basename(original_name)}"
            file_path = os.path.join(self.temp_dir, safe_filename)
            
            # Guardar contenido
            with open(file_path, 'wb') as f:
                f.write(content)
            
            expires_at = datetime.now() + timedelta(hours=self.expiration_hours)
            
            # Guardar metadatos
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
            
            logger.info(f"💾 Archivo guardado: {original_name} ({len(content)} bytes) -> {file_id}")
            
            return {
                "file_id": file_id,
                "file_path": file_path,
                "hash": file_hash,
                "size": len(content),
                "expires_at": expires_at.isoformat(),
                "is_duplicate": False
            }
    
    def get_file(self, file_id: str) -> Optional[str]:
        """Obtiene la ruta de un archivo por ID y actualiza last_accessed"""
        with self._lock:
            if file_id in self.metadata["files"]:
                info = self.metadata["files"][file_id]
                if os.path.exists(info["file_path"]):
                    info["last_accessed"] = datetime.now().isoformat()
                    self._save_metadata()
                    return info["file_path"]
                else:
                    # Archivo no existe, limpiar metadata
                    del self.metadata["files"][file_id]
                    self._save_metadata()
            return None
    
    def delete_file(self, file_id: str):
        """Elimina un archivo temporal manualmente"""
        with self._lock:
            if file_id in self.metadata["files"]:
                info = self.metadata["files"][file_id]
                if os.path.exists(info["file_path"]):
                    os.remove(info["file_path"])
                del self.metadata["files"][file_id]
                self._save_metadata()
                logger.info(f"🗑️ Archivo eliminado manualmente: {file_id}")
    
    def cleanup_expired(self):
        """Elimina archivos expirados"""
        with self._lock:
            now = datetime.now()
            expired = []
            
            for file_id, info in self.metadata["files"].items():
                expires_at = datetime.fromisoformat(info["expires_at"])
                if now > expires_at:
                    expired.append(file_id)
                    # Eliminar archivo físico
                    if os.path.exists(info["file_path"]):
                        os.remove(info["file_path"])
                        logger.info(f"🗑️ Archivo expirado eliminado: {info['original_name']}")
            
            # Eliminar de metadata
            for file_id in expired:
                del self.metadata["files"][file_id]
            
            if expired:
                self._save_metadata()
                logger.info(f"🧹 Limpieza completada: {len(expired)} archivos eliminados")
    
    def _start_cleanup_thread(self):
        """Inicia hilo de limpieza automática cada hora"""
        def cleanup_loop():
            while True:
                time.sleep(3600)  # Cada hora
                self.cleanup_expired()
        
        thread = threading.Thread(target=cleanup_loop, daemon=True)
        thread.start()
        logger.info("🔄 Hilo de limpieza automática iniciado (cada 1 hora)")
    
    def get_stats(self) -> Dict:
        """Estadísticas de archivos temporales"""
        with self._lock:
            total_size = sum(info["size"] for info in self.metadata["files"].values())
            return {
                "total_files": len(self.metadata["files"]),
                "total_size_mb": total_size / (1024 * 1024),
                "expiration_hours": self.expiration_hours
            }
