from langchain.agents import Tool
import requests
import re

def traducir(texto: str, destino: str = "es", origen: str = None) -> str:
    """Traduce el texto usando la API gratuita de MyMemory. Por defecto traduce al español."""
    # Mapeo de nombres a códigos ISO
    idiomas = {
        "español": "es", "ingles": "en", "inglés": "en", "frances": "fr", "francés": "fr", "aleman": "de", "alemán": "de", "italiano": "it", "portugues": "pt", "portugués": "pt",
        "es": "es", "en": "en", "fr": "fr", "de": "de", "it": "it", "pt": "pt"
    }
    # Normalizar destino
    destino = destino.strip().lower()
    destino = idiomas.get(destino, destino[:2])
    # Si no se especifica origen, asumir 'es' si destino es 'en', o 'en' si destino es 'es', o 'es' por defecto
    if not origen or origen.lower() in ["auto", "", None]:
        if destino == "en":
            origen = "es"
        elif destino == "es":
            origen = "en"
        else:
            origen = "es"
    else:
        origen = origen.strip().lower()
        origen = idiomas.get(origen, origen[:2])
    url = "https://api.mymemory.translated.net/get"
    params = {"q": texto, "langpair": f"{origen}|{destino}"}
    try:
        resp = requests.get(url, params=params)
        data = resp.json()
        return data["responseData"]["translatedText"]
    except Exception as e:
        return f"Error en la traducción: {e}"

plugin = Tool(
    name="Traducción Automática",
    func=traducir,
    description="Traduce texto a otro idioma usando MyMemory. Por defecto traduce al español. Puede especificar el idioma destino con el parámetro 'destino'."
) 