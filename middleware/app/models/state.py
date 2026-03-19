from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class SessionStatus(str, Enum):
    INITIALIZED = "initialized"
    IN_PROGRESS = "in_progress"
    FINISHED = "finished"

class SessionState(BaseModel):
    """Estructura del documento en Firestore"""
    phone_number: str
    session_id: str
    status: SessionStatus = SessionStatus.INITIALIZED
    agent_enabled: bool = True
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class WebhookPayload(BaseModel):
    """Lo que el Ingress le envía al Middleware"""
    phone_number: str
    message_text: str
    message_id: str
    sender_type: str
    timestamp: str

class AgentResponse(BaseModel):
    """Lo que el Agente responde al Middleware"""
    reply: str
    end_of_task: bool = False