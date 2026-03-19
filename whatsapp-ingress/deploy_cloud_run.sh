#!/bin/bash

# Configuración
PROJECT_ID=$(gcloud config get-value project)
SERVICE_NAME="whatsapp-ingress"
REGION="us-central1"

echo "🚀 Iniciando despliegue de $SERVICE_NAME en el proyecto $PROJECT_ID..."

# 1. Construir la imagen usando Cloud Build (evita necesitar Docker local)
gcloud builds submit --tag us-central1-docker.pkg.dev/$PROJECT_ID/attorney-agent-repo/$SERVICE_NAME

# 2. Desplegar en Cloud Run
# Las variables se pasan desde el entorno actual. Asegúrate de tenerlas seteadas o usar un archivo .env
gcloud run deploy $SERVICE_NAME \
  --image us-central1-docker.pkg.dev/$PROJECT_ID/attorney-agent-repo/$SERVICE_NAME \
  --region $REGION \
  --platform managed \
  --allow-unauthenticated \
  --set-env-vars "VERIFY_TOKEN=$VERIFY_TOKEN,WHATSAPP_TOKEN=$WHATSAPP_TOKEN,PHONE_NUMBER_ID=$PHONE_NUMBER_ID,SUPPORT_NUMBERS=$SUPPORT_NUMBERS,MIDDLEWARE_URL=$MIDDLEWARE_URL,APP_SECRET=$APP_SECRET"

echo "✅ Despliegue completado!"
