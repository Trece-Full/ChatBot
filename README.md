# Asistente ITT

Agente web de asistencia institucional para el **Instituto Tecnológico de Tepic (ITT)**. Usa un modelo de lenguaje que corre localmente en **LM Studio**, recupera información oficial del ITT mediante **RAG** (LangChain + Chroma) y se presenta en una interfaz web hecha con **Gradio**.

Proyecto final de la materia de Inteligencia Artificial.

## Características

- Atiende a **aspirantes, estudiantes regulares, egresados y docentes**, con instrucciones distintas para cada perfil.
- Responde **solo** con información del ITT. Rechaza los temas ajenos y no inventa datos.
- RAG con páginas oficiales de `tepic.tecnm.mx` y archivos propios en `datos/`.
- Chat con memoria corta y respuestas en tiempo real (streaming).
- Pestaña para comparar respuestas **SIN RAG y CON RAG**.
- Script de pruebas que genera evidencias en `pruebas/`.

## Estructura

```
├── app.py                  # Interfaz web (Gradio)
├── agente.py               # Lógica del agente: RAG + LLM + historial
├── rag.py                  # Carga de fuentes y base vectorial Chroma
├── prompts.py              # System prompt y perfiles de usuario
├── config.py               # URLs, modelo, temperatura y parámetros del RAG
├── probar_escenarios.py    # Pruebas de estrés (casos de uso y casos negativos)
├── datos/                  # Información propia del ITT (.md / .txt)
├── docs/                   # Análisis: perfiles, casos de uso y arquitectura
└── referencia/finale.py    # Código de referencia proporcionado por el profesor
```

## Requisitos

- Python 3.10 o superior.
- [LM Studio](https://lmstudio.ai) con un modelo para instrucciones en español (por defecto `google/gemma-4-e4b`).

## Instalación y ejecución

1. **Instalar las dependencias**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate        # Windows
   pip install -r requirements.txt
   ```
2. **Iniciar LM Studio**: descargar y cargar el modelo, y en la pestaña *Developer* encender el servidor local (puerto **1234**). Si usan otro modelo, cambien `MODELO` en `config.py`.
3. **(Opcional) Construir la base de conocimiento.** Si no se hace aquí, se construye sola la primera vez que se ejecuta la app.
   ```bash
   python rag.py
   ```
   Vuelvan a ejecutarlo cada vez que cambien las URLs o los archivos de `datos/`.
4. **Ejecutar la app**
   ```bash
   python app.py
   ```
   Después abran http://127.0.0.1:7860.

## Pruebas

```bash
python probar_escenarios.py   # respuestas completas (requiere LM Studio)
python probar_rag.py          # solo la recuperación del RAG (no requiere LM Studio)
```

Ejecuta los casos de uso de cada perfil, preguntas fuera de tema e intentos de manipulación del prompt, y guarda una tabla con las respuestas en `pruebas/resultados_<fecha>.md`.

## Ajustes

| Parámetro | Archivo | Valor | Motivo |
|---|---|---|---|
| `TEMPERATURA` | config.py | 0 | Respuestas deterministas, sin inventar datos |
| `K_FRAGMENTOS` | config.py | 4 | Fragmentos de contexto por pregunta |
| `CHUNK_SIZE` / `CHUNK_OVERLAP` | config.py | 1000 / 150 | Tamaño de los fragmentos del RAG |
| `SYSTEM_PROMPT` | prompts.py | — | Tono, alcance y reglas del agente |
