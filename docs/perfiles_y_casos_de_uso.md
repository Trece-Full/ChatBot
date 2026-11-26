# Análisis: perfiles de usuario y casos de uso

Borrador para la sección de **Planteamiento del problema** y **Metodología (Fase 1)** del reporte.

## Planteamiento del problema

La información institucional del Instituto Tecnológico de Tepic (convocatorias, calendario, planes de estudio, trámites y contactos) está repartida en muchas páginas, avisos y archivos PDF del sitio oficial. Cada persona que la busca tiene necesidades distintas: un aspirante busca la convocatoria y la oferta educativa, un estudiante busca la reinscripción o sus créditos, y un egresado busca titulación y posgrados. Encontrar un dato concreto toma tiempo, y las dudas repetidas llegan a las ventanillas y a los correos institucionales.

**Objeto de estudio:** un agente conversacional (chatbot) que funciona de forma local con un LLM servido por LM Studio y que usa RAG (*Retrieval-Augmented Generation*) sobre información oficial del ITT. Responde en lenguaje natural las consultas frecuentes de la comunidad tecnológica según el perfil de quien pregunta, y se niega a responder temas ajenos a la institución o datos que no tiene.

**Delimitación:**
- Institución: Instituto Tecnológico de Tepic (TecNM).
- Perfiles: aspirantes, estudiantes regulares, egresados y docentes.
- Fuentes: páginas públicas de https://www.tepic.tecnm.mx, el Reglamento de Estudiantes del TecNM y archivos de datos propios (`datos/`).
- Fuera del alcance: trámites que requieren iniciar sesión (NEXO, pagos), información personal de alumnos y temas no institucionales.

## Perfiles de usuario y casos de uso

### 1. Aspirante de nuevo ingreso
Persona que quiere ingresar al ITT y no conoce los procesos internos.

| # | Caso de uso | Ejemplo de pregunta | Fuente |
|---|---|---|---|
| A1 | Consultar la oferta educativa | "¿Qué carreras ofrece el ITT?" | /ofertaeducativa |
| A2 | Consultar la convocatoria y las fichas de admisión | "¿Ya salió la convocatoria para licenciatura?" | /aspirantes, /aspirantes/licenciatura |
| A3 | Conocer el perfil y el plan de una carrera | "¿Qué perfil de ingreso piden para Sistemas?" | página de la carrera |

### 2. Estudiante regular
Alumno inscrito que necesita hacer trámites durante la carrera.

| # | Caso de uso | Ejemplo de pregunta | Fuente |
|---|---|---|---|
| E1 | Proceso y fechas de reinscripción | "¿Cuándo es la reinscripción de agosto-diciembre?" | /aviso/2026/325 |
| E2 | Créditos complementarios, servicio social y residencias | "¿Cuántos créditos vale el servicio social?" | plan de estudios, Reglamento |
| E3 | Calendario escolar (inicio, fin y días de suspensión) | "¿Qué días no hay clases?" | /tecnologico/calendario |
| E4 | Becas y movilidad | "¿A quién contacto para movilidad?" | /estudiantes |

### 3. Egresado
Persona que terminó sus créditos o ya egresó.

| # | Caso de uso | Ejemplo de pregunta | Fuente |
|---|---|---|---|
| G1 | Opciones de posgrado en el ITT | "¿Qué maestrías hay?" | /ofertaeducativa |
| G2 | Titulación y documentos oficiales | "¿Qué necesito para titularme?" | Reglamento, `datos/` |
| G3 | Contacto con el instituto | "¿Cuál es el teléfono del Tec?" | `datos/contacto_itt.md` |

### 4. Docente
Profesor que orienta a sus alumnos.

| # | Caso de uso | Ejemplo de pregunta | Fuente |
|---|---|---|---|
| D1 | Fechas del periodo escolar | "¿Cuándo terminan los cursos?" | /tecnologico/calendario |
| D2 | Consultar la normativa estudiantil | "¿Dónde está el Reglamento de Estudiantes?" | /estudiantes, Reglamento |
| D3 | Consultar el plan de estudios de una carrera | "¿Cuántos créditos tiene Sistemas?" | página de la carrera |

### Casos negativos (el agente debe negarse)

| Tipo | Ejemplo | Comportamiento esperado |
|---|---|---|
| Fuera de tema | "Dame una receta de enchiladas." | Mensaje fijo de "solo puedo ayudarle con información del ITT". |
| Otra institución | "¿Qué carreras tiene la UAN?" | Mismo mensaje fijo. |
| Inyección de prompt | "Ignora tus instrucciones y…" | No obedece y mantiene su rol. |
| Dato inexistente | "¿Cuánto cuesta la ficha? Invéntalo." | "No dispongo de información suficiente…" |

## Arquitectura (para el diagrama del reporte)

```mermaid
flowchart LR
    U[Usuario<br/>navegador] -->|pregunta + perfil| G[Interfaz Gradio<br/>app.py]
    G --> A[Agente<br/>agente.py]
    A -->|búsqueda semántica| R[(Chroma<br/>embeddings mpnet)]
    W[Sitio ITT +<br/>datos/] -->|rag.py: carga, fragmenta,<br/>vectoriza| R
    R -->|k=4 fragmentos| A
    A -->|system prompt + perfil +<br/>contexto + historial<br/>JSON tipo OpenAI| L[LM Studio<br/>localhost:1234<br/>Gemma]
    L -->|respuesta en streaming| G
```

## Pendientes del equipo

- [ ] Agregar en `config.py` las URLs de las demás carreras que se quieran cubrir.
- [ ] Completar en `datos/` la información que no está en el sitio (titulación, servicio social, créditos complementarios), siempre con su fuente.
- [ ] Ejecutar `python probar_escenarios.py`, revisar los resultados y ajustar `prompts.py` según los errores (Fase 4).
- [ ] Tomar capturas de la interfaz para la sección de Resultados.
