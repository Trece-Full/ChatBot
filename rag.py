"""Construcción de la base de conocimiento (RAG) del Asistente ITT.

Flujo: páginas del ITT + archivos locales -> limpieza -> fragmentos ->
embeddings multilingües -> base vectorial Chroma (persistente en disco).

Ejecutar directamente para (re)construir la base:
    python rag.py
"""
import glob
import os
import re
import shutil
import unicodedata

import config  # noqa: F401  (define USER_AGENT antes de importar los loaders)
from langchain_chroma import Chroma
from langchain_community.document_loaders import TextLoader, WebBaseLoader
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import (BUSQUEDAS_POR_TEMA, CARPETA_CHROMA, CARPETA_DATOS,
                    CHUNK_OVERLAP, CHUNK_SIZE, COLECCION, K_FRAGMENTOS,
                    K_POR_TEMA, MODELO_EMBEDDINGS, URLS_ITT)


def _limpiar(texto: str) -> str:
    """Quita el exceso de espacios y saltos de línea típico del HTML."""
    texto = re.sub(r"[ \t]+", " ", texto)
    texto = re.sub(r"\n\s*\n+", "\n\n", texto)
    return texto.strip()


# Partes de la página que se repiten en todo el sitio (menús, barra de gob.mx,
# migas de pan, pie con la dirección) y solo meten ruido en los fragmentos.
# Los datos de contacto ya están en datos/contacto_itt.md.
_RUIDO = ["script", "style", "noscript", "header", "nav", "footer",
          "#breadcrumb", "#pie", "#contacto", "#sidebar", ".loading-indicator"]


def cargar_url(url: str) -> Document:
    """Descarga una página y conserva solo su contenido principal."""
    soup = WebBaseLoader(url).scrape()
    titulo = soup.title.get_text(strip=True) if soup.title else ""
    # Sitio del ITT: el contenido va en <main>. Documentos de st03 (p. ej. el
    # reglamento): en #page-container.
    contenido = (soup.find("main") or soup.find(id="page-container")
                 or soup.body or soup)
    for selector in _RUIDO:
        for elemento in contenido.select(selector):
            elemento.decompose()
    # Sin separador: el reglamento (PDF convertido a HTML) parte las palabras
    # en varios <span>, y un separador las cortaría ("Com unidad").
    texto = contenido.get_text()
    return Document(page_content=f"{titulo}\n\n{texto}",
                    metadata={"source": url, "title": titulo})


def cargar_documentos():
    """Descarga las URLs del ITT y lee los archivos de la carpeta de datos."""
    documentos = []

    for url in URLS_ITT:
        try:
            documentos.append(cargar_url(url))
            print(f"  [ok]    {url}")
        except Exception as e:  # una URL caída no debe tumbar todo el sistema
            print(f"  [error] {url} -> {e}")

    for ruta in sorted(glob.glob(os.path.join(CARPETA_DATOS, "*.md"))
                       + glob.glob(os.path.join(CARPETA_DATOS, "*.txt"))):
        documentos.extend(TextLoader(ruta, encoding="utf-8").load())
        print(f"  [ok]    {ruta}")

    for d in documentos:
        d.page_content = _limpiar(d.page_content)
    return [d for d in documentos if d.page_content]


def _embeddings():
    # Los modelos E5 esperan los prefijos "query: " (preguntas) y "passage: "
    # (fragmentos); sin ellos la búsqueda pierde bastante precisión.
    return HuggingFaceEmbeddings(
        model_name=MODELO_EMBEDDINGS,
        encode_kwargs={"prompt": "passage: ", "normalize_embeddings": True},
        query_encode_kwargs={"prompt": "query: ", "normalize_embeddings": True},
    )


def construir_base():
    """Crea la base vectorial desde cero y la guarda en disco."""
    print("Cargando documentos del ITT...")
    documentos = cargar_documentos()
    print("Documentos cargados:", len(documentos))

    splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE,
                                              chunk_overlap=CHUNK_OVERLAP)
    fragmentos = splitter.split_documents(documentos)
    print("Fragmentos generados:", len(fragmentos))

    if os.path.isdir(CARPETA_CHROMA):
        shutil.rmtree(CARPETA_CHROMA)
    return Chroma.from_documents(documents=fragmentos,
                                 embedding=_embeddings(),
                                 collection_name=COLECCION,
                                 persist_directory=CARPETA_CHROMA)


def obtener_retriever(reconstruir: bool = False):
    """Devuelve el retriever; reutiliza la base guardada si ya existe."""
    vectorstore = None
    if not reconstruir and os.path.isdir(CARPETA_CHROMA):
        vectorstore = Chroma(collection_name=COLECCION,
                             embedding_function=_embeddings(),
                             persist_directory=CARPETA_CHROMA)
        if vectorstore._collection.count() == 0:
            vectorstore = None
        else:
            print("Base vectorial cargada desde disco:",
                  vectorstore._collection.count(), "fragmentos")
    if vectorstore is None:
        vectorstore = construir_base()
    # MMR (Maximal Marginal Relevance): de los fragmentos más parecidos elige
    # los más variados entre sí. Así una página con muchos fragmentos (p. ej.
    # la de Sistemas) no acapara todo el contexto y deja fuera otras fuentes.
    return vectorstore.as_retriever(
        search_type="mmr",
        search_kwargs={"k": K_FRAGMENTOS, "fetch_k": 20},
    )


def _normalizar(texto: str) -> str:
    """Pasa a minúsculas y quita acentos para comparar palabras."""
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def buscar(retriever, consulta: str):
    """Búsqueda semántica más las búsquedas de apoyo de los temas detectados.

    Los fragmentos de los temas van primero y no se repiten.
    """
    normalizada = _normalizar(consulta)
    encontrados = []
    for patron, consulta_tema, texto in BUSQUEDAS_POR_TEMA:
        if re.search(patron, normalizada):
            encontrados += retriever.vectorstore.similarity_search(
                consulta_tema, k=K_POR_TEMA,
                where_document={"$contains": texto})
    encontrados += retriever.invoke(consulta)

    unicos, vistos = [], set()
    for d in encontrados:
        clave = (d.metadata.get("source"), d.page_content)
        if clave not in vistos:
            vistos.add(clave)
            unicos.append(d)
    return unicos


if __name__ == "__main__":
    construir_base()
    print("Base vectorial lista en", CARPETA_CHROMA)
