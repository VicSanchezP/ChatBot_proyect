#!/usr/bin/env python3
"""
Chatbot de Voz - Módulo Principal
"""
import logging
from src.voice_recognizer import VoiceRecognizer
from src.text_to_speech import TextToSpeech
from src.chatbot_engine import ChatbotEngine
from src.utils.config_loader import ConfigLoader
from src.utils.logger import setup_logger

class VoiceChatbot:
    def __init__(self, config_path="config/settings.yaml"):
        # Configuración
        self.config = ConfigLoader.load_config(config_path)
        setup_logger(self.config['logging'])
        
        self.logger = logging.getLogger(__name__)
        
        # Inicializar módulos
        self.voice_recognizer = VoiceRecognizer(self.config['voice'])
        self.text_to_speech = TextToSpeech(self.config['tts'])
        self.chatbot_engine = ChatbotEngine(self.config['chatbot'])
        
        self.logger.info("Chatbot de voz inicializado correctamente")
    
    def run(self):
        """Ejecutar el chatbot principal"""
        self.logger.info("Iniciando conversación...")
        self.text_to_speech.speak("Hola, soy tu asistente de voz. ¿En qué puedo ayudarte?")
        
        while True:
            try:
                # Escuchar usuario
                user_input = self.voice_recognizer.listen()
                
                if user_input == "exit":
                    break
                
                if user_input and user_input != "no_entendido":
                    # Procesar mensaje
                    response = self.chatbot_engine.get_response(user_input)
                    
                    # Responder
                    self.text_to_speech.speak(response)
                    
            except KeyboardInterrupt:
                self.logger.info("Chatbot interrumpido por el usuario")
                break
            except Exception as e:
                self.logger.error(f"Error en el loop principal: {e}")
                self.text_to_speech.speak("Ha ocurrido un error interno")
        
        self.text_to_speech.speak("Hasta luego, fue un gusto ayudarte")

if __name__ == "__main__":
    chatbot = VoiceChatbot()
    chatbot.run()