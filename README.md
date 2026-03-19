# AttorneyAgent

AttorneyAgent es un sistema diseñado para funcionar como un asistente y asesor legal automatizado. Está compuesto por una arquitectura basada en microservicios, lo que permite que cada componente sea escalable, independiente y fácil de mantener.

## Arquitectura del Sistema

El proyecto está dividido principalmente en 4 servicios:

1. **WhatsApp Ingress (`whatsapp-ingress`)**: Puerta de entrada para mensajes de WhatsApp. Actúa como Webhook oficial de Meta, validando firmas y enviando datos al Middleware.
2. **Middleware (`middleware`)**: Orquestador central. Gestiona la sesión, el historial de conversación y enruta las solicitudes al Agente de IA.
3. **Agent (`agent`)**: Motor de IA (utilizando Vertex AI / Gemini) que analiza las consultas legales y genera respuestas basadas en conocimiento especializado.
4. **Firebase MCP Server (`firebase-mcp-server`)**: Servidor Model Context Protocol que gestiona las sesiones en Firestore y facilita la transferencia a agentes humanos.

## Diagrama de Flujo

```mermaid
graph LR
    User((Usuario)) <--> WA[WhatsApp]
    WA <--> Ingress[WhatsApp Ingress]
    Ingress <--> Mid[Middleware]
    Mid <--> Agent[Agent IA]
    Agent <--> MCP[Firebase MCP Server]
    MCP <--> DB[(Firestore)]
```

## Replicación del Proyecto

Para replicar este proyecto en tu propio entorno de Google Cloud Platform (GCP), sigue estos pasos:

### 1. Prerrequisitos
- Cuenta de GCP con facturación habilitada.
- [Google Cloud SDK (gcloud)](https://cloud.google.com/sdk/docs/install) instalado y configurado.
- [Docker](https://www.docker.com/products/docker-desktop) instalado.
- Una App de WhatsApp Business configurada en el [Meta for Developers Dashboard](https://developers.facebook.com/).

### 2. Configuración de Variables de Entorno
Cada servicio contiene un archivo `.env.example`. Debes crear un archivo `.env` en cada carpeta basado en dicho ejemplo:
- `agent/.env`
- `middleware/.env`
- `whatsapp-ingress/.env`
- `firebase-mcp-server/.env`

> [!IMPORTANT]
> Nunca subas los archivos `.env` a GitHub. Ya están incluidos en el `.gitignore` por seguridad.

### 3. Orden de Despliegue Sugerido
Se recomienda desplegar en el siguiente orden para obtener las URLs necesarias para los servicios dependientes:

1. **Firebase MCP Server**: Provee el motor de sesiones en Firestore.
2. **Agent**: Provee el cerebro de IA. Requiere acceso a Vertex AI.
3. **Middleware**: Orquestador. Configura la `AGENT_SERVICE_URL` con la URL obtenida del Agente.
4. **WhatsApp Ingress**: Webhook. Configura la `MIDDLEWARE_URL` con la URL obtenida del Middleware.

### 4. Instrucciones Detalladas por Servicio
Cada carpeta contiene su propio `README.md` con instrucciones específicas de despliegue en Cloud Run:
- [Documentación del Agente (Agent)](./agent/README.md)
- [Documentación del Middleware](./middleware/README.md)
- [Documentación de WhatsApp Ingress](./whatsapp-ingress/README.md)
- [Documentación de Firebase MCP Server](./firebase-mcp-server/README.md)

## Uso de Google Cloud Platform (GCP)
Toda la infraestructura está diseñada para ser **Serverless** mediante **Cloud Run**, lo que garantiza autoescalado, seguridad y eficiencia en costos.
