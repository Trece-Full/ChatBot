"""Configuración central del Asistente ITT.

Aquí se concentran las fuentes de información (URLs del ITT), los parámetros
del modelo en LM Studio y los del RAG, para no tener valores repartidos por
todo el código.
"""
import os

# Identifica nuestras peticiones al descargar las páginas del ITT.
# Debe definirse ANTES de importar los loaders de LangChain.
os.environ.setdefault("USER_AGENT", "AsistenteITT/1.0 (proyecto escolar de IA)")

# ---------------------------------------------------------------------------
# Fuentes de información (RAG)
# ---------------------------------------------------------------------------
BASE = "https://www.tepic.tecnm.mx"

# Páginas HTML del sitio oficial del ITT. Agrega aquí más URLs (por ejemplo,
# las páginas de otras carreras: /ofertaeducativa/licenciatura/<carrera>).
# Si una URL falla, se omite con un aviso y el resto se sigue cargando.
URLS_ITT = [
    # Aspirantes
    f"{BASE}/aspirantes",
    f"{BASE}/aspirantes/licenciatura",
    # Oferta educativa
    f"{BASE}/ofertaeducativa",
    f"{BASE}/ofertaeducativa/licenciatura/ingenieria-en-sistemas-computacionales",
    # Estudiantes
    f"{BASE}/estudiantes",
    f"{BASE}/tecnologico/calendario/",
    f"{BASE}/aviso/2026/325",  # Convocatoria de reinscripción ago-dic 2026
    # Normativa (créditos complementarios, servicio social, residencias, etc.)
    "https://st03.tepic.tecnm.mx/docs/Reglamento_de_Estudiantes_del_TecNM.html",
]

# Carpeta con archivos .md/.txt propios: información que no está en el sitio
# web o que conviene tener redactada a mano. Se indexa junto con las URLs.
CARPETA_DATOS = "datos"

# ---------------------------------------------------------------------------
# Modelo de lenguaje (LM Studio, API compatible con OpenAI)
# ---------------------------------------------------------------------------
LMSTUDIO_URL = "http://localhost:1234/v1"
LMSTUDIO_API_KEY = "lm-studio"  # LM Studio no valida la clave, pero es obligatoria
MODELO = "google/gemma-4-e4b"   # Identificador del modelo cargado en LM Studio

# Temperatura 0: respuestas deterministas, sin "creatividad" que invente datos.
TEMPERATURA = 0
MAX_TOKENS = 512

# Gemma 4 "piensa" antes de responder (en inglés y sin mostrarlo en el chat).
# Ese razonamiento consumía casi todos los MAX_TOKENS, cortaba la respuesta y
# hacía que el chat pareciera congelado. "none" lo desactiva.
RAZONAMIENTO = "none"

# ---------------------------------------------------------------------------
# RAG
# ---------------------------------------------------------------------------
# E5 multilingüe: entrenado para buscar pasajes a partir de preguntas.
# Requiere anteponer "query: " a las preguntas y "passage: " a los fragmentos
# (se hace en rag.py). Si lo cambian, hay que reconstruir la base: python rag.py
MODELO_EMBEDDINGS = "intfloat/multilingual-e5-base"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
K_FRAGMENTOS = 4               # Fragmentos recuperados por pregunta
CARPETA_CHROMA = "chroma_db"   # Base vectorial persistente
COLECCION = "itt"

# Turnos previos de la conversación que se envían al modelo (memoria corta)
TURNOS_HISTORIAL = 6
