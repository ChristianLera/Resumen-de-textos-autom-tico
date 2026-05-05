import pytest
from summarizer import TextSummarizer

class TestTextSummarizer:
    
    @pytest.fixture
    def texto_ejemplo(self):
        return """
        El cambio climático es uno de los desafíos más importantes que enfrenta la humanidad.
        El aumento de las temperaturas globales está causando el derretimiento de los glaciares,
        el aumento del nivel del mar y eventos climáticos extremos más frecuentes.
        Los científicos advierten que necesitamos reducir las emisiones de carbono urgentemente
        para evitar consecuencias catastróficas. Las energías renovables como la solar y eólica
        son clave en esta transición. Además, la reforestación y la protección de los ecosistemas
        marinos pueden ayudar a absorber el CO2 de la atmósfera. La cooperación internacional
        es fundamental para abordar este problema global.
        """
    
    def test_inicializacion_bart(self):
        summarizer = TextSummarizer("bart_cnn")
        assert summarizer.modelo_key == "bart_cnn"
        assert summarizer.modelo_info["nombre"] == "BART-Large-CNN"
    
    def test_inicializacion_textrank(self):
        summarizer = TextSummarizer("textrank")
        assert summarizer.modelo_info["tipo"] == "extractive"
    
    def test_resumen_exitoso(self, texto_ejemplo):
        summarizer = TextSummarizer("t5_small")
        resultado = summarizer.resumir(texto_ejemplo, "short")
        assert resultado["exito"] == True
        assert len(resultado["resumen"]) > 0
    
    def test_texto_corto(self):
        summarizer = TextSummarizer("t5_small")
        resultado = summarizer.resumir("Texto muy corto", "short")
        assert resultado["exito"] == False
        assert "50 caracteres" in resultado["error"]
    
    def test_cambio_modelo(self):
        summarizer = TextSummarizer("bart_cnn")
        assert summarizer.cambiar_modelo("t5_small") == True
        assert summarizer.modelo_key == "t5_small"
    
    def test_modelo_invalido(self):
        with pytest.raises(ValueError):
            TextSummarizer("modelo_inexistente")
    
    def test_longitudes_diferentes(self, texto_ejemplo):
        summarizer = TextSummarizer("textrank")
        
        resultado_short = summarizer.resumir(texto_ejemplo, "short")
        resultado_medium = summarizer.resumir(texto_ejemplo, "medium")
        resultado_long = summarizer.resumir(texto_ejemplo, "long")
        
        assert resultado_short["exito"] == True
        assert resultado_medium["exito"] == True
        assert resultado_long["exito"] == True
    
    def test_modelos_disponibles(self):
        modelos = TextSummarizer.get_modelos_disponibles()
        assert "bart_cnn" in modelos
        assert "t5_small" in modelos
        assert "pegasus" in modelos
        assert len(modelos) >= 5
