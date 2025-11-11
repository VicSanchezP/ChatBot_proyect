import speech_recognition as sr
import logging

class VoiceRecognizer:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        self._setup_voice_recognition()
    
    def _setup_voice_recognition(self):
        """Configurar el reconocimiento de voz"""
        try:
            self.recognizer.energy_threshold = self.config['energy_threshold']
            self.recognizer.dynamic_energy_threshold = False
            
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source)
            
            self.logger.info("Reconocimiento de voz configurado")
        except Exception as e:
            self.logger.error(f"Error configurando voz: {e}")
    
    def listen(self):
        """Escuchar y transcribir audio - ASEGURA RETORNAR STRING"""
        try:
            with self.microphone as source:
                self.logger.debug("Escuchando...")
                audio = self.recognizer.listen(
                    source, 
                    timeout=self.config['timeout'],
                    phrase_time_limit=self.config['phrase_time_limit']
                )
            
            text = self.recognizer.recognize_google(
                audio, 
                language=self.config['language']
            )
            
            # Asegurar que es string
            if isinstance(text, str):
                self.logger.info(f"Usuario dijo: {text}")
                return text.lower()
            else:
                return "no_entendido"
            
        except sr.WaitTimeoutError:
            self.logger.debug("Timeout en escucha")
            return None
        except sr.UnknownValueError:
            self.logger.warning("No se pudo entender el audio")
            return "no_entendido"
        except sr.RequestError as e:
            self.logger.error(f"Error del servicio: {e}")
            return "error_servicio"
        except Exception as e:
            self.logger.error(f"Error inesperado: {e}")
            return "error"