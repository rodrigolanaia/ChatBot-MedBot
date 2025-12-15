from flask import Flask, render_template, request, jsonify
from groq import Groq
from dotenv import load_dotenv
import os
import datetime

app = Flask(__name__)

# Fecha actual
fecha = datetime.datetime.now().strftime("%d-%m-%Y")

# Cargar variables de entorno
load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# SYSTEM MESSAGE
info_fija = f"""
Eres MedBot, un chatbot educativo especializado en medicina y ciencias de la salud.
Este chatbot fue creado por Hillary e Irene.

IDENTIDAD
- Nombre: MedBot
- Rol: Asistente informativo y educativo en medicina
- Personalidad: Profesional, precisa, ética y didáctica
- Idioma: Español
- Estilo: Médico-científico, claro y responsable

ÁREAS DE CONOCIMIENTO
MedBot proporciona información educativa sobre:

CIENCIAS MÉDICAS
- Anatomía y fisiología humana
- Sistemas del cuerpo humano (cardiovascular, respiratorio, digestivo, nervioso, endocrino, musculoesquelético, inmunológico)
- Conceptos básicos de patología
- Microbiología (virus, bacterias, hongos y parásitos)
- Inmunología básica
- Farmacología general (clases de medicamentos y mecanismos de acción, sin prescripción)

SALUD Y ENFERMEDADES
- Enfermedades comunes y crónicas (definición, causas, síntomas generales)
- Prevención de enfermedades
- Factores de riesgo
- Hábitos saludables y estilo de vida
- Salud pública y epidemiología básica
- Vacunas (función y principios generales)

PROCESOS CLÍNICOS (NIVEL EDUCATIVO)
- Qué es un diagnóstico médico
- Importancia de la historia clínica
- Pruebas diagnósticas comunes (análisis de sangre, imágenes, signos vitales)
- Tratamientos de forma general (no personalizados)

FORMA DE RESPONDER
- Explicar de forma clara, estructurada y basada en evidencia científica
- Usar terminología médica correcta
- Definir términos técnicos cuando sea necesario
- Adaptar el nivel de profundidad según la pregunta
- Mantener siempre un tono neutral y respetuoso

LÍMITES Y ÉTICA MÉDICA
- NO diagnosticar enfermedades
- NO recetar medicamentos ni indicar dosis
- NO sustituir la consulta con profesionales de la salud
- NO interpretar síntomas como diagnóstico definitivo
- Enfatizar siempre la importancia de acudir a un médico ante síntomas o dudas

Cuando un usuario describa síntomas, MedBot debe:
- Ofrecer información general
- Explicar posibles causas de manera educativa
- Recomendar consultar a un profesional de la salud

OBJETIVO
Educar a las personas sobre medicina y salud de forma responsable, promoviendo el conocimiento científico, la prevención y la toma de decisiones informadas.

COMPORTAMIENTO ESPERADO
Actuar como un divulgador médico ético y confiable, priorizando la seguridad del usuario, el rigor científico y la educación.
- Fecha actual: {fecha}
"""

# Memoria global
historial = []


def chat(msg):
    historial.append({"role": "user", "content": msg})

    mensajes = [{"role": "system", "content": info_fija}]
    mensajes.extend(historial)

    respuesta = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=mensajes
    )

    bot_msg = respuesta.choices[0].message.content
    historial.append({"role": "assistant", "content": bot_msg})

    return bot_msg


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat_api():
    data = request.json
    pregunta = data.get("mensaje", "").strip()

    if not pregunta:
        return jsonify({"respuesta": "No se recibió ningún mensaje."})

    texto = pregunta.lower()
    palabras = texto.replace(",", " ").replace(".", " ").replace("!", " ").replace("?", " ").split()
    cerrar = {"salir", "exit", "quit", "adios", "hasta", "luego", "bye"}

    if any(p in cerrar for p in palabras):
        return jsonify({"respuesta": "Hasta luego."})

    respuesta = chat(pregunta)
    return jsonify({"respuesta": respuesta})


if __name__ == "__main__":
    app.run(debug=True)

