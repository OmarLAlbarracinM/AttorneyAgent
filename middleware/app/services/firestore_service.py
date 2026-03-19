from datetime import datetime, timedelta, timezone
import uuid
from typing import Optional
from google.cloud import firestore
from app.core.config import settings

db = firestore.Client(project=settings.GCP_PROJECT, database="chatbot-dev")

def normalize_phone(phone_number: str) -> str:
    """Elimina el prefijo '+' si existe."""
    if not phone_number:
        return ""
    if phone_number.startswith("+"):
        return phone_number[1:]
    return phone_number

async def get_or_create_session(phone_number: str):
    phone_number = normalize_phone(phone_number)
    doc_ref = db.collection("sessions").document(phone_number)
    doc = doc_ref.get()

    if not doc.exists:
        # Primera vez: aún no hay session_id, se creará en el agente
        new_data = {
            "agent_enabled": True,
            "status": "initialized",
            "session_id": None,  # Se asignará cuando el agente cree la sesión
            "phone_number": phone_number,
            "updated_at": firestore.SERVER_TIMESTAMP
        }
        doc_ref.set(new_data)
        return new_data

    data = doc.to_dict()
    status = data.get("status")
    agent_enabled = data.get("agent_enabled", True)
    updated_at = data.get("updated_at")

    # Lógica de Re-inicialización:
    # 1. Si la tarea terminó (finished).
    # 2. Si han pasado más de 24 horas desde la última actualización (timeout).
    should_reset = False
    if status == "finished":
        should_reset = True
    elif updated_at:
        # Si updated_at es un objeto datetime de Google Cloud
        if isinstance(updated_at, datetime):
            # Asegurar que comparamos con offset-aware datetimes
            if datetime.now(timezone.utc) - updated_at > timedelta(hours=24):
                should_reset = True
    
    if should_reset:
        data["status"] = "initialized"
        data["agent_enabled"] = True
        data["session_id"] = None  # Se creará nueva sesión en el agente
        doc_ref.update({
            "status": "initialized",
            "agent_enabled": True,
            "session_id": None,
            "updated_at": firestore.SERVER_TIMESTAMP
        })
    
    return data

async def update_session(phone_number: str, status: Optional[str] = None, session_id: Optional[str] = None, agent_enabled: Optional[bool] = None):
    """Actualiza el estado, session_id y/o agent_enabled en Firestore."""
    phone_number = normalize_phone(phone_number)
    doc_ref = db.collection("sessions").document(phone_number)
    update_data = {"updated_at": firestore.SERVER_TIMESTAMP}
    if status is not None:
        update_data["status"] = status
    if session_id is not None:
        update_data["session_id"] = session_id
    if agent_enabled is not None:
        update_data["agent_enabled"] = agent_enabled
    
    doc_ref.update(update_data)

async def update_session_status(phone_number: str, status: str):
    """Actualiza solo el estado de la sesión."""
    await update_session(phone_number, status=status)