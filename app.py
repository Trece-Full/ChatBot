"""Interfaz web del Asistente ITT (Gradio).

Uso:
    1. Abrir LM Studio, cargar el modelo y encender el servidor local (puerto 1234).
    2. python app.py
    3. Abrir http://127.0.0.1:7860 en el navegador.
"""
import gradio as gr

from agente import comparar, responder_stream
from config import MODELO, TEMPERATURA
from prompts import PERFIL_DEFAULT, PERFILES

OPCIONES_PERFIL = list(PERFILES.keys())

EJEMPLOS = [
    ["¿Qué carreras ofrece el Tecnológico de Tepic?", "Aspirante"],
    ["¿Cuándo es la reinscripción de agosto-diciembre?", "Estudiante regular"],
    ["¿Cuántos créditos vale el servicio social en Sistemas?", "Estudiante regular"],
    ["¿Cuándo terminan las clases este semestre?", "Docente"],
    ["¿Qué posgrados tiene el ITT?", "Egresado"],
]

with gr.Blocks(title="Asistente ITT") as demo:
    gr.Markdown(
        "# 🎓 Asistente ITT\n"
        "Agente de atención institucional del **Instituto Tecnológico de Tepic**. "
        "Seleccione su perfil y escriba su pregunta.\n\n"
        f"<sub>Modelo local: `{MODELO}` vía LM Studio · temperatura {TEMPERATURA} · "
        "la información puede cambiar; verifique en https://www.tepic.tecnm.mx</sub>"
    )

    with gr.Tab("💬 Asistente"):
        # Se muestra aquí, arriba del chat; como ya está en la página,
        # ChatInterface lo usa sin crear otro acordeón al final.
        perfil = gr.Dropdown(OPCIONES_PERFIL, value=PERFIL_DEFAULT,
                             label="¿Quién es usted?")
        gr.ChatInterface(
            fn=responder_stream,
            additional_inputs=[perfil],
            examples=EJEMPLOS,
            chatbot=gr.Chatbot(height=480, label="Asistente ITT"),
            textbox=gr.Textbox(placeholder="Escriba su pregunta sobre el ITT...",
                               submit_btn=True),
        )

    with gr.Tab("🔬 Comparación RAG"):
        gr.Markdown("Respuesta **sin** aumento de datos vs **con** aumento de datos "
                    "(RAG), y los fragmentos recuperados. Útil como evidencia.")
        with gr.Row():
            pregunta = gr.Textbox(label="Pregunta", lines=2, scale=4)
            perfil_cmp = gr.Dropdown(OPCIONES_PERFIL, value=PERFIL_DEFAULT,
                                     label="Perfil", scale=1)
        boton = gr.Button("Consultar", variant="primary")
        with gr.Row():
            salida_sin = gr.Textbox(label="SIN RAG", lines=10)
            salida_con = gr.Textbox(label="CON RAG", lines=10)
        salida_frag = gr.Textbox(label="Fragmentos recuperados", lines=18)
        boton.click(fn=comparar, inputs=[pregunta, perfil_cmp],
                    outputs=[salida_sin, salida_con, salida_frag])

if __name__ == "__main__":
    demo.launch()
