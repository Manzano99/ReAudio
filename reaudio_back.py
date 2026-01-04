import os
import pyttsx3
import pypdf
from docx import Document

class MotorReaudio:
    def __init__(self):
        # Inicializamos el motor de voz (TTS)
        self.voz = pyttsx3.init()

    def verificar_entrada(self, ruta):
        """Valida que el archivo sea apto para ser procesado por el Back."""
        if not os.path.exists(ruta):
            raise FileNotFoundError("Archivo no encontrado en el sistema.")
        
        formatos_validos = ['.pdf', '.docx', '.txt']
        ext = os.path.splitext(ruta)[1].lower()
        if ext not in formatos_validos:
            raise ValueError(f"El backend de Reaudio no soporta {ext}.")
        return ext

    def procesar_texto(self, ruta):
        """Extrae el contenido limpio del documento."""
        ext = self.verificar_entrada(ruta)
        contenido = ""

        if ext == '.pdf':
            lector = pypdf.PdfReader(ruta)
            for pagina in lector.pages:
                texto_pag = pagina.extract_text()
                if texto_pag:
                    contenido += texto_pag + "\n"
        
        elif ext == '.docx':
            doc = Document(ruta)
            for parrafo in doc.paragraphs:
                contenido += parrafo.text + "\n"
        
        elif ext == '.txt':
            with open(ruta, 'r', encoding='utf-8') as f:
                contenido = f.read()

        return contenido.strip()

    def generar_audio(self, texto, ruta_salida, velocidad=200):
        """Convierte texto a audio MP3 usando el motor configurado."""
        try:
            self.voz.setProperty('rate', int(velocidad))
            self.voz.save_to_file(texto, ruta_salida)
            self.voz.runAndWait()
        except Exception as e:
            raise RuntimeError(f"Error crítico en reaudio_back: {e}")