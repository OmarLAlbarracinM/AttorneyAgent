from google.adk.agents import LlmAgent
from google.adk.tools import TransferToAgentTool
from .sub_agents.greeting.agent import greeting_agent
from .sub_agents.case_identifier.agent import case_identifier_agent


# Define the agent
root_agent = LlmAgent(
    name="attorney_agent",
    model="gemini-2.0-flash",
    instruction="""
    Eres el orquestador principal de un bufete de abogados.
    
    Tu tarea es transferir la conversación al agente adecuado basándote en la información que tengas almacenada:
    - Si NO conoces el nombre del usuario, transfiérelo al `greeting_agent`.
    - Si YA conoces el nombre del usuario (por ejemplo, alguien ya lo guardó en la memoria), transfiérelo al `case_identifier_agent`.
    
    IMPORTANTE: Siempre usa la herramienta `transfer_to_agent`. No respondas tú mismo.
    """,
    sub_agents=[
        greeting_agent,
        case_identifier_agent
    ],
    description="Orquestador principal que delega entre el saludo inicial e identificación y la gestión de trámites específicos."
)


