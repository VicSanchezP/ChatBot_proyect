import logging
import os
from datetime import datetime

def setup_logger(config):
    """Configurar sistema de logging"""
    log_level = getattr(logging, config.get('level', 'INFO').upper())
    
    # Crear directorio de logs si no existe
    log_file = config.get('file', 'logs/chatbot.log')
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )