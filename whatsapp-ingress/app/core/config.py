import os
import sys
from typing import List, Optional, Any
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Credenciales Meta
    VERIFY_TOKEN: str
    WHATSAPP_TOKEN: str
    PHONE_NUMBER_ID: str
    APP_SECRET: Optional[str] = None
    
    # Orquestación
    MIDDLEWARE_URL: str
    
    # Identificación de Soporte
    SUPPORT_NUMBERS: List[str] = []

    @field_validator("SUPPORT_NUMBERS", mode="before")
    @classmethod
    def parse_support_numbers(cls, v: Any) -> List[str]:
        if isinstance(v, str):
            return [s.strip() for s in v.split(",") if s.strip()]
        if isinstance(v, (int, float)):
            return [str(v)]
        return v

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()