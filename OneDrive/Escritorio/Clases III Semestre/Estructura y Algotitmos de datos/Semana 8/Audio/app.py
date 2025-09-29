from flask import Flask, render_template, request, jsonify
import speech_recognition as sr
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Directorio donde se guardarán temporalmente los audios
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/transcribe', methods=['POST'])
def transcribe():
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400

    audio_file = request.files['audio']
    filename = secure_filename(audio_file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    audio_file.save(filepath)

    # Inicializar el reconocedor de voz
    recognizer = sr.Recognizer()

    try:
        with sr.AudioFile(filepath) as source:
            audio = recognizer.record(source)
        # Transcribir audio usando la API de Google
        text = recognizer.recognize_google(audio, language='es-ES')  # Cambia 'es-ES' si necesitas otro idioma

        os.remove(filepath)  # Eliminar archivo temporal

        return jsonify({'text': text})
    except sr.UnknownValueError:
        os.remove(filepath)
        return jsonify({'error': 'No se pudo entender el audio'}), 400
    except sr.RequestError as e:
        os.remove(filepath)
        return jsonify({'error': f'Error en la API de reconocimiento: {str(e)}'}), 500
    except Exception as e:
        os.remove(filepath)
        return jsonify({'error': f'Error inesperado: {str(e)}'}), 500

if __name__ == '__main__':  # ← este era el error principal
    app.run(debug=True)
