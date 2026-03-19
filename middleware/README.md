# Middleware (Orquestador Central)

El **Middleware** es el componente puente entre las interfaces de entrada (como WhatsApp) y el motor cognitivo (el Agente). Centraliza toda la lógica de sesión, memoria, almacenamiento histórico y enrutamiento hacia el Agente IA.

## Carga y Funcionamiento Paso a Paso

1. **Recepción desde el Ingress**: Recibe mediante su propia API un mensaje estandarizado, que el `whatsapp-ingress` preparó (texto, audio convertido, emisor y timestamps).
2. **Chequeo de Estado/Sesión**: Verifica en la base de datos de memoria si el número del usuario tiene una sesión legal abierta.
3. **Construcción del Contexto**: Adjunta o compila el historial de charla reciente de este usuario, garantizando que el asistente de IA no pierda contexto ni alucine olvidando sobre qué estaban hablando.
4. **Envío al IA (Agent)**: Ejecuta un request HTTP seguro hacia el endpoint que despliega el servicio `agent`.
5. **Recepción y Procesamiento de la IA**: Toma la respuesta legal analítica de la IA, la limpia/post-procesa y solicita su redacción final al Ingress (o invoca directamente a la API de WhatsApp Graph).
6. **Cierre/Actualización de Memoria**: Guarda el último mensaje enviado junto con la interacción del usuario en la base de datos para la próxima vez.

## Estructura de Componentes

- **`app/main.py`**: Punto de entrada FastAPI. Gestiona las rutas (ej: `/process`) y coordina el flujo entre base de datos y agente.
- **`app/services/firestore_service.py`**: Capa de abstracción para Google Firestore. Maneja la creación y actualización de sesiones.
- **`app/services/agent_client.py`**: Cliente para la comunicación con el servicio `agent`.
- **`app/core/schemas.py`**: Definiciones de modelos Pydantic para la validación de datos de entrada/salida.

## Despliegue en GCP Cloud Run

Este servicio crítico necesita comunicarse correctamente a nivel de red interna/externa y contener las URL base de los demás componentes.

1. **Autenticar e iniciar el SDK de GCP**
   Si nunca usaste herramientas de Cloud en la máquina local:
   ```bash
   gcloud init
   gcloud auth configure-docker
   ```

2. **Cargar la base Docker**
   Tanto manual como usando Cloud Build, se sube el tag al Artifact Registry interno de GCP.
   ```bash
   docker build -t gcr.io/TU_PROYECTO_GCP/middleware:latest .
   docker push gcr.io/TU_PROYECTO_GCP/middleware:latest
   ```

3. **Inyectar Variables y Desplegar**
   A diferencia del agente aquí le indicamos endpoints y tokens de conexión:
   ```bash
   gcloud run deploy middleware \
       --image gcr.io/TU_PROYECTO_GCP/middleware:latest \
       --platform managed \
       --region us-central1 \
       --allow-unauthenticated \
       --set-env-vars="AGENT_URL=https://agente-ai-xyz.a.run.app,DB_URI=tu_conexion,WHATSAPP_TOKEN=token_seguro" \
       --port 8000
   ```

4. Obtendrás un URL (`https://middleware-xyz...run.app`). Debes compartir o inyectar esta URL dentro del `whatsapp-ingress` (como su variable `MIDDLEWARE_URL` o backend de re-dirección) para que hable correctamente con él.
