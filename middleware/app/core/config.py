import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    # Proyecto GCP (Necesario para Firestore)
    GCP_PROJECT: str = os.getenv("GCP_PROJECT")
    
    # Orquestación de Microservicios (URLs de Cloud Run)
    # Se usan para el forward al Agente y el Egress de vuelta al Ingress
    AGENT_SERVICE_URL: str = os.getenv("AGENT_SERVICE_URL")

    # Seguridad y Filtros
    # Los números de soporte pueden saltarse ciertas lógicas del agente si es necesario
    SUPPORT_NUMBERS: str = os.getenv("SUPPORT_NUMBERS", "")

    class Config:
        case_sensitive = True

settings = Settings()