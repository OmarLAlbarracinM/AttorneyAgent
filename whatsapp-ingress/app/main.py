import hmac
import hashlib
import logging
from fastapi import FastAPI, Request, Response, HTTPException, BackgroundTasks
from app.core.config import settings
from app.schemas.middleware import NormalizedMessage
from app.services.middleware_client import forward_to_middleware

app = FastAPI(title="WhatsApp Ingress Service")
logger = logging.getLogger("uvicorn")

def verify_meta_signature(payload: bytes, signature: str):
    """Verifica que la petición venga realmente de Meta"""
    if not settings.APP_SECRET:
        logger.warning("APP_SECRET no configurado. Saltando validación de firma.")
        return True
    
    if not signature:
        return False

    # Meta envía la firma como sha256=HASH
    if signature.startswith("sha256="):
        signature = signature[7:]

    expected_signature = hmac.new(
        settings.APP_SECRET.encode(),
        payload,
        hashlib.sha256
    ).hexdigest()

    return hmac.compare_digest(expected_signature, signature)

@app.get("/webhook")
async def verify_meta_webhook(request: Request):
    """Paso 1: Validación obligatoria de Meta"""
    params = request.query_params
    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge")

    if mode == "subscribe" and token == settings.VERIFY_TOKEN:
        logger.info("Webhook Validado por Meta")
        return Response(content=challenge, media_type="text/plain")
    
    raise HTTPException(status_code=403, detail="Token de verificación inválido")

@app.post("/webhook")
async def receive_message(request: Request):
    """Paso 2: Recepción, Validación y Procesamiento síncrono (para debug)"""
    body_bytes = await request.body()
    signature = request.headers.get("X-Hub-Signature-256")

    # 1. Validar Firma
    if not verify_meta_signature(body_bytes, signature):
        logger.warning("Firma de Meta inválida")
        raise HTTPException(status_code=403, detail="Invalid signature")

    try:
        body = await request.json()
        logger.info(f"Webhook recibido: {body.get('object')}")
        
        # Extraer datos de la estructura profunda de Meta
        entry = body.get("entry", [{}])[0]
        changes = entry.get("changes", [{}])[0]
        value = changes.get("value", {})
        
        if "messages" not in value:
            event_type = "status_update" if "statuses" in value else "unknown"
            logger.info(f"Evento ignorado (tipo: {event_type})")
            return {"status": "ignored_event"}

        msg_data = value["messages"][0]
        phone = msg_data["from"]
        logger.info(f"Mensaje detectado de {phone}")
        
        role = "support" if phone in settings.SUPPORT_NUMBERS else "customer"

        normalized_payload = NormalizedMessage(
            phone_number=phone,
            message_text=msg_data.get("text", {}).get("body", ""),
            message_id=msg_data["id"],
            sender_type=role,
            timestamp=msg_data["timestamp"]
        )

        # 2. Enviar al Middleware SÍNCRONAMENTE
        logger.info(f"Enviando mensaje {normalized_payload.message_id} al middleware...")
        result = await forward_to_middleware(normalized_payload)
        logger.info(f"Resultado del middleware: {result.get('status')}")
        
        # 3. Enviar Respuesta de vuelta a WhatsApp
        reply_text = result.get("reply")
        if reply_text:
            logger.info(f"Enviando respuesta a {phone}...")
            from app.services.meta_service import send_whatsapp_message
            await send_whatsapp_message(phone, reply_text)
        
        return {"status": "accepted", "message_id": normalized_payload.message_id, "middleware_result": result}

    except Exception as e:
        logger.error(f"Error procesando webhook: {e}")
        return {"status": "error_logged"}