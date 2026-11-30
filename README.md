# Asistente ITT

Agente web de asistencia institucional para el **Instituto Tecnológico de Tepic (ITT)**. Usa un modelo de lenguaje que corre localmente en **LM Studio**, recupera información oficial del ITT mediante **RAG** (LangChain + Chroma) y se presenta en una interfaz web hecha con **Gradio**.

Proyecto final de la materia de Inteligencia Artificial.

## Características

- Atiende a **aspirantes, estudiantes regulares, egresados y docentes**, con instrucciones distintas para cada perfil.
- Responde **solo** con información del ITT. Rechaza los temas ajenos y no inventa datos.
- Si solo tiene parte de la respuesta, da esa parte y aclara qué dato falta.
- RAG con páginas oficiales de `tepic.tecnm.mx` y archivos propios en `datos/`.
- **Búsquedas de apoyo por tema** para encontrar listados y datos puntuales (posgrados, carreras, créditos, perfil de ingreso, calendario y reglamento).
- Chat con memoria corta y respuestas en tiempo real (streaming). Puede usar lo que el usuario cuenta sobre sí mismo, como su carrera, pero no lo toma como dato oficial del ITT.
- Pestaña para comparar respuestas **SIN RAG y CON RAG**.
- Script de pruebas que genera evidencias en `pruebas/`.

## Estructura

```
├── app.py                  # Interfaz web (Gradio)
├── agente.py               # Lógica del agente: RAG + LLM + historial
├── rag.py                  # Carga de fuentes, base vectorial Chroma y búsqueda
├── prompts.py              # System prompt y perfiles de usuario
├── config.py               # URLs, modelo, parámetros del RAG y temas de búsqueda
├── probar_escenarios.py    # Pruebas de estrés (casos de uso y casos negativos)
├── probar_rag.py           # Evalúa la búsqueda semántica sin usar LM Studio
├── datos/                  # Información propia del ITT (.md / .txt)
├── docs/                   # Análisis: perfiles, casos de uso y arquitectura
└── referencia/finale.py    # Código de referencia proporcionado por el profesor
```

## Requisitos

- Python 3.10 o superior.
- [LM Studio](https://lmstudio.ai) con un modelo para instrucciones en español (por defecto `google/gemma-4-e4b`, descarga de unos 6.3 GB).
- Memoria: LM Studio estima unos 6.5 GB para ese modelo con 8192 tokens de contexto. Se probó en un equipo con GPU de 8 GB y 16 GB de RAM; conviene cerrar otros programas antes de cargarlo.

## Instalación y ejecución

1. **Instalar las dependencias**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate        # Windows
   pip install -r requirements.txt
   ```
2. **Iniciar LM Studio**: descargar y cargar el modelo con **8192 tokens de contexto**, y en la pestaña *Developer* encender el servidor local (puerto **1234**). También se puede hacer desde la terminal:
   ```bash
   lms get google/gemma-4-e4b
   lms load google/gemma-4-e4b --context-length 8192 --identifier google/gemma-4-e4b
   lms server start
   lms ps                        # Comprueba que el modelo esté cargado
   ```
   En Windows, si no se reconoce `lms`, usen `& "$env:USERPROFILE\.lmstudio\bin\lms.exe"` en su lugar desde PowerShell. Si usan otro modelo, cambien `MODELO` en `config.py` por el identificador que muestra `lms ps`.
3. **(Opcional) Construir la base de conocimiento.** Si no se hace aquí, se construye sola la primera vez que se ejecuta la app.
   ```bash
   python rag.py
   ```
   La primera vez descarga el modelo de búsqueda `intfloat/multilingual-e5-base` desde Hugging Face (alrededor de 1.1 GB o más). Con la app cerrada, vuelvan a ejecutarlo cada vez que cambien las URLs, los archivos de `datos/` o `MODELO_EMBEDDINGS`. **Si ya tenían una base creada con otro modelo, deben reconstruirla.**
4. **Ejecutar la app**
   ```bash
   python app.py
   ```
   Después abran http://127.0.0.1:7860. Si cambian el código o `config.py`, detengan la app con **Ctrl + C** y vuelvan a ejecutarla.

## Cómo busca la información

1. Combina la pregunta con el mensaje anterior del usuario para entender las preguntas de seguimiento.
2. Si detecta un tema de `BUSQUEDAS_POR_TEMA`, sin importar acentos ni mayúsculas, recupera hasta `K_POR_TEMA` fragmentos que contengan el texto exacto de ese tema.
3. Agrega hasta `K_FRAGMENTOS` de la búsqueda semántica y quita los repetidos. Esta búsqueda usa embeddings **E5** y **MMR**: entre los 20 fragmentos más parecidos, elige 4 relevantes y variados para que una sola página no ocupe todo el contexto.
4. Envía los fragmentos al modelo, con los de apoyo primero, junto con las reglas, el perfil y el historial reciente.

| Tema | Palabras que lo activan | Texto exacto del fragmento |
|---|---|---|
| Posgrados | posgrado, postgrado, maestría, doctorado | `Maestrías` |
| Carreras | carreras, licenciaturas, ingenierías, oferta educativa | `Licenciaturas` |
| Créditos | crédito, servicio social, residencia | `Créditos en los planes de estudio` |
| Perfil de ingreso | perfil de ingreso | `Perfil de ingreso` |
| Calendario | calendario, suspensión, vacaciones, cursos, clases | `Detalle de fechas` |
| Reglamento | reglamento | `Documentación para estudiantes` |

Para agregar un tema, añadan a `BUSQUEDAS_POR_TEMA` en `config.py` una entrada con tres valores: el patrón (en minúsculas y sin acentos), la consulta y el texto exacto, tal como aparece en la fuente (con sus mayúsculas y acentos). Si ese texto cambia en la fuente, actualícenlo también ahí; de lo contrario, la búsqueda de apoyo no lo encontrará.

## Pruebas

```bash
python probar_escenarios.py   # respuestas completas (requiere LM Studio)
python probar_rag.py          # solo la recuperación del RAG (no requiere LM Studio)
```

- `probar_escenarios.py` ejecuta casos de uso de cada perfil, preguntas fuera de tema e intentos de manipulación del prompt, y guarda una tabla con las respuestas en `pruebas/resultados_<fecha>.md`. Su evaluación automática es básica, así que hay que revisar las respuestas.
- `probar_rag.py` comprueba si la búsqueda semántica recupera la fuente esperada. No incluye las búsquedas de apoyo por tema.

## Ajustes

| Parámetro | Archivo | Valor | Motivo |
|---|---|---|---|
| `TEMPERATURA` | config.py | 0 | Respuestas deterministas, sin inventar datos |
| `RAZONAMIENTO` | config.py | `"none"` | Desactiva el razonamiento previo, que consumía tokens y hacía más lenta la respuesta |
| `MAX_TOKENS` | config.py | 2048 | Máximo de tokens generados, incluido el razonamiento si se activa; con razonamiento y un límite de 512, algunas respuestas se cortaban |
| `MODELO_EMBEDDINGS` | config.py | `intfloat/multilingual-e5-base` | Modelo multilingüe para buscar fragmentos a partir de preguntas |
| `K_FRAGMENTOS` | config.py | 4 | Fragmentos de la búsqueda semántica por pregunta |
| `K_POR_TEMA` | config.py | 2 | Máximo de fragmentos de apoyo por cada tema detectado |
| `BUSQUEDAS_POR_TEMA` | config.py | 6 temas | Recupera listados y datos que la búsqueda semántica deja en posiciones bajas |
| `TURNOS_HISTORIAL` | config.py | 6 | Mensajes anteriores que recibe el modelo, del usuario y del asistente (normalmente 3 preguntas y 3 respuestas) |
| `CHUNK_SIZE` / `CHUNK_OVERLAP` | config.py | 1000 / 150 | Tamaño y traslape de los fragmentos del RAG, en caracteres |
| `SYSTEM_PROMPT` | prompts.py | — | Tono, alcance, reglas y uso de la memoria |

## Solución de problemas

| Problema | Qué hacer |
|---|---|
| `Error code: 400 - No models loaded` | El servidor responde, pero no hay un modelo cargado. Revisen con `lms ps` y repitan el comando `lms load` del paso 2. |
| No se puede conectar con el servidor | Abran LM Studio y enciendan el servidor local, o ejecuten `lms server start`. |
| La respuesta se corta | Comprueben que `RAZONAMIENTO` sea `"none"`, que `MAX_TOKENS` sea 2048 y que el modelo tenga 8192 tokens de contexto; después reinicien la app. |
| Falta memoria o responde muy lento | Cierren otros programas. También pueden cargar el modelo con `--context-length 4096`, aunque las conversaciones largas podrían no caber. |
| Dice que no tiene información, pero el dato está en las fuentes | Si las fuentes cambiaron, detengan la app y ejecuten `python rag.py`. Si el dato ya estaba en la base, agreguen una búsqueda de apoyo. |
| Olvida un dato que dio el usuario | Solo recibe los últimos 6 mensajes. Se puede aumentar `TURNOS_HISTORIAL`, pero usará más contexto. |
