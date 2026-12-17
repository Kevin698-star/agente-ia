from langchain.agents import Tool
import wikipedia

def buscar_wikipedia(consulta: str, idioma: str = "es") -> str:
    """Busca un resumen en Wikipedia en el idioma indicado (por defecto español). El idioma puede especificarse como último argumento o detectarse si la consulta termina con un código de idioma."""
    import re
    # Detectar si el usuario especificó el idioma al final de la consulta
    match = re.search(r"(.+?)\s+([a-z]{2})$", consulta.strip(), re.IGNORECASE)
    if match:
        consulta, idioma = match.groups()
        consulta = consulta.strip()
        idioma = idioma.lower()
    try:
        wikipedia.set_lang(idioma)
        resumen = wikipedia.summary(consulta, sentences=3, auto_suggest=True)
        return resumen
    except wikipedia.exceptions.DisambiguationError as e:
        opciones = ', '.join(e.options[:5])
        return f"La búsqueda es ambigua. Algunas opciones: {opciones}"
    except wikipedia.exceptions.PageError:
        return f"No se encontró ningún artículo para '{consulta}' en Wikipedia ({idioma})."
    except Exception as e:
        return f"Error en Wikipedia: {e}"

plugin = Tool(
    name="Wikipedia",
    func=buscar_wikipedia,
    description="Busca un resumen en Wikipedia en el idioma indicado (por defecto español). Puedes especificar el idioma al final, por ejemplo: 'Wikipedia computer science en'."
) 