# WhatsApp Ingress (Webhook de Meta)

Este componente se encarga específicamente de ser la "cara visible" (el Gateway/Webhook oficial) ante la **WhatsApp Business API de Meta**. Todo mensaje o notificación de estado (entregado, leído, fallido) pasa primero por aquí.

## Recepción y Envío (Paso a Paso)

1. **Validación del Challenge**: Cuando se asocia tu número telefónico a la app de Meta y se configura el webhook, WhatsApp Ingress procesa y valida por seguridad el token del challenge que Meta dispara como medida antiphishing (`GET`, `hub.challenge`).
2. **Recepción de Webhook POST**: Todo mensaje (texto de usuario o audio) es enviado por WhatsApp mediante un Request Body extenso en formato JSON.
3. **Parseo y Limpieza**: Extrae información vital del mensaje nativo: quién llama (número `from`), a qué hora (`timestamp`), qué envió (cuerpo de texto, ID de audio o multimedia) y rechaza/falla de forma silenciosa el eco de mensajes propios (evitar loops).
4. **Envío al Middleware**: Con este dict/json ordenado y validado, dispara un `POST` HTTP al componente **Middleware**. En arquitecturas seguidas se prefiere comunicación rápida entre ambos o un bus de mensajería (PubSub).
5. **Reporte (ACK)**: Da un código `200` y `OK` instantáneo de respuesta al servidor de WhatsApp para que la plataforma de Meta sepa que tu red local está sana y reciba sin problemas el siguiente paquete de mensajes.

## Estructura de Componentes

- **`app/main.py`**: Servidor FastAPI que implementa los endpoints `/webhook` (GET para verificación y POST para recepción). Incluye lógica de verificación de firma HMAC.
- **`app/services/meta_service.py`**: Cliente para enviar mensajes de vuelta a través de la API de WhatsApp Graph.
- **`app/services/middleware_client.py`**: Cliente para reenviar los mensajes normalizados al servicio `middleware`.
- **`app/core/config.py`**: Gestión de configuraciones y variables de entorno mediante Pydantic Settings.

## Despliegue en GCP Cloud Run

El despliegue en un modelo *Serverless* provee seguridad. Cloud Run genera un SSL (HTTPS) vital, ya que Facebook/Meta prohíbe el tráfico de Webhooks por canales lentos o por vías sin cifrado (HTTP puro).

1. **Construir el Contenedor (Docker)**
   Empaqueta los requerimientos, la validación de Pydantic y un servidor rápido tipo FastAPI/Sanic.
   ```bash
   gcloud auth configure-docker
   docker build -t gcr.io/TU_PROYECTO_GCP/whatsapp-ingress:latest .
   ```

2. **Subida al Registro de Contenedores**
   ```bash
   docker push gcr.io/TU_PROYECTO_GCP/whatsapp-ingress:latest
   ```

3. **Despliegue a Cloud Run**
   Habilita una red pública con la URL del Middleware previamente creada y el Token de verificación de Meta Ingress.
   ```bash
   gcloud run deploy meta-webhook \
       --image gcr.io/TU_PROYECTO_GCP/whatsapp-ingress:latest \
       --platform managed \
       --region us-central1 \
       --allow-unauthenticated \
       --set-env-vars="MIDDLEWARE_URL=https://middleware-xyz...run.app,VERIFY_TOKEN=tu_token_ingresado_en_facebook" \
       --port 8080
   ```

4. **Configuración Final en el Dashboard de Meta for Developers**:
   - Copiar el `URL de Servicio` devuelto por el paso anterior (`https://meta-webhook...run.app/webhook`).
   - Editar la App de Meta For Developers 👉 WhatsApp 👉 Configuración 👉 URL de devolución de llamada.
   - Guardar y confirmar el `VERIFY_TOKEN` (Variable en el código de Ingress).
