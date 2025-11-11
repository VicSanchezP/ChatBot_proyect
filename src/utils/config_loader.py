import yaml
import json

class ConfigLoader:
    @staticmethod
    def load_config(config_path):
        """Cargar configuración desde archivo YAML"""
        try:
            with open(config_path, 'r', encoding='utf-8') as file:
                return yaml.safe_load(file)
        except Exception as e:
            print(f"Error cargando configuración: {e}")
            return {}
    
    @staticmethod
    def load_commands(commands_path):
        """Cargar comandos desde archivo JSON"""
        try:
            with open(commands_path, 'r', encoding='utf-8') as file:
                return json.load(file)
        except Exception as e:
            print(f"Error cargando comandos: {e}")
            return {}