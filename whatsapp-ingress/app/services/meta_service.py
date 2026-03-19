import httpx
import logging
from app.core.config import settings

logger = logging.getLogger("uvicorn")

async def send_whatsapp_message(to: str, text: str):
    """
    Envía un mensaje de texto a través de la API de WhatsApp (Meta Graph API).
    """
    if not settings.WHATSAPP_TOKEN or not settings.PHONE_NUMBER_ID:
        logger.error("WHATSAPP_TOKEN o PHONE_NUMBER_ID no configurados")
        return None

    url = f"https://graph.facebook.com/v18.0/{settings.PHONE_NUMBER_ID}/messages"
    
    headers = {
        "Authorization": f"Bearer {settings.WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": to,
        "type": "text",
        "text": {
            "preview_url": False,
            "body": text
        }
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            logger.info(f"Mensaje enviado exitosamente a {to}")
            return response.json()
        except Exception as e:
            logger.error(f"Error enviando mensaje a WhatsApp: {e}")
            if hasattr(e, 'response'):
                logger.error(f"Detalle error Meta: {e.response.text}")
            return None
