"""
Sistema de Resumen Automático de Textos - VERSIÓN PROPORCIONAL REAL
Todos los modelos alcanzan el porcentaje deseado usando chunking recursivo
Autor: Christian Lera
"""

import torch
from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.text_rank import TextRankSummarizer
from typing import Dict, List
import nltk
import logging
import math

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

class TextSummarizer:
    
    MODELOS_CATALOGO = {
        "bart_cnn": {
            "nombre": "BART-Large-CNN",
            "modelo_id": "facebook/bart-large-cnn",
            "tipo": "abstractive",
            "calidad": 5,
            "max_input_tokens": 1024,
            "max_output_tokens": 142,
        },
        "pegasus": {
            "nombre": "Pegasus-CNN",
            "modelo_id": "google/pegasus-cnn_dailymail",
            "tipo": "abstractive",
            "calidad": 5,
            "max_input_tokens": 1024,
            "max_output_tokens": 128,
        },
        "t5_base": {
            "nombre": "T5-Base",
            "modelo_id": "t5-base",
            "tipo": "abstractive",
            "calidad": 4,
            "max_input_tokens": 512,
            "max_output_tokens": 150,
        },
        "t5_small": {
            "nombre": "T5-Small",
            "modelo_id": "t5-small",
            "tipo": "abstractive",
            "calidad": 3,
            "max_input_tokens": 512,
            "max_output_tokens": 150,
        },
        "led_large": {
            "nombre": "LED-Large",
            "modelo_id": "allenai/led-large-16384",
            "tipo": "abstractive",
            "calidad": 4,
            "max_input_tokens": 16384,
            "max_output_tokens": 512,
        },
        "long_t5": {
            "nombre": "LongT5",
            "modelo_id": "google/long-t5-tglobal-base",
            "tipo": "abstractive",
            "calidad": 4,
            "max_input_tokens": 4096,
            "max_output_tokens": 300,
        },
        "bigbird_pegasus": {
            "nombre": "BigBird-Pegasus",
            "modelo_id": "google/bigbird-pegasus-large-arxiv",
            "tipo": "abstractive",
            "calidad": 4,
            "max_input_tokens": 4096,
            "max_output_tokens": 200,
        },
        "textrank": {
            "nombre": "TextRank (Extractivo)",
            "modelo_id": "extractive",
            "tipo": "extractive",
            "calidad": 3,
            "max_input_tokens": 999999,
            "max_output_tokens": 999999,
        },
        "gpt2": {
            "nombre": "GPT-2",
            "modelo_id": "gpt2",
            "tipo": "generative",
            "calidad": 3,
            "max_input_tokens": 1024,
            "max_output_tokens": 200,
        }
    }
    
    def __init__(self, modelo_key: str = "textrank", device: str = None):
        if modelo_key not in self.MODELOS_CATALOGO:
            raise ValueError(f"Modelo {modelo_key} no válido")
        
        self.modelo_key = modelo_key
        self.modelo_info = self.MODELOS_CATALOGO[modelo_key]
        self.device = device if device else ('cuda' if torch.cuda.is_available() else 'cpu')
        self.pipeline = None
        self.tokenizer = None
        self.model = None
        self.summarizer = None
        
        logger.info(f"📌 Inicializando: {self.modelo_info['nombre']}")
        
        if self.modelo_info['tipo'] == 'abstractive':
            self._load_abstractive_model()
        elif self.modelo_info['tipo'] == 'generative':
            self._load_generative_model()
        else:
            self.summarizer = TextRankSummarizer()
            logger.info(f"✅ TextRank listo")
    
    def _load_abstractive_model(self):
        try:
            modelo_id = self.modelo_info['modelo_id']
            self.pipeline = pipeline(
                'summarization',
                model=modelo_id,
                tokenizer=modelo_id,
                device=0 if self.device == 'cuda' else -1
            )
            logger.info(f"✅ {self.modelo_info['nombre']} cargado")
        except Exception as e:
            logger.error(f"Error: {e}")
            self.pipeline = pipeline('summarization', model='t5-small', device=0 if self.device == 'cuda' else -1)
            self.modelo_info = self.MODELOS_CATALOGO['t5_small']
    
    def _load_generative_model(self):
        try:
            from transformers import GPT2LMHeadModel
            modelo_id = self.modelo_info['modelo_id']
            self.tokenizer = AutoTokenizer.from_pretrained(modelo_id)
            self.model = GPT2LMHeadModel.from_pretrained(modelo_id)
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            if self.device == 'cuda':
                self.model = self.model.cuda()
            logger.info(f"✅ {self.modelo_info['nombre']} cargado")
        except Exception as e:
            logger.error(f"Error: {e}")
            self.pipeline = pipeline('summarization', model='t5-small', device=0 if self.device == 'cuda' else -1)
            self.modelo_info = self.MODELOS_CATALOGO['t5_small']
            self.modelo_info['tipo'] = 'abstractive'
    
    def _dividir_en_fragmentos(self, texto: str, num_fragmentos: int) -> List[str]:
        """Divide el texto en N fragmentos aproximadamente iguales por oraciones"""
        oraciones = nltk.sent_tokenize(texto, language='spanish')
        total_oraciones = len(oraciones)
        
        if total_oraciones <= num_fragmentos:
            return [texto]
        
        oraciones_por_fragmento = math.ceil(total_oraciones / num_fragmentos)
        fragmentos = []
        
        for i in range(0, total_oraciones, oraciones_por_fragmento):
            fragmento = ' '.join(oraciones[i:i + oraciones_por_fragmento])
            fragmentos.append(fragmento)
        
        return fragmentos
    
    def _resumir_fragmento(self, texto: str, max_palabras: int) -> str:
        """Resume UN fragmento con el modelo - FORZANDO la longitud deseada"""
        max_output = self.modelo_info['max_output_tokens']
        
        # CRÍTICO: Usar max_palabras como límite, respetando el máximo del modelo
        max_len = min(max_palabras, max_output)
        min_len = max(20, max_len // 2)
        
        logger.info(f"      → Fragmento: objetivo {max_palabras} palabras, max_len={max_len}")
        
        # Limitar entrada
        max_input_chars = self.modelo_info['max_input_tokens'] * 4
        texto_original = texto
        if len(texto) > max_input_chars:
            # Tomar partes clave del texto (principio y final para mantener contexto)
            inicio = texto[:max_input_chars//2]
            final = texto[-max_input_chars//2:]
            texto = inicio + " " + final
            logger.info(f"      → Texto truncado de {len(texto_original)} a {len(texto)} chars")
        
        try:
            if self.modelo_info['tipo'] == 'abstractive':
                input_text = texto
                if 't5' in self.modelo_info['modelo_id']:
                    input_text = f"summarize: {input_text}"
                
                # PARÁMETROS CLAVE para forzar longitud
                resultado = self.pipeline(
                    input_text,
                    max_length=max_len,
                    min_length=min_len,
                    truncation=True,
                    do_sample=False,  # Evitar respuestas aleatorias
                    num_beams=4,      # Mejor calidad
                    early_stopping=False  # No cortar antes
                )
                resumen = resultado[0]['summary_text']
                logger.info(f"      → Generado: {len(resumen.split())} palabras (de {max_len} máx)")
                return resumen
                
            elif self.modelo_info['tipo'] == 'generative':
                prompt = f"Resume el siguiente texto en español de forma detallada:\n\n{texto[:1500]}\n\nResumen detallado:"
                inputs = self.tokenizer(prompt, return_tensors="pt", max_length=1024, truncation=True)
                if self.device == 'cuda':
                    inputs = {k: v.cuda() for k, v in inputs.items()}
                with torch.no_grad():
                    outputs = self.model.generate(
                        inputs["input_ids"],
                        max_length=max_len,
                        min_length=min_len,
                        temperature=0.7,
                        do_sample=True,
                        num_beams=4,
                        early_stopping=False,
                        pad_token_id=self.tokenizer.eos_token_id
                    )
                resumen = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
                if "Resumen detallado:" in resumen:
                    resumen = resumen.split("Resumen detallado:")[-1].strip()
                return resumen
                
            else:
                # TextRank: número de oraciones proporcional
                oraciones = nltk.sent_tokenize(texto, language='spanish')
                # Estimar palabras por oración (aprox 20)
                oraciones_necesarias = max(3, max_palabras // 20)
                num_oraciones = min(len(oraciones), oraciones_necesarias)
                parser = PlaintextParser.from_string(texto, Tokenizer("spanish"))
                oraciones_resumen = self.summarizer(parser.document, num_oraciones)
                resultado = ' '.join(str(o) for o in oraciones_resumen)
                logger.info(f"      → TextRank: {len(resultado.split())} palabras de {max_palabras} objetivo")
                return resultado
                
        except Exception as e:
            logger.error(f"Error en resumen: {e}")
            # Fallback: primeras N oraciones
            oraciones = nltk.sent_tokenize(texto, language='spanish')
            num = max(3, min(len(oraciones), max_palabras // 20))
            return ' '.join(oraciones[:num])
    
    def resumir(self, texto: str, longitud: str = "medium") -> Dict:
        """Genera resumen que REALMENTE alcanza la proporción deseada"""
        if not texto or len(texto.strip()) < 50:
            return {"exito": False, "error": "Mínimo 50 caracteres", "resumen": None}
        
        try:
            # ============================================================
            # CORRECCIÓN: Aceptar tanto "0.4" como "medium"
            # ============================================================
            if isinstance(longitud, str) and longitud.replace('.', '').replace('-', '').isdigit():
                # Caso: llega "0.2", "0.4", "0.6", etc.
                proporcion = float(longitud)
            elif longitud in ["short", "medium", "long"]:
                # Caso: llega "short", "medium", "long"
                proporcion = {"short": 0.2, "medium": 0.4, "long": 0.6}.get(longitud, 0.4)
            else:
                # Intentar convertir a float directamente
                try:
                    proporcion = float(longitud)
                except:
                    proporcion = 0.4
            
            # Asegurar que la proporción está entre 0.1 y 0.9
            proporcion = max(0.1, min(proporcion, 0.9))
            
            # Calcular palabras objetivo
            palabras_originales = len(texto) / 5
            palabras_objetivo = max(50, int(palabras_originales * proporcion))
            
            logger.info(f"📊 Original: {len(texto)} chars (~{palabras_originales:.0f} palabras)")
            logger.info(f"🎯 OBJETIVO: {palabras_objetivo} palabras ({proporcion*100:.0f}%)")
            logger.info(f"🤖 Modelo: {self.modelo_info['nombre']}")
            logger.info(f"📤 Límite del modelo: {self.modelo_info['max_output_tokens']} palabras por fragmento")
            
            # 2. Para TextRank, es simple (sin límite)
            if self.modelo_info['tipo'] == 'extractive':
                oraciones = nltk.sent_tokenize(texto, language='spanish')
                num_oraciones = max(5, int(len(oraciones) * proporcion))
                parser = PlaintextParser.from_string(texto, Tokenizer("spanish"))
                oraciones_resumen = self.summarizer(parser.document, num_oraciones)
                resumen = ' '.join(str(o) for o in oraciones_resumen)
                
                return {
                    "exito": True,
                    "resumen": resumen,
                    "modelo": self.modelo_info['nombre'],
                    "tipo": self.modelo_info['tipo'],
                    "longitud_original": len(texto),
                    "longitud_resumen": len(resumen),
                    "compresion": f"{(len(resumen)/len(texto)*100):.1f}%",
                    "proporcion": f"{proporcion*100:.0f}%"
                }
            
            # 3. Para modelos con límite, usar fragmentación con factor de seguridad
            max_por_fragmento = self.modelo_info['max_output_tokens']
            
            # Calcular cuántos fragmentos necesitamos (usar factor de seguridad más alto)
            num_fragmentos_necesarios = max(2, math.ceil(palabras_objetivo / (max_por_fragmento * 0.7)))
            logger.info(f"📦 Usando {num_fragmentos_necesarios} fragmentos (con factor de seguridad)")
            
            # Dividir el texto original en fragmentos
            fragmentos = self._dividir_en_fragmentos(texto, num_fragmentos_necesarios)
            logger.info(f"📄 Texto dividido en {len(fragmentos)} fragmentos")
            
            # Cada fragmento debe aportar aproximadamente objetivo/num_fragmentos
            palabras_por_fragmento = max(40, int(palabras_objetivo / num_fragmentos_necesarios * 1.2))
            logger.info(f"📝 Objetivo por fragmento: ~{palabras_por_fragmento} palabras")
            
            # Resumir cada fragmento
            resumenes = []
            total_palabras = 0
            for i, frag in enumerate(fragmentos):
                logger.info(f"🔄 Fragmento {i+1}/{len(fragmentos)} ({len(frag)} chars)")
                resumen_frag = self._resumir_fragmento(frag, palabras_por_fragmento)
                resumenes.append(resumen_frag)
                total_palabras += len(resumen_frag.split())
                logger.info(f"   → Acumulado: {total_palabras}/{palabras_objetivo} palabras")
            
            # Combinar todos los resúmenes
            resumen_completo = ' '.join(resumenes)
            palabras_obtenidas = len(resumen_completo.split())
            
            logger.info(f"✅ Resumen final: {palabras_obtenidas}/{palabras_objetivo} palabras")
            
            # Si aún falta mucho texto, ajustar añadiendo más fragmentos
            if palabras_obtenidas < palabras_objetivo * 0.8:
                logger.info(f"⚠️ Solo se obtuvo {palabras_obtenidas} palabras, añadiendo más fragmentos...")
                fragmentos_extra = self._dividir_en_fragmentos(texto, num_fragmentos_necesarios * 2)
                for frag in fragmentos_extra[len(fragmentos):]:
                    resumen_extra = self._resumir_fragmento(frag, palabras_por_fragmento)
                    resumen_completo += " " + resumen_extra
                    palabras_obtenidas = len(resumen_completo.split())
                    if palabras_obtenidas >= palabras_objetivo:
                        break
                logger.info(f"   → Después de ajuste: {palabras_obtenidas}/{palabras_objetivo} palabras")
            
            # Limitar exactamente a las palabras deseadas
            palabras_finales = resumen_completo.split()
            if len(palabras_finales) > palabras_objetivo:
                resumen_completo = ' '.join(palabras_finales[:palabras_objetivo])
                palabras_obtenidas = len(resumen_completo.split())
            
            compresion = (len(resumen_completo) / len(texto)) * 100 if len(texto) > 0 else 0
            
            return {
                "exito": True,
                "resumen": resumen_completo,
                "modelo": self.modelo_info['nombre'],
                "tipo": self.modelo_info['tipo'],
                "longitud_original": len(texto),
                "longitud_resumen": len(resumen_completo),
                "compresion": f"{compresion:.1f}%",
                "proporcion": f"{proporcion*100:.0f}%"
            }
            
        except Exception as e:
            logger.error(f"Error: {e}")
            return {"exito": False, "error": str(e), "resumen": None}
    
    def cambiar_modelo(self, nuevo_modelo_key: str):
        if nuevo_modelo_key == self.modelo_key:
            return True
        
        logger.info(f"🔄 Cambiando a {nuevo_modelo_key}")
        
        self.pipeline = None
        self.model = None
        self.tokenizer = None
        self.summarizer = None
        
        self.modelo_key = nuevo_modelo_key
        self.modelo_info = self.MODELOS_CATALOGO[nuevo_modelo_key]
        
        if self.modelo_info['tipo'] == 'abstractive':
            self._load_abstractive_model()
        elif self.modelo_info['tipo'] == 'generative':
            self._load_generative_model()
        else:
            self.summarizer = TextRankSummarizer()
        
        return True
    
    @staticmethod
    def get_modelos_disponibles() -> Dict:
        return TextSummarizer.MODELOS_CATALOGO
