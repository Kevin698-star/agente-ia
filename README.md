# Agente Conversacional Básico con LangChain

Este agente permite conversar usando modelos de OpenAI (GPT), Anthropic (Claude) o Hugging Face (gratuito) mediante LangChain.

## Instalación

1. Instala las dependencias:

```bash
pip install -r requirements.txt
```

2. Exporta tu clave de API:

**Para OpenAI:**
```bash
# Linux/Mac
export OPENAI_API_KEY="tu_clave_openai"
# Windows PowerShell
$env:OPENAI_API_KEY="tu_clave_openai"
```

**Para Anthropic:**
```bash
# Linux/Mac
export ANTHROPIC_API_KEY="tu_clave_anthropic"
# Windows PowerShell
$env:ANTHROPIC_API_KEY="tu_clave_anthropic"
```

**Para Hugging Face (gratuito):**
1. Crea una cuenta en https://huggingface.co/
2. Ve a https://huggingface.co/settings/tokens y crea un token de acceso (Access Token).
3. En la terminal, ejecuta:

```powershell
$env:HUGGINGFACEHUB_API_TOKEN="tu_token_hf"
$env:AGENTE_IA_PROVEEDOR="huggingface"
```

Puedes cambiar el modelo con la variable `HUGGINGFACE_MODEL` (por ejemplo, `google/flan-t5-large`, `tiiuae/falcon-7b-instruct`, etc):

```powershell
$env:HUGGINGFACE_MODEL="google/flan-t5-large"
```

## Uso

Ejecuta el agente:

```bash
python agente_basico.py
```

Escribe `salir` para terminar la conversación.

## Herramientas disponibles

- **Búsqueda Web:** El agente puede buscar información actual en Internet usando DuckDuckGo.
- **Lectura de Archivos:** Puede leer el contenido de archivos de texto locales. Debes proporcionar la ruta del archivo (por ejemplo, `documento.txt` o `../otra_carpeta/archivo.txt`).

Puedes pedirle cosas como:
- "¿Cuál es la capital de Francia?"
- "Lee el archivo notas.txt"

## Memoria persistente

El agente guarda toda la conversación (preguntas y respuestas) en un archivo JSON llamado `memoria_conversacion.json` (por defecto) en la misma carpeta. Así, la próxima vez que inicies el agente, recordará el historial anterior.

Puedes cambiar la ubicación/nombre del archivo de memoria exportando la variable de entorno:

```bash
# Linux/Mac
export AGENTE_IA_MEMORIA="ruta/mi_memoria.json"
# Windows PowerShell
$env:AGENTE_IA_MEMORIA="ruta\mi_memoria.json"
```

El archivo almacena una lista de mensajes con el formato:

```json
[
  {"role": "user", "content": "Hola"},
  {"role": "agent", "content": "¡Hola! ¿En qué puedo ayudarte?"}
]
``` 