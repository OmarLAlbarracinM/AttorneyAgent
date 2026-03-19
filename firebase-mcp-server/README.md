# Firebase MCP Server (Handoff Manager)

Este servicio implementa un servidor **Model Context Protocol (MCP)** utilizando la librería `FastMCP`. Su función principal es gestionar las sesiones de los usuarios en **Google Cloud Firestore**, permitiendo que el Agente de IA consulte el estado de la conversación y realice transferencias (handoffs) a agentes humanos cuando sea necesario.

## Funcionalidades y Herramientas

El servidor expone las siguientes herramientas (tools) para que el Agente las utilice:

### 1. `consultar_sesion`
Consulta el estado actual de una sesión en la colección `sessions` de Firestore, identificada por el número telefónico del usuario.
- **Argumentos**: `phone_number` (string o int).
- **Retorno**: Datos de la sesión o mensaje de no encontrado.

### 2. `actualizar_estado_sesion`
Permite modificar el estado de la sesión, específicamente para habilitar/deshabilitar el agente de IA y cambiar el estatus de la conversación.
- **Argumentos**: 
  - `phone_number`: Número del usuario.
  - `agent_enabled`: Booleano (True/False).
  - `status`: Nuevo estado (ej: `human_escalation`, `completed`).
- **Uso Común**: Cuando el usuario solicita hablar con un humano, el agente llama a esta herramienta con `agent_enabled=False` y `status='human_escalation'`.

## Requisitos de Infraestructura

- **Firestore**: El servidor está configurado para conectarse a la base de datos `chatbot-dev`.
- **Autenticación**: Utiliza **Application Default Credentials (ADC)**. En Cloud Run, esto se gestiona automáticamente mediante la Service Account asignada.

## Despliegue en Cloud Run

1. **Construir la Imagen**:
   ```bash
   docker build -t gcr.io/TU_PROYECTO_GCP/firebase-mcp-server:latest .
   ```

2. **Subir al Registro**:
   ```bash
   gcloud auth configure-docker
   docker push gcr.io/TU_PROYECTO_GCP/firebase-mcp-server:latest
   ```

3. **Desplegar**:
   ```bash
   gcloud run deploy firebase-mcp-server \
       --image gcr.io/TU_PROYECTO_GCP/firebase-mcp-server:latest \
       --platform managed \
       --region us-central1 \
       --allow-unauthenticated \
       --port 8080
   ```

## Configuración Local

Para pruebas locales, asegúrate de tener configuradas las credenciales de GCP:
```bash
gcloud auth application-default login
pip install -r requirements.txt
python server.py
```
El servidor escuchará por defecto en el puerto `8080` (o el definido en la variable `PORT`).
