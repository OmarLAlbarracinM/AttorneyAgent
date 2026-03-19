# Agente (Agent) de Inteligencia Artificial

Este servicio es el encargado del razonamiento principal del asistente legal experto.

## Funcionalidad Paso a Paso

1. **Recepción del Input**: El Agente se expone como un endpoint de API que recibe el perfil del usuario (nombre, contexto, sesión) y su mensaje actual enviado originalmente desde el Middleware.
2. **Construcción del Prompt y Memoria**: Agrega contexto sobre cómo tiene que responder (personalidad, límites, políticas legales), y mantiene el hilo lógico con el historial extraído y proporcionado por el middleware.
3. **Generación vía LLM**: Utilizando modelos generativos de Google/OpenAI, genera una respuesta que es coherente y jurídicamente concisa, resolviendo la duda del cliente.
4. **Respuesta Rápida**: Retorna esta respuesta hacia el middleware, quien al final se encarga de transmitirla de nuevo al cliente.

## Estructura de Componentes

- **`agent.py`**: El orquestador principal (Root Agent). Define la lógica de alto nivel y delega tareas a los sub-agentes según el estado de la conversación.
- **`sub_agents/`**: Directorio que contiene los agentes especializados:
  - `greeting`: Encargado del saludo inicial y captura de nombre.
  - `case_identifier`: Encargado de identificar el problema legal y recopilar datos del caso.
- **`deploy_cloud_run.sh`**: Script de automatización para el despliegue en Google Cloud.

## Despliegue en GCP Cloud Run

Este servicio se despliega empaquetado como un contenedor Docker. A continuación, el proceso paso a paso para publicarlo de manera manual (o por CI/CD) en la nube:

1. **Construcción de la Imagen (Docker Build)**
   Empaqueta la aplicación en una imagen base de Python junto con las librerías principales de LangChain/LlamaIndex (o similar según se use en el proyecto):
   ```bash
   docker build -t gcr.io/TU_PROYECTO_GCP/agent_ai:latest .
   ```

2. **Autenticación en GCP**
   Asegúrate de haber iniciado sesión y de configurar el artefacto de contenedores (Container Registry o Artifact Registry):
   ```bash
   gcloud auth configure-docker
   ```

3. **Subida de la Imagen**
   Sube la imagen de tu agente a Google Container/Artifact Registry:
   ```bash
   docker push gcr.io/TU_PROYECTO_GCP/agent_ai:latest
   ```

4. **Despliegue en Cloud Run**
   Ejecuta el despliegue hacia Cloud Run inyectando las API Keys que requiere IA:
   ```bash
   gcloud run deploy agente-ai \
     --image gcr.io/TU_PROYECTO_GCP/agent_ai:latest \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated \
     --set-env-vars="LLM_API_KEY=tu_secreto,MODE=production" \
     --port 8080
   ```

5. Ya tendrías una URL pública asignada a `agente-ai` funcionando al escalar.
