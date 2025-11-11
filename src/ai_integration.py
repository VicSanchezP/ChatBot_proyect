import os
from dotenv import load_dotenv
import logging
import random
from typing import Optional

class AIIntegration:
    def __init__(self, provider="local"):
        self.provider = provider
        self.logger = logging.getLogger(__name__)
        self.conversation_history = []
        self.client = None
        self.api_url: Optional[str] = None  # Tipo explícito
        self.headers = None
        
        if provider == "openai":
            self._setup_openai()
        elif provider == "huggingface":
            self._setup_huggingface()
        elif provider == "local":
            self._setup_local_ai()
        else:
            self.logger.warning(f"Proveedor {provider} no reconocido, usando local")
            self._setup_local_ai()
    
    def _setup_openai(self):
        """Configurar OpenAI"""
        try:
            load_dotenv()
            api_key = os.getenv("OPENAI_API_KEY")
            
            if not api_key:
                self.logger.warning("OpenAI API key no encontrada, usando modo local")
                self.provider = "local"
                self._setup_local_ai()
                return
            
            # Intentar importar OpenAI
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=api_key)
                self.logger.info("OpenAI configurado correctamente")
            except ImportError:
                self.logger.warning("OpenAI no está instalado, usando modo local")
                self.provider = "local"
                self._setup_local_ai()
                
        except Exception as e:
            self.logger.error(f"Error configurando OpenAI: {e}")
            self.provider = "local"
            self._setup_local_ai()
    
    def _setup_huggingface(self):
        """Configurar Hugging Face"""
        try:
            load_dotenv()
            api_key = os.getenv("HUGGINGFACE_API_KEY")
            
            # URL para un modelo de chat genérico - SIEMPRE definida
            self.api_url = "https://api-inference.huggingface.co/models/microsoft/DialoGPT-medium"
            
            if api_key:
                self.headers = {"Authorization": f"Bearer {api_key}"}
            else:
                self.headers = {}
                self.logger.warning("Hugging Face API key no encontrada, usando sin autenticación")
            
            self.logger.info("Hugging Face configurado")
            
        except Exception as e:
            self.logger.error(f"Error configurando Hugging Face: {e}")
            self.provider = "local"
            self._setup_local_ai()
    
    def _setup_local_ai(self):
        """Configurar IA con respuestas inteligentes locales"""
        self.knowledge_base = {
            "hola": "¡Hola! ¿Cómo estás? Soy tu asistente de voz.",
            "qué eres": "Soy un chatbot de voz creado con Python, diseñado para ayudarte y conversar contigo.",
            "quién te creó": "Fui creado por un desarrollador usando tecnologías de código abierto como SpeechRecognition y pyttsx3.",
            "qué puedes hacer": "Puedo reconocer tu voz, responder preguntas, mantener conversaciones y ejecutar comandos simples.",
            "cuál es tu nombre": "Soy tu asistente de voz personal. Puedes llamarme Asistente.",
            "cómo funcionas": "Uso reconocimiento de voz para entenderte y síntesis de voz para responderte, todo en tiempo real.",
            "gracias": "¡De nada! Estoy aquí para ayudarte.",
            "adiós": "¡Hasta luego! Fue un gusto hablar contigo."
        }
        
        self.context_keywords = {
            "python": "Python es un lenguaje excelente para proyectos como este. Es versátil y tiene muchas librerías.",
            "clima": "Puedo ayudarte con el clima si configuras una API key del servicio correspondiente.",
            "noticias": "Para noticias, necesitaría conectarme a un servicio de noticias.",
            "hora": self._get_current_time,
            "fecha": self._get_current_date
        }
        
        self.logger.info("IA local configurada")
    
    def _get_current_time(self):
        from datetime import datetime
        return f"Son las {datetime.now().strftime('%H:%M')}"
    
    def _get_current_date(self):
        from datetime import datetime
        return f"Hoy es {datetime.now().strftime('%d/%m/%Y')}"
    
    def get_response(self, user_input):
        """Obtener respuesta inteligente"""
        # Validar input
        if not isinstance(user_input, str) or not user_input.strip():
            return "No pude entender lo que dijiste"
        
        user_input_lower = user_input.lower()
        
        try:
            if self.provider == "openai" and self.client is not None:  # Verificación explícita
                return self._get_openai_response(user_input)
            elif self.provider == "huggingface" and self.api_url is not None:  # Verificación explícita
                return self._get_huggingface_response(user_input)
            else:
                return self._get_local_response(user_input_lower)
                
        except Exception as e:
            self.logger.error(f"Error en get_response: {e}")
            return self._get_fallback_response(user_input_lower)
    
    def _get_openai_response(self, user_input):
        """Obtener respuesta de OpenAI - CORREGIDO"""
        try:
            # Verificar que client no es None
            if self.client is None:
                self.logger.warning("OpenAI client no está inicializado")
                return self._get_local_response(user_input.lower())
            
            messages = [
                {
                    "role": "system",
                    "content": "Eres un asistente de voz útil y conversacional. Responde de forma concisa y natural. Máximo 2-3 frases."
                },
                {
                    "role": "user", 
                    "content": user_input
                }
            ]
            
            # CORREGIDO: Verificación de que client no es None
            response = self.client.chat.completions.create(  # ✅ Ahora seguro que no es None
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=150,
                temperature=0.7
            )
            
            ai_response = response.choices[0].message.content
            return ai_response if ai_response else "No pude generar una respuesta."
            
        except Exception as e:
            self.logger.error(f"Error con OpenAI: {e}")
            return self._get_local_response(user_input.lower())
    
    def _get_huggingface_response(self, user_input):
        """Usar Hugging Face para respuestas - CORREGIDO"""
        try:
            import requests
            
            # CORREGIDO: Verificación explícita de que api_url no es None
            if self.api_url is None:
                self.logger.warning("Hugging Face API URL no configurada")
                return self._get_local_response(user_input.lower())
            
            payload = {"inputs": user_input}
            
            # ✅ Ahora api_url es seguro que no es None
            response = requests.post(
                self.api_url,  # ✅ Tipo str garantizado
                headers=self.headers, 
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    return result[0].get('generated_text', 'No pude generar una respuesta')
                elif isinstance(result, dict) and 'generated_text' in result:
                    return result['generated_text']
                else:
                    return "El servicio está procesando, intenta en un momento."
            else:
                self.logger.warning(f"Hugging Face API error: {response.status_code}")
                return "El servicio no está disponible en este momento."
                
        except Exception as e:
            self.logger.error(f"Error con Hugging Face: {e}")
            return self._get_local_response(user_input.lower())
    
    def _get_local_response(self, user_input_lower):
        """Respuesta usando conocimiento local"""
        # Buscar respuesta directa
        for question, answer in self.knowledge_base.items():
            if question in user_input_lower:
                return answer
        
        # Buscar por palabras clave contextuales
        for keyword, response in self.context_keywords.items():
            if keyword in user_input_lower:
                if callable(response):
                    return response()  # Si es una función, ejecutarla
                return response
        
        # Respuesta contextual inteligente
        return self._generate_contextual_response(user_input_lower)
    
    def _generate_contextual_response(self, user_input_lower):
        """Generar respuesta contextual basada en palabras clave"""
        if any(word in user_input_lower for word in ['cómo', 'cómo se']):
            return "Te explico cómo funciona eso. Es un proceso interesante que podemos explorar juntos."
        
        elif any(word in user_input_lower for word in ['por qué', 'porqué']):
            return "Esa es una buena pregunta. La razón principal tiene que ver con cómo están diseñados estos sistemas."
        
        elif any(word in user_input_lower for word in ['cuándo']):
            return "El timing depende de varios factores. ¿Te interesa saber más sobre la planificación?"
        
        elif any(word in user_input_lower for word in ['dónde', 'lugar']):
            return "La ubicación es un factor importante. ¿Quieres que profundice en aspectos geográficos?"
        
        elif '?' in user_input_lower:
            return "Interesante pregunta. Voy a reflexionar sobre eso y darte la mejor respuesta posible."
        
        else:
            # Respuestas conversacionales variadas
            conversational_responses = [
                "Eso suena fascinante. ¿Puedes contarme más detalles?",
                "Interesante punto. Desde mi perspectiva, eso tiene varias implicaciones.",
                "Voy a procesar esa información. Mientras tanto, ¿hay algo específico que te gustaría saber?",
                "Comprendo lo que dices. En el mundo de la tecnología, eso es muy relevante.",
                "Gracias por compartir eso. Me ayuda a entender mejor tus necesidades.",
                "Interesante, ¿puedes desarrollarlo un poco más?",
                "Voy a necesitar más contexto para responderte adecuadamente"
            ]
            return random.choice(conversational_responses)
    
    def _get_fallback_response(self, user_input_lower):
        """Respuesta de fallback cuando todo falla"""
        fallback_responses = [
            "Interesante, ¿puedes contarme más sobre eso?",
            "No estoy seguro de entender completamente. ¿Puedes reformular?",
            "Eso es algo sobre lo que puedo investigar. ¿Tienes alguna pregunta específica?",
            "Comprendo. ¿Hay algo más en lo que pueda ayudarte?",
            "Gracias por la información. Estoy aquí para seguir conversando contigo."
        ]
        return random.choice(fallback_responses)