from langchain.agents import Tool

def saludar(nombre: str = "amigo") -> str:
    """Devuelve un saludo personalizado."""
    return f"¡Hola, {nombre}! ¿En qué puedo ayudarte hoy?"

plugin = Tool(
    name="Saludo",
    func=saludar,
    description="Devuelve un saludo personalizado. Puedes pasar un nombre como argumento."
) 