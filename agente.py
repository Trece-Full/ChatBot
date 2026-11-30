"""Lógica del Asistente ITT: conecta el RAG con el modelo de LM Studio."""
import config  # noqa: F401  (define USER_AGENT)
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from config import (LMSTUDIO_API_KEY, LMSTUDIO_URL, MAX_TOKENS, MODELO,
                    RAZONAMIENTO, TEMPERATURA, TURNOS_HISTORIAL)
from prompts import PERFIL_DEFAULT, construir_system_prompt
from rag import buscar, obtener_retriever

llm = ChatOpenAI(
    base_url=LMSTUDIO_URL,
    api_key=LMSTUDIO_API_KEY,
    model=MODELO,
    temperature=TEMPERATURA,
    max_tokens=MAX_TOKENS,
    reasoning_effort=RAZONAMIENTO,
)
retriever = obtener_retriever()


def _texto(contenido) -> str:
    """Extrae el texto de un mensaje de Gradio (str, dict o lista de bloques)."""
    if isinstance(contenido, str):
        return contenido
    if isinstance(contenido, dict):
        return contenido.get("text") or contenido.get("content") or ""
    if isinstance(contenido, (list, tuple)):
        return " ".join(_texto(c) for c in contenido)
    return ""


def formatear_contexto(docs) -> str:
    bloques = []
    for i, d in enumerate(docs, 1):
        fuente = d.metadata.get("source", "desconocida")
        bloques.append(f"[Fuente {i}: {fuente}]\n{d.page_content}")
    return "\n\n".join(bloques)


def _mensajes(pregunta: str, historial, perfil: str, usar_rag: bool = True):
    """Construye la lista de mensajes (sistema + historial + pregunta)."""
    historial = list(historial or [])[-TURNOS_HISTORIAL:]

    contexto, docs = None, []
    if usar_rag:
        # Se incluye la pregunta anterior del usuario para que preguntas de
        # seguimiento ("¿y cuáles son los requisitos?") recuperen bien.
        previas = [_texto(m.get("content")) for m in historial
                   if isinstance(m, dict) and m.get("role") == "user"]
        consulta = " ".join(previas[-1:] + [pregunta])
        docs = buscar(retriever, consulta)
        contexto = formatear_contexto(docs)

    mensajes = [SystemMessage(construir_system_prompt(perfil, contexto))]
    for m in historial:
        if not isinstance(m, dict):
            continue
        texto = _texto(m.get("content"))
        if m.get("role") == "user":
            mensajes.append(HumanMessage(texto))
        elif m.get("role") == "assistant" and texto:
            mensajes.append(AIMessage(texto))
    mensajes.append(HumanMessage(pregunta))
    return mensajes, docs


def responder_stream(pregunta, historial, perfil=PERFIL_DEFAULT):
    """Generador para la interfaz de chat: va devolviendo la respuesta parcial."""
    mensajes, _ = _mensajes(_texto(pregunta), historial, perfil)
    respuesta = ""
    try:
        for trozo in llm.stream(mensajes):
            respuesta += trozo.content or ""
            yield respuesta
    except Exception as e:
        yield ("⚠️ No fue posible conectar con el modelo. Verifique que LM Studio "
               f"tenga el servidor local activo en {LMSTUDIO_URL}.\n\nDetalle: {e}")


def responder(pregunta: str, perfil: str = PERFIL_DEFAULT, historial=None,
              usar_rag: bool = True):
    """Respuesta completa (sin streaming). Devuelve (respuesta, documentos)."""
    mensajes, docs = _mensajes(pregunta, historial, perfil, usar_rag)
    return llm.invoke(mensajes).content, docs


def comparar(pregunta: str, perfil: str = PERFIL_DEFAULT):
    """Compara la respuesta SIN RAG vs CON RAG y muestra los fragmentos usados."""
    sin_rag, _ = responder(pregunta, perfil, usar_rag=False)
    con_rag, docs = responder(pregunta, perfil, usar_rag=True)
    fragmentos = ""
    for i, d in enumerate(docs, 1):
        fragmentos += f"\n\n========== Fragmento {i} ==========\n"
        fragmentos += f"Fuente: {d.metadata.get('source', 'desconocida')}\n"
        fragmentos += d.page_content[:1200]
    return sin_rag, con_rag, fragmentos.strip()
