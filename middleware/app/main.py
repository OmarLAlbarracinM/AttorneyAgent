import logging
from fastapi import FastAPI, HTTPException, Request
from app.services import firestore_service as db_service
from app.services.firestore_service import normalize_phone
from app.services.agent_client import call_ai_agent, create_agent_session
from app.core.schemas import WebhookPayload

app = FastAPI(title="Middleware Orchestrator")
logger = logging.getLogger("uvicorn")

@app.middleware("http")
async def log_requests(request: Request, call_next):
    if request.url.path == "/process":
        body = await request.body()
        logger.info(f"RAW REQUEST to /process: {body.decode()}")
    return await call_next(request)

@app.post("/process")
async def process_message(payload: WebhookPayload):
    phone = normalize_phone(payload.phone_number)
    user_message = payload.message_text

    logger.info(f"Iniciando procesamiento de mensaje para {phone}: {user_message[:50]}...")

    # 0. Interceptar comandos de soporte
    sender_type = getattr(payload, 'sender_type', 'customer')
    if sender_type == "support" and user_message.strip().startswith("/agent"):
        parts = user_message.strip().split()
        if len(parts) >= 2:
            target_phone = parts[1]
            logger.info(f"Soporte solicita reconectar agente para: {target_phone}")
            try:
                await db_service.update_session(target_phone, agent_enabled=True, status="initialized")
                return {"status": "success", "reply": f"Agente reconectado exitosamente para el usuario {target_phone}."}
            except Exception as e:
                logger.error(f"Error reactivando agente para {target_phone}: {e}")
                return {"status": "error", "reply": f"Error interno reactivando agente: {str(e)}"}
        else:
            return {"status": "error", "reply": "Formato incorrecto. Uso: /agent <numero_del_usuario>"}

    # 1. Recuperar Estado de Firestore
    try:
        session_data = await db_service.get_or_create_session(phone)
        session_id = session_data.get("session_id")
        logger.info(f"Sesión recuperada para {phone}: {session_id}")
    except Exception as e:
        logger.error(f"Error recuperando sesión de Firestore: {e}")
        raise HTTPException(status_code=500, detail="Database error")

    # 2. Filtro: agent_enabled
    if not session_data.get("agent_enabled", True):
        logger.info(f"Agente desactivado para {phone}")
        return {"status": "blocked", "reason": "agent_disabled"}

    # 3. Si no hay session_id, crear sesión en el agente
    if not session_id:
        try:
            session_id = await create_agent_session(phone)
            await db_service.update_session(phone, session_id=session_id, status="in_progress")
            logger.info(f"Nueva sesión creada en agente para {phone}: {session_id}")
        except Exception as e:
            logger.error(f"Error creando sesión en agente: {e}")
            raise HTTPException(status_code=500, detail="Agent session creation error")

    # 4. Invocación al Agente
    try:
        logger.info(f"Invocando agente AI para sesión {session_id}...")
        agent_response = await call_ai_agent(
            message=user_message, 
            session_id=session_id,
            phone_number=phone
        )
        logger.info(f"Respuesta recibida del agente: {agent_response.get('reply', '')[:80]}...")

        # Si el agente tuvo que crear una nueva sesión (la anterior no existía)
        new_session_id = agent_response.get("new_session_id")
        if new_session_id:
            logger.info(f"Sesión regenerada por el agente: {new_session_id}")
            session_id = new_session_id
            await db_service.update_session(phone, session_id=new_session_id)

        # 5. Gestión de Estados
        end_of_task = agent_response.get("end_of_task", False)
        new_status = "finished" if end_of_task else "in_progress"
        
        await db_service.update_session_status(phone, new_status)

        # 6. Retornar respuesta
        return {
            "reply": agent_response.get("reply"),
            "status": new_status,
            "session_id": session_id
        }

    except Exception as e:
        logger.error(f"Error en orquestación: {e}")
        raise HTTPException(status_code=500, detail=str(e))