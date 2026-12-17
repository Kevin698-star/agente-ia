import os
import json
import requests
from langchain_community.chat_models import ChatOpenAI, ChatAnthropic
from langchain_core.messages import HumanMessage
from langchain.agents import initialize_agent, AgentType, Tool
from langchain_community.tools import DuckDuckGoSearchRun, ReadFileTool
from langchain_community.llms import HuggingFaceEndpoint
from prompt_toolkit import PromptSession
from prompt_toolkit.completion import WordCompleter
from prompt_toolkit.styles import Style
from prompt_toolkit.history import FileHistory
import importlib.util
import glob
import wikipedia
from dotenv import load_dotenv

load_dotenv()

PROVEEDOR = os.getenv("AGENTE_IA_PROVEEDOR", "gemini").lower()
MEMORIA_PATH = os.getenv("AGENTE_IA_MEMORIA", "memoria_conversacion.json")

# Funciones de memoria persistente

def cargar_memoria(path):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except Exception:
                return []
    return []

def guardar_memoria(path, memoria):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(memoria, f, ensure_ascii=False, indent=2)

# --- GEMINI ---
def obtener_modelos_gemini_disponibles(api_key):
    """Obtiene modelos Gemini que soportan generateContent."""
    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    try:
        response = requests.get(endpoint, timeout=20)
        if response.status_code != 200:
            return []
        data = response.json()
        modelos = []
        for item in data.get("models", []):
            metodos = item.get("supportedGenerationMethods", [])
            nombre = item.get("name", "")
            if "generateContent" in metodos and nombre.startswith("models/"):
                modelos.append(nombre.replace("models/", ""))
        return modelos
    except Exception:
        return []

def consulta_gemini(prompt):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return (
            "[Gemini Error]: Falta GEMINI_API_KEY. "
            "Añádela en tu archivo .env como GEMINI_API_KEY=tu_clave."
        )
    headers = {"Content-Type": "application/json"}
    data = {
        "contents": [
            {"parts": [ {"text": prompt} ]}
        ]
    }
    modelo_preferido = os.getenv("GEMINI_MODEL", "gemini-1.5-flash-latest")
    candidatos = [
        modelo_preferido,
        "gemini-1.5-flash-latest",
        "gemini-1.5-pro-latest",
        "gemini-2.0-flash",
        "gemini-1.5-flash",
    ]
    disponibles = obtener_modelos_gemini_disponibles(api_key)
    for m in disponibles:
        if m not in candidatos:
            candidatos.append(m)
    try:
        ultimo_error = None
        for modelo in candidatos:
            endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent?key={api_key}"
            response = requests.post(endpoint, headers=headers, json=data, timeout=45)
            if response.status_code == 200:
                return response.json()["candidates"][0]["content"]["parts"][0]["text"]
            ultimo_error = f"[Gemini Error {response.status_code}] (modelo {modelo}): {response.text}"
        return ultimo_error or "[Gemini Error]: No se encontró un modelo compatible."
    except Exception as e:
        return f"[Gemini Exception]: {e}"

# Inicialización del modelo LLM según proveedor
if PROVEEDOR == "anthropic":
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise SystemExit(
            "Falta ANTHROPIC_API_KEY. Créala en https://console.anthropic.com/ "
            "y añádela al archivo .env o a las variables de entorno."
        )
    modelo = os.getenv("ANTHROPIC_MODEL", "claude-3-opus-20240229")
    llm = ChatAnthropic(model=modelo)
elif PROVEEDOR == "huggingface":
    modelo = os.getenv("HUGGINGFACE_MODEL", "HuggingFaceH4/zephyr-7b-alpha")
    hf_token = os.getenv("HUGGINGFACEHUB_API_TOKEN", None)
    llm = HuggingFaceEndpoint(repo_id=modelo, huggingfacehub_api_token=hf_token)
elif PROVEEDOR == "gemini":
    modelo = os.getenv("GEMINI_MODEL", "gemini-1.5-flash-latest")
    llm = None  # No inicializar ningún LLM, solo usar consulta_gemini
else:
    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit(
            "Falta OPENAI_API_KEY. Obtén una clave en https://platform.openai.com/api-keys "
            "y añádela al archivo .env (OPENAI_API_KEY=sk-...) o exporta la variable.\n"
            "Alternativa: en .env usa AGENTE_IA_PROVEEDOR=gemini y define GEMINI_API_KEY."
        )
    modelo = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    llm = ChatOpenAI(model=modelo)

def cargar_plugins(directorio="plugins"):
    plugins = []
    nombres_cargados = set()
    print(f"[DEBUG] Buscando plugins en: {directorio}")
    for ruta in glob.glob(f"{directorio}/*.py"):
        nombre_modulo = ruta.replace("/", ".").replace("\\", ".").rstrip(".py").replace(".py", "")
        spec = importlib.util.spec_from_file_location(nombre_modulo, ruta)
        modulo = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(modulo)
            if hasattr(modulo, "plugin"):
                plugin_obj = modulo.plugin
                if plugin_obj.name not in nombres_cargados:
                    print(f"[DEBUG] Plugin cargado: {plugin_obj.name}")
                    plugins.append(plugin_obj)
                    nombres_cargados.add(plugin_obj.name)
                else:
                    pass  # No imprimir nada para duplicados
            else:
                print(f"[DEBUG] El archivo {ruta} no tiene la variable 'plugin'.")
        except Exception as e:
            print(f"[ERROR] Error al cargar el plugin {ruta}: {e}")
    print(f"[DEBUG] Total plugins cargados: {len(plugins)}")
    return plugins

# Herramientas (solo para OpenAI/Anthropic/HuggingFace)
if PROVEEDOR in ["openai", "anthropic", "huggingface"]:
    search = DuckDuckGoSearchRun()
    read_file = ReadFileTool()
    tools = [
        Tool(
            name="Búsqueda Web",
            func=search.run,
            description="Busca información en la web usando DuckDuckGo. Útil para información actual o general."
        ),
        Tool(
            name="Lectura de Archivos",
            func=read_file.run,
            description="Lee el contenido de un archivo de texto local. Proporcione la ruta completa o relativa."
        ),
    ]
    # Cargar plugins dinámicamente
    tools += cargar_plugins()
    print("Herramientas cargadas:")
    for t in tools:
        print("-", t.name)
    # Mensaje de sistema para forzar uso de herramientas
    system_message = (
        "Eres un asistente inteligente con acceso a herramientas y plugins. "
        "Siempre que el usuario solicite una acción que pueda ser realizada por una herramienta o plugin, debes usarla en vez de responder solo con texto. "
        "Si existe una herramienta para enviar emails, úsala para enviar el correo real. Si existe una herramienta para interactuar con el calendario, úsala también. "
        "No expliques cómo hacerlo manualmente, simplemente ejecuta la acción usando la herramienta correspondiente."
    )
    agent = initialize_agent(
        tools,
        llm,
        agent=AgentType.CONVERSATIONAL_REACT_DESCRIPTION,
        verbose=True,
        system_message=system_message
    )

# Estilo de colores para la consola
style = Style.from_dict({
    'user': 'ansicyan bold',
    'agent': 'ansigreen',
    'aviso': 'ansiyellow bold',
    'error': 'ansired bold',
})

# Comandos para autocompletar
comandos = ["salir", "exit", "quit", "buscar_memoria "]
completer = WordCompleter(comandos, ignore_case=True)

# Historial persistente
session = PromptSession(
    history=FileHistory(".historial_agente_ia.txt"),
    completer=completer,
    complete_while_typing=True
)

print(f"Agente iniciado con proveedor: {PROVEEDOR} y modelo: {modelo}")
if PROVEEDOR in ["openai", "anthropic", "huggingface"]:
    print("Herramientas disponibles: búsqueda web, lectura de archivos y plugins dinámicos (calculadora, traducción, Wikipedia, saludo, etc.).")
elif PROVEEDOR == "gemini":
    print("Modo chat simple (Gemini, sin herramientas). Solo preguntas y respuestas.")
else:
    print("Modo chat simple (sin herramientas). Solo preguntas y respuestas.")
print(f"Memoria persistente: {MEMORIA_PATH}")
print("Escribe 'salir' para terminar la conversación.\n")

def print_colored(text, style_name):
    from prompt_toolkit import print_formatted_text, HTML
    print_formatted_text(HTML(f'<{style_name}>{text}</{style_name}>'), style=style)

memoria = cargar_memoria(MEMORIA_PATH)

def buscar_en_memoria(memoria, consulta):
    """Busca mensajes en la memoria que contengan la consulta (insensible a mayúsculas)."""
    consulta = consulta.lower()
    resultados = []
    for i, mensaje in enumerate(memoria):
        if consulta in mensaje.get("content", "").lower():
            resultados.append((i, mensaje))
    return resultados

def resumir_memoria(memoria, proveedor, llm=None):
    """Genera un resumen de los primeros 100 mensajes de la memoria."""
    mensajes_a_resumir = memoria[:100]
    texto = "\n".join([f"{m['role']}: {m['content']}" for m in mensajes_a_resumir])
    prompt = (
        "Resume la siguiente conversación de forma breve y clara, manteniendo los puntos clave y el contexto importante para continuar la charla.\n" + texto
    )
    if proveedor == "gemini":
        resumen = consulta_gemini(prompt)
    else:
        if llm is not None:
            resumen = llm([HumanMessage(content=prompt)]).content
        else:
            resumen = "[No se pudo generar resumen: LLM no disponible]"
    return resumen

# Cargar plugins dinámicamente para todos los proveedores
PLUGINS_CARGADOS = cargar_plugins()

def construir_contexto(memoria, n_turnos=6):
    # Toma los últimos n_turnos*2 mensajes (usuario y agente)
    mensajes = memoria[-n_turnos*2:]
    contexto = "\n".join([f"{m['role']}: {m['content']}" for m in mensajes])
    return contexto

def extraer_texto_respuesta_agente(response):
    """Normaliza la salida de AgentExecutor a texto plano."""
    if isinstance(response, dict):
        return str(response.get("output", response))
    return str(response)

def construir_chat_history(memoria, n_turnos=6):
    """Construye historial en texto para agentes conversacionales."""
    mensajes = memoria[-n_turnos*2:]
    return "\n".join([f"{m['role']}: {m['content']}" for m in mensajes])

def manejar_error_proveedor(error, prompt_fallback):
    """Aplica fallback a Gemini cuando OpenAI no tiene cuota."""
    error_texto = str(error)
    if "insufficient_quota" in error_texto and os.getenv("GEMINI_API_KEY"):
        return consulta_gemini(prompt_fallback)
    return f"[Error]: {error_texto}"

def procesar_mensaje_desde_gui(user_input, get_archivo_subido=None):
    global memoria
    memoria.append({"role": "user", "content": user_input})
    try:
        contexto = construir_contexto(memoria)
        prompt = f"Contexto de la conversación reciente:\n{contexto}\n\nUsuario: {user_input}\nResponde de forma coherente y continua la conversación."
        if PROVEEDOR in ["openai", "anthropic", "huggingface"]:
            chat_history = construir_chat_history(memoria)
            response = extraer_texto_respuesta_agente(
                agent.invoke({"input": prompt, "chat_history": chat_history})
            )
        elif PROVEEDOR == "gemini":
            respuesta_plugin = None
            texto = user_input.lower()
            plugins_dict = {p.name.lower(): p for p in PLUGINS_CARGADOS}
            if any(k in texto for k in ["email", "correo", "envía un email", "enviar un email", "manda un correo", "envía un correo"]):
                plugin = next((p for p in PLUGINS_CARGADOS if "email" in p.name.lower() or "correo" in p.name.lower()), None)
                if plugin:
                    import re
                    match = re.search(r"a ([\w\.-]+@[\w\.-]+) con (?:el )?asunto ['\"]([^'\"]+)['\"] y (?:el )?mensaje ['\"]([^'\"]+)['\"]", user_input, re.IGNORECASE)
                    if match:
                        destinatario, asunto, mensaje = match.groups()
                        respuesta_plugin = plugin.func(destinatario, asunto, mensaje)
            elif any(k in texto for k in ["calcula", "calcular", "resultado de", "cuánto es"]):
                plugin = next((p for p in PLUGINS_CARGADOS if "calculadora" in p.name.lower()), None)
                if plugin:
                    import re
                    match = re.search(r"(?:calcula[r]?|resultado de|cuánto es) (.+)", user_input, re.IGNORECASE)
                    if match:
                        expresion = match.group(1)
                        respuesta_plugin = plugin.func(expresion)
            elif any(k in texto for k in ["traduce", "traducir", "traducción"]):
                plugin = next((p for p in PLUGINS_CARGADOS if "traducci" in p.name.lower()), None)
                if plugin:
                    import re
                    idiomas = {
                        "español": "es", "ingles": "en", "inglés": "en", "frances": "fr", "francés": "fr", "aleman": "de", "alemán": "de", "italiano": "it", "portugues": "pt", "portugués": "pt"
                    }
                    match = re.search(r"traduce (.+) al ([a-záéíóúñ]+)", user_input, re.IGNORECASE)
                    if match:
                        texto_trad, destino = match.groups()
                        destino = destino.strip().lower()
                        destino = idiomas.get(destino, destino[:2])
                        respuesta_plugin = plugin.func(texto_trad, destino)
                    else:
                        match = re.search(r"traduce (.+) de ([a-záéíóúñ]+) a ([a-záéíóúñ]+)", user_input, re.IGNORECASE)
                        if match:
                            texto_trad, origen, destino = match.groups()
                            origen = origen.strip().lower()
                            destino = destino.strip().lower()
                            origen = idiomas.get(origen, origen[:2])
                            destino = idiomas.get(destino, destino[:2])
                            respuesta_plugin = plugin.func(texto_trad, destino, origen)
                        else:
                            match = re.search(r"traduce (.+)", user_input, re.IGNORECASE)
                            if match:
                                texto_trad = match.group(1)
                                respuesta_plugin = plugin.func(texto_trad, "es")
            elif any(k in texto for k in ["wikipedia", "busca en wikipedia", "resumen de wikipedia"]):
                plugin = next((p for p in PLUGINS_CARGADOS if "wikipedia" in p.name.lower()), None)
                if plugin:
                    import re
                    match = re.search(r"wikipedia (.+)", user_input, re.IGNORECASE)
                    if match:
                        consulta = match.group(1)
                        respuesta_plugin = plugin.func(consulta)
            elif any(k in texto for k in ["saluda", "saludo", "saludar"]):
                plugin = next((p for p in PLUGINS_CARGADOS if "saludo" in p.name.lower()), None)
                if plugin:
                    import re
                    match = re.search(r"saluda[ r]?a? ?([\w]*)", user_input, re.IGNORECASE)
                    if match:
                        nombre_saludo = match.group(1) or "amigo"
                        respuesta_plugin = plugin.func(nombre_saludo)
            elif any(k in texto for k in ["calendar", "evento", "eventos", "agenda", "calendario"]):
                plugin = next((p for p in PLUGINS_CARGADOS if "calendar" in p.name.lower()), None)
                if plugin:
                    import re
                    match = re.search(r"(\d{4}-\d{2}-\d{2})", user_input)
                    fecha = match.group(1) if match else None
                    respuesta_plugin = plugin.func(fecha)
            if respuesta_plugin is not None:
                response = respuesta_plugin
            else:
                response = consulta_gemini(prompt)
        else:
            response = "[Error]: No hay LLM configurado para este proveedor."
        memoria.append({"role": "agent", "content": str(response)})
    except Exception as e:
        response = manejar_error_proveedor(e, prompt)
        memoria.append({"role": "agent", "content": response})
    if len(memoria) >= 100:
        resumen = resumir_memoria(memoria, PROVEEDOR, llm)
        memoria = [{"role": "system", "content": f"Resumen de los primeros 100 mensajes: {resumen}"}] + memoria[100:]
    guardar_memoria(MEMORIA_PATH, memoria)
    return str(response)

if __name__ == "__main__":
    while True:
        try:
            user_input = session.prompt("Tú: ", style=style, include_default_pygments_style=False)
        except (KeyboardInterrupt, EOFError):
            print_colored("\n¡Hasta luego!", "aviso")
            break
        if user_input.strip().lower() in ["salir", "exit", "quit"]:
            print_colored("¡Hasta luego!", "aviso")
            break
        if user_input.strip().lower().startswith("buscar_memoria "):
            consulta = user_input.strip()[15:]
            resultados = buscar_en_memoria(memoria, consulta)
            if resultados:
                print_colored(f"Se encontraron {len(resultados)} coincidencias:", "aviso")
                for i, mensaje in resultados:
                    print_colored(f"[{i}] {mensaje['role']}: {mensaje['content']}", "user" if mensaje['role']=="user" else "agent")
            else:
                print_colored("No se encontraron coincidencias en la memoria.", "aviso")
            continue
        memoria.append({"role": "user", "content": user_input})
        try:
            if PROVEEDOR in ["openai", "anthropic", "huggingface"]:
                chat_history = construir_chat_history(memoria)
                response = extraer_texto_respuesta_agente(
                    agent.invoke({"input": user_input, "chat_history": chat_history})
                )
            elif PROVEEDOR == "gemini":
                respuesta_plugin = None
                texto = user_input.lower()
                plugins_dict = {p.name.lower(): p for p in PLUGINS_CARGADOS}
                if any(k in texto for k in ["email", "correo", "envía un email", "enviar un email", "manda un correo", "envía un correo"]):
                    plugin = next((p for p in PLUGINS_CARGADOS if "email" in p.name.lower() or "correo" in p.name.lower()), None)
                    if plugin:
                        import re
                        match = re.search(r"a ([\w\.-]+@[\w\.-]+) con (?:el )?asunto ['\"]([^'\"]+)['\"] y (?:el )?mensaje ['\"]([^'\"]+)['\"]", user_input, re.IGNORECASE)
                        if match:
                            destinatario, asunto, mensaje = match.groups()
                            respuesta_plugin = plugin.func(destinatario, asunto, mensaje)
                elif any(k in texto for k in ["calcula", "calcular", "resultado de", "cuánto es"]):
                    plugin = next((p for p in PLUGINS_CARGADOS if "calculadora" in p.name.lower()), None)
                    if plugin:
                        import re
                        match = re.search(r"(?:calcula[r]?|resultado de|cuánto es) (.+)", user_input, re.IGNORECASE)
                        if match:
                            expresion = match.group(1)
                            respuesta_plugin = plugin.func(expresion)
                elif any(k in texto for k in ["traduce", "traducir", "traducción"]):
                    plugin = next((p for p in PLUGINS_CARGADOS if "traducci" in p.name.lower()), None)
                    if plugin:
                        import re
                        idiomas = {
                            "español": "es", "ingles": "en", "inglés": "en", "frances": "fr", "francés": "fr", "aleman": "de", "alemán": "de", "italiano": "it", "portugues": "pt", "portugués": "pt"
                        }
                        match = re.search(r"traduce (.+) al ([a-záéíóúñ]+)", user_input, re.IGNORECASE)
                        if match:
                            texto_trad, destino = match.groups()
                            destino = destino.strip().lower()
                            destino = idiomas.get(destino, destino[:2])
                            respuesta_plugin = plugin.func(texto_trad, destino)
                        else:
                            match = re.search(r"traduce (.+) de ([a-záéíóúñ]+) a ([a-záéíóúñ]+)", user_input, re.IGNORECASE)
                            if match:
                                texto_trad, origen, destino = match.groups()
                                origen = origen.strip().lower()
                                destino = destino.strip().lower()
                                origen = idiomas.get(origen, origen[:2])
                                destino = idiomas.get(destino, destino[:2])
                                respuesta_plugin = plugin.func(texto_trad, destino, origen)
                            else:
                                match = re.search(r"traduce (.+)", user_input, re.IGNORECASE)
                                if match:
                                    texto_trad = match.group(1)
                                    respuesta_plugin = plugin.func(texto_trad, "es")
                elif any(k in texto for k in ["wikipedia", "busca en wikipedia", "resumen de wikipedia"]):
                    plugin = next((p for p in PLUGINS_CARGADOS if "wikipedia" in p.name.lower()), None)
                    if plugin:
                        import re
                        match = re.search(r"wikipedia (.+)", user_input, re.IGNORECASE)
                        if match:
                            consulta = match.group(1)
                            respuesta_plugin = plugin.func(consulta)
                elif any(k in texto for k in ["saluda", "saludo", "saludar"]):
                    plugin = next((p for p in PLUGINS_CARGADOS if "saludo" in p.name.lower()), None)
                    if plugin:
                        import re
                        match = re.search(r"saluda[ r]?a? ?([\w]*)", user_input, re.IGNORECASE)
                        if match:
                            nombre_saludo = match.group(1) or "amigo"
                            respuesta_plugin = plugin.func(nombre_saludo)
                elif any(k in texto for k in ["calendar", "evento", "eventos", "agenda", "calendario"]):
                    plugin = next((p for p in PLUGINS_CARGADOS if "calendar" in p.name.lower()), None)
                    if plugin:
                        import re
                        match = re.search(r"(\d{4}-\d{2}-\d{2})", user_input)
                        fecha = match.group(1) if match else None
                        respuesta_plugin = plugin.func(fecha)
                if respuesta_plugin is not None:
                    response = respuesta_plugin
                else:
                    response = consulta_gemini(user_input)
            else:
                response = "[Error]: No hay LLM configurado para este proveedor."
            print_colored(f"Agente: {response}", "agent")
            memoria.append({"role": "agent", "content": str(response)})
        except Exception as e:
            prompt_fallback = f"Usuario: {user_input}\nResponde en español."
            response = manejar_error_proveedor(e, prompt_fallback)
            if response.startswith("[Error]:"):
                print_colored(f"Error al procesar la solicitud: {e}", "error")
            else:
                print_colored("Aviso: OpenAI sin cuota, usando Gemini como respaldo.", "aviso")
                print_colored(f"Agente: {response}", "agent")
            memoria.append({"role": "agent", "content": str(response)})
        # Resumen automático cada 100 mensajes
        if len(memoria) >= 100:
            print_colored("\n[Resumiendo memoria para mantener el contexto...]", "aviso")
            resumen = resumir_memoria(memoria, PROVEEDOR, llm)
            memoria = [{"role": "system", "content": f"Resumen de los primeros 100 mensajes: {resumen}"}] + memoria[100:]
        guardar_memoria(MEMORIA_PATH, memoria) 