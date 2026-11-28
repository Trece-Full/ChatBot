"""Evaluación de la recuperación (RAG) sin necesidad de LM Studio.

Para cada pregunta revisa si entre los fragmentos recuperados aparece la
fuente esperada (y, opcionalmente, un texto concreto). Sirve para comparar
cambios en el modelo de embeddings, el tamaño de fragmento o el retriever.

Uso:
    python probar_rag.py
"""
from rag import obtener_retriever

# (pregunta, fuentes válidas, texto que debe contener el fragmento o None)
# Nota: el caso de requisitos del servicio social falla porque ninguna fuente
# actual trata ese tema; hace falta agregar una página o un archivo en datos/.
CASOS = [
    ("¿Cuántas carreras hay en el ITT?", ["oferta_educativa", "/ofertaeducativa"], None),
    ("¿Qué carreras puedo estudiar en el Tecnológico de Tepic?", ["oferta_educativa", "/ofertaeducativa"], None),
    ("¿Ya salió la convocatoria de admisión para licenciatura?", ["aspirantes"], None),
    ("¿Qué perfil de ingreso piden para Ingeniería en Sistemas Computacionales?", ["sistemas-computacionales"], "ingreso"),
    ("¿Cuándo es la reinscripción para agosto-diciembre 2026?", ["aviso/2026/325", "calendario"], None),
    ("¿Cuántos créditos valen el servicio social y las residencias en Sistemas?", ["sistemas-computacionales"], "Servicio Social"),
    ("¿Cuáles son los días de suspensión de clases este semestre?", ["calendario"], None),
    ("¿A quién contacto para hacer movilidad estudiantil?", ["estudiantes", "contacto_itt"], "ovilidad"),
    ("¿Qué maestrías y doctorados ofrece el ITT?", ["oferta_educativa", "/ofertaeducativa"], "Maestr"),
    ("¿Cuál es el teléfono y la dirección del Tecnológico?", ["contacto_itt"], None),
    ("¿Cuándo inician y terminan los cursos del periodo agosto-diciembre 2026?", ["calendario"], None),
    ("¿Cuándo son las vacaciones de invierno?", ["calendario"], None),
    ("¿Qué requisitos hay para hacer el servicio social?", ["Reglamento"], "ervicio social"),
    ("¿Qué son las residencias profesionales?", ["Reglamento"], "esidencia"),
    ("¿Cuántas veces puedo cursar una materia reprobada?", ["Reglamento"], None),
]
r = obtener_retriever()
ok = 0
for q, fuentes, texto in CASOS:
    docs = r.invoke(q)
    hit = any(any(f in d.metadata["source"] for f in fuentes) and (texto is None or texto in d.page_content) for d in docs)
    ok += hit
    print(("OK  " if hit else "FALLA"), q)
    if not hit:
        for d in docs: print("        ", d.metadata["source"][-40:], "|", d.page_content[:60].replace("\n", " "))
print(f"\nAciertos: {ok}/{len(CASOS)}")
