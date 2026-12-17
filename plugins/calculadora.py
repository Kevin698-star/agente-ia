from langchain.agents import Tool

def calcular(expresion: str) -> str:
    """Evalúa una expresión matemática y devuelve el resultado."""
    try:
        resultado = eval(expresion, {"__builtins__": {}})
        return str(resultado)
    except Exception as e:
        return f"Error en el cálculo: {e}"

plugin = Tool(
    name="Calculadora",
    func=calcular,
    description="Realiza cálculos matemáticos. Proporcione la expresión a calcular, por ejemplo: 2+2*3."
) 