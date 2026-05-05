"""
Módulo para extraer texto de URLs - Versión simplificada y robusta
Solo usa requests y BeautifulSoup, sin dependencias problemáticas
Autor: Christian Lera
"""

import requests
from bs4 import BeautifulSoup
import logging
import re

logger = logging.getLogger(__name__)

class WebScraper:
    """Extrae contenido textual de URLs usando solo requests y BeautifulSoup"""
    
    @staticmethod
    def extraer_texto(url: str) -> dict:
        """
        Extrae el texto principal de una URL
        
        Args:
            url: URL del artículo o página web
        
        Returns:
            Dict con título, texto y metadatos
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
            
            logger.info(f"🌐 Extrayendo URL: {url}")
            response = requests.get(url, timeout=15, headers=headers)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Eliminar elementos no deseados
            for tag in soup(['script', 'style', 'nav', 'footer', 'header', 'aside', 'noscript', 'meta', 'link']):
                tag.decompose()
            
            # Buscar contenido principal con múltiples selectores
            main_content = None
            selectores = [
                'main', 'article', '.post-content', '.article-content', 
                '.entry-content', '#content', '.content', '.post-body',
                '.story-content', '.noticia-contenido', '.texto-articulo'
            ]
            
            for selector in selectores:
                main_content = soup.select_one(selector)
                if main_content:
                    logger.info(f"✅ Contenido encontrado con selector: {selector}")
                    break
            
            if main_content is None:
                main_content = soup.body if soup.body else soup
                logger.info("⚠️ Usando body completo como fallback")
            
            # Extraer texto
            texto = main_content.get_text(separator='\n', strip=True)
            
            # Limpiar texto: eliminar líneas vacías y normalizar espacios
            lineas = [line.strip() for line in texto.split('\n') if line.strip()]
            texto = '\n'.join(lineas)
            
            # Limpiar múltiples espacios y caracteres extraños
            texto = re.sub(r'\s+', ' ', texto)
            texto = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', texto)
            
            # Obtener título
            title_tag = soup.find('title')
            titulo = title_tag.get_text().strip() if title_tag else "Sin título"
            
            # Limpiar título
            titulo = re.sub(r'\s+', ' ', titulo)
            
            # Limitar texto a 50000 caracteres para no saturar los modelos
            texto_original_len = len(texto)
            if len(texto) > 50000:
                texto = texto[:50000]
                logger.info(f"📏 Texto truncado de {texto_original_len} a 50000 caracteres")
            
            logger.info(f"✅ Extracción exitosa: {len(texto)} caracteres, título: {titulo[:50]}...")
            
            return {
                "exito": True,
                "titulo": titulo,
                "texto": texto,
                "url": url,
                "longitud_original": texto_original_len
            }
            
        except requests.exceptions.Timeout:
            logger.error(f"⏰ Timeout extrayendo {url}")
            return {
                "exito": False, 
                "error": "Tiempo de espera agotado. La URL no responde.", 
                "texto": None
            }
        except requests.exceptions.RequestException as e:
            logger.error(f"🔌 Error de conexión: {e}")
            return {
                "exito": False, 
                "error": f"Error de conexión: {str(e)}", 
                "texto": None
            }
        except Exception as e:
            logger.error(f"❌ Error extrayendo {url}: {e}")
            return {
                "exito": False, 
                "error": str(e), 
                "texto": None
            }
