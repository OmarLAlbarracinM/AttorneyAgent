from pydantic import BaseModel, Field
from typing import Optional, List, Dict

class WebhookPayload(BaseModel):
    phone_number: str = Field(..., alias="phone_number")
    message_text: str = Field(..., alias="message_text")
    sender_type: str = Field(default="customer", alias="sender_type")

    class Config:
        populate_by_name = True

class AgentResponse(BaseModel):
    reply: str
    status: str
    session_id: Optional[str] = None
