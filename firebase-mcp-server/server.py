from mcp.server.fastmcp import FastMCP
from google.cloud import firestore
import os

from typing import Union

# Inicializamos Firestore referenciando la db especifica 'chatbot-dev'
# Al ejecutarse en Cloud Run o localmente con gcloud auth application-default, tomará las credenciales ADC solitas.
db = firestore.Client(database='chatbot-dev')

# Instanciamos el servidor FastMCP
mcp = FastMCP("Firebase Handoff Server")

def normalize_phone(phone_number: Union[str, int]) -> str:
    """Elimina el prefijo '+' si existe y convierte a string."""
    phone_str = str(phone_number).strip()
    if phone_str.startswith("+"):
        return phone_str[1:]
    return phone_str

@mcp.tool()
def consultar_sesion(phone_number: Union[str, int]) -> str:
    """Consulta el estado de la sesión de un usuario en Firebase Firestore.
    
    Args:
        phone_number: El número de teléfono del usuario que identifica su sesión.
    """
    phone_str = normalize_phone(phone_number)
    print(f"DEBUG: MCP consultar_sesion llamado con phone_number='{phone_str}'")
    try:
        doc_ref = db.collection("sessions").document(phone_str)
        doc = doc_ref.get()
        if doc.exists:
            datos = doc.to_dict()
            return f"Sesión encontrada para '{phone_str}':\n{datos}"
        else:
            return f"No se encontró sesión para el usuario '{phone_str}'."
    except Exception as e:
        return f"Error al consultar Firestore: {str(e)}"

@mcp.tool()
def actualizar_estado_sesion(phone_number: Union[str, int], agent_enabled: bool, status: str) -> str:
    """Actualiza el estado de la sesión de un usuario, usado principalmente para transferir a un agente humano.
    
    Usa esta herramienta cuando necesites cambiar el estado de la conversación (e.g. status='human_escalation', agent_enabled=False).
    Asegúrate de NO cambiar el session_id existente.
    
    Args:
        phone_number: El número de teléfono del usuario.
        agent_enabled: Booleano que indica si la IA debe seguir respondiendo (generalmente False al transferir).
        status: El nuevo estado de la conversación.
    """
    phone_str = normalize_phone(phone_number)
    print(f"DEBUG: MCP actualizar_estado_sesion llamado con phone_number='{phone_str}', agent_enabled={agent_enabled}, status='{status}'")
    try:
        doc_ref = db.collection("sessions").document(phone_str)
        
        datos_actualizacion = {
            "agent_enabled": agent_enabled,
            "status": status,
            "updated_at": firestore.SERVER_TIMESTAMP
        }
        
        # Si el documento no existe, lo creará con estos campos (upsert)
        doc_ref.set(datos_actualizacion, merge=True)
        return f"Éxito: Sesión de '{phone_str}' actualizada a status='{status}', agent_enabled={agent_enabled}."
    except Exception as e:
        return f"Error crítico al actualizar la sesión en Firestore: {str(e)}"

import os

if __name__ == "__main__":
    # Cloud Run provee el puerto como variable de entorno PORT, por defecto 8080
    port = int(os.environ.get("PORT", 8080))
    mcp.settings.host = "0.0.0.0"
    mcp.settings.port = port
    
    print(f"Iniciando servidor FastMCP de Firebase en modo SSE (0.0.0.0:{port})...")
    mcp.run(transport='sse')
