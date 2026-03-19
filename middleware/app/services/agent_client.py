import logging
import httpx
from app.core.config import settings

logger = logging.getLogger("uvicorn")


async def create_agent_session(phone_number: str) -> str:
    """
    Crea una nueva sesión en el agente ADK y devuelve el session_id asignado.
    Con VertexAiSessionService, el session_id lo genera el Agent Engine.
    """
    create_session_url = f"{settings.AGENT_SERVICE_URL}/apps/agent/users/{phone_number}/sessions"

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(create_session_url, json={})
        response.raise_for_status()
        session_data = response.json()
        session_id = session_data.get("id")
        logger.info(f"Sesión creada en agente para {phone_number}: {session_id}")
        return session_id


async def call_ai_agent(message: str, session_id: str, phone_number: str) -> dict:
    """
    Invocación asíncrona al endpoint /run del Agente usando httpx.
    Si la sesión no existe, la crea y devuelve el nuevo session_id.
    """
    url = f"{settings.AGENT_SERVICE_URL}/run"

    # Inyectamos el phone_number en el mensaje para que el agente tenga contexto para sus herramientas
    context_prefix = f"[CONTEXT: user_phone={phone_number}]\n"
    
    payload = {
        "app_name": "agent",
        "user_id": phone_number,
        "session_id": session_id,
        "new_message": {
            "role": "user",
            "parts": [{"text": context_prefix + message}],
        },
        "streaming": False,
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            response = await client.post(url, json=payload)

            # Si la sesión no existe o es inválida, crear una nueva y reintentar.
            # ADK envuelve errores de Vertex AI (400 INVALID_ARGUMENT) como 500.
            if response.status_code in (404, 500):
                logger.info(f"Sesión {session_id} no encontrada en agente. Creando nueva...")
                new_session_id = await create_agent_session(phone_number)

                # Actualizar payload con el nuevo session_id
                payload["session_id"] = new_session_id
                response = await client.post(url, json=payload)

                # Indicar que se creó un nuevo session_id para que se actualice en Firestore
                return _parse_response(response, new_session_id=new_session_id)

            response.raise_for_status()
            return _parse_response(response)

        except httpx.HTTPStatusError as e:
            logger.error(f"Error del Agente ({e.response.status_code}): {e.response.text}")
            return {"reply": "Error de comunicación con el cerebro IA.", "end_of_task": False}
        except Exception as e:
            logger.error(f"Error inesperado en agent_client: {e}")
            return {"reply": "Error interno al procesar el mensaje.", "end_of_task": False}


def _parse_response(response, new_session_id: str = None) -> dict:
    """Parsea la respuesta del agente y extrae el texto."""
    response.raise_for_status()
    events = response.json()

    logger.debug(f"Agent raw response: {events}")

    full_reply = ""
    end_of_task = False

    if isinstance(events, list):
        for event in events:
            parts = event.get("content", {}).get("parts", [])
            for part in parts:
                if "text" in part:
                    full_reply += part["text"]

    result = {
        "reply": full_reply or "No pude obtener una respuesta del agente.",
        "end_of_task": end_of_task,
    }

    if new_session_id:
        result["new_session_id"] = new_session_id

    return result