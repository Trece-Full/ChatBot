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

import config  # noqa: F401  (define USER_AGENT antes de importar los loaders)
from langchain_chroma import Chroma
from langchain_community.document_loaders import TextLoader, WebBaseLoader
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import (CARPETA_CHROMA, CARPETA_DATOS, CHUNK_OVERLAP, CHUNK_SIZE,
                    COLECCION, K_FRAGMENTOS, MODELO_EMBEDDINGS, URLS_ITT)


def _limpiar(texto: str) -> str:
    """Quita el exceso de espacios y saltos de línea típico del HTML."""
    texto = re.sub(r"[ \t]+", " ", texto)
    texto = re.sub(r"\n\s*\n+", "\n\n", texto)
    return texto.strip()


def cargar_documentos():
    """Descarga las URLs del ITT y lee los archivos de la carpeta de datos."""
    documentos = []

    for url in URLS_ITT:
        try:
            docs = WebBaseLoader(url).load()
            documentos.extend(docs)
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
    return HuggingFaceEmbeddings(model_name=MODELO_EMBEDDINGS)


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
    return vectorstore.as_retriever(search_kwargs={"k": K_FRAGMENTOS})


if __name__ == "__main__":
    construir_base()
    print("Base vectorial lista en", CARPETA_CHROMA)
