import pyttsx3
from gtts import gTTS
import os
import tempfile
import logging
import platform

class TextToSpeech:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.engine = None
        self.use_gtts = config['engine'] in ['gtts', 'both']
        self.use_pyttsx3 = config['engine'] in ['pyttsx3', 'both']
        
        if self.use_pyttsx3:
            self._init_pyttsx3()
    
    def _init_pyttsx3(self):
        """Inicializar motor offline"""
        try:
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', self.config['rate'])
            
            # Buscar voz en español
            voices = self.engine.getProperty('voices')
            for voice in voices:
                if 'spanish' in voice.name.lower() or 'español' in voice.name.lower():
                    self.engine.setProperty('voice', voice.id)
                    break
            
            self.logger.info("Motor TTS offline inicializado")
        except Exception as e:
            self.logger.error(f"Error inicializando pyttsx3: {e}")
            self.use_pyttsx3 = False
    
    def speak_gtts(self, text):
        """Usar Google TTS con reproducción nativa del sistema"""
        try:
            # Crear archivo temporal
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp_file:
                tts = gTTS(text=text, lang=self.config['language'], slow=False)
                tts.save(tmp_file.name)
                
                # Reproducir según el sistema operativo
                system = platform.system()
                if system == "Windows":
                    os.system(f'start {tmp_file.name}')
                elif system == "Darwin":  # macOS
                    os.system(f'afplay {tmp_file.name}')
                else:  # Linux
                    os.system(f'mpg123 {tmp_file.name}')
                
                # Pequeña pausa para que reproduzca
                import time
                time.sleep(len(text) * 0.1)  # Aproximado basado en longitud
                
                # Limpiar archivo temporal
                os.unlink(tmp_file.name)
                
        except Exception as e:
            self.logger.error(f"Error con gTTS: {e}")
            raise
    
    def speak_pyttsx3(self, text):
        """Usar pyttsx3 (offline)"""
        if self.engine and self.use_pyttsx3:
            self.engine.say(text)
            self.engine.runAndWait()
        else:
            raise Exception("Motor pyttsx3 no disponible")
    
    def speak(self, text):
        """Hablar texto usando el motor configurado"""
        self.logger.info(f"Bot responde: {text}")
        
        try:
            if self.config['engine'] == 'gtts':
                self.speak_gtts(text)
            elif self.config['engine'] == 'pyttsx3':
                self.speak_pyttsx3(text)
            elif self.config['engine'] == 'both':
                try:
                    self.speak_gtts(text)
                except:
                    self.speak_pyttsx3(text)
                    
        except Exception as e:
            self.logger.error(f"Error en síntesis de voz: {e}")
            # Fallback: imprimir en consola
            print(f"Bot (fallback): {text}")