import httpx
import logging
from app.core.config import settings
from app.schemas.middleware import NormalizedMessage

logger = logging.getLogger("uvicorn")

async def forward_to_middleware(payload: NormalizedMessage):
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{settings.MIDDLEWARE_URL}/process",
                json=payload.model_dump(),
                timeout=20.0
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error comunicando con Middleware: {e}")
            return {"status": "error", "message": str(e)}