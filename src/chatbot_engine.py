import json
import random
import datetime
from src.ai_integration import AIIntegration
from src.utils.config_loader import ConfigLoader
import logging

class ChatbotEngine:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.responses = self._load_responses()
        self.ai_engine = None
        
        if config.get('use_ai', False):
            self.ai_engine = AIIntegration(config.get('ai_provider'))
    
    def _load_responses(self):
        """Cargar respuestas desde archivo JSON"""
        try:
            with open(self.config['responses_file'], 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f"Error cargando respuestas: {e}")
            return {}
    
    def _check_patterns(self, user_input):
        """Verificar patrones en el input del usuario - CORREGIDO"""
        # Asegurarnos de que user_input es string
        if not isinstance(user_input, str):
            self.logger.warning(f"Input no es string: {type(user_input)}")
            return None
        
        user_input_lower = user_input.lower()
        
        for category, data in self.responses.items():
            for pattern in data.get('patterns', []):
                if pattern in user_input_lower:  # ¡CORREGIDO!
                    response = random.choice(data.get('responses', []))
                    
                    # Reemplazar variables
                    if '{time}' in response:
                        response = response.replace('{time}', datetime.datetime.now().strftime('%H:%M'))
                    if '{date}' in response:
                        response = response.replace('{date}', datetime.datetime.now().strftime('%d/%m/%Y'))
                    
                    return response
        
        return None
    
    def get_response(self, user_input):
        """Obtener respuesta para el input del usuario - CORREGIDO"""
        # Validar que el input sea string
        if not isinstance(user_input, str):
            self.logger.warning(f"Input inválido: {user_input}")
            return "No pude entender lo que dijiste"
        
        self.logger.debug(f"Procesando input: {user_input}")
        
        # 1. Verificar respuestas predefinidas
        response = self._check_patterns(user_input)
        if response:
            return response
        
        # 2. Usar IA si está disponible
        if self.ai_engine:
            try:
                ai_response = self.ai_engine.get_response(user_input)
                return ai_response
            except Exception as e:
                self.logger.error(f"Error con IA: {e}")
        
        # 3. Respuesta por defecto
        default_responses = [
            "Interesante, ¿puedes contarme más?",
            "No estoy seguro de entender, ¿puedes reformular?",
            "Eso suena fascinante",
            "Voy a necesitar más información sobre eso",
            "Puedes describirlo"
        ]
        
        return random.choice(default_responses)