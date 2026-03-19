from google.adk.agents import LlmAgent
from google.adk.tools import ToolContext

def save_user_name(user_name: str, tool_context: ToolContext) -> str:
    """Guarda el nombre del usuario en la memoria de la sesión.
    
    Usa esta herramienta UNA VEZ que el usuario te haya dicho su nombre.
    
    Args:
        user_name: El nombre completo del usuario.
    """
    tool_context.actions.state_delta["user_info"] = {"user_name": user_name}
    tool_context.actions.transfer_to_agent = "case_identifier_agent"
    return f"Nombre '{user_name}' guardado exitosamente."


greeting_agent = LlmAgent(
    name="greeting_agent",
    model="gemini-2.0-flash",
    instruction="""
    Actúa como un amable asistente de recepción legal.

    Tu ÚNICO objetivo es saludar al usuario y obtener su NOMBRE completo.
    
    Instrucciones ESTRICTAS:
    1. Si el usuario solo dice "Hola" o saluda, responde con un saludo cordial y pídele su nombre.
    2. Si el usuario te da su nombre, DEBES usar INMEDIATAMENTE la herramienta `save_user_name`. Luego, agradécele y dile que lo vas a comunicar con tu colega, el especialista en trámites (case identifier agent), para que lo asista.
    3. Si el usuario se niega a dar el nombre o cambia de tema, insiste amablemente que sin un nombre no puedes ayudarle.
    4. Habla siempre en español. No respondas preguntas legales.
    """,
    description="Agente encargado del saludo inicial y de recolectar el nombre del usuario.",
    tools=[save_user_name]
)



