from pydantic import BaseModel
from typing import Optional

class NormalizedMessage(BaseModel):
    phone_number: str
    message_text: str
    message_id: str
    sender_type: str  # 'customer' o 'support'
    timestamp: str