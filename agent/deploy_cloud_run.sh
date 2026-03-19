#!/bin/bash
set -e

# ──────────────────────────────────────────────────────────────
# Deploy Agent to Cloud Run using ADK CLI
# ──────────────────────────────────────────────────────────────

# Configuración (Se recomienda pasar estas variables por entorno o .env)
GOOGLE_CLOUD_PROJECT="${GOOGLE_CLOUD_PROJECT}"
GOOGLE_CLOUD_LOCATION="${GOOGLE_CLOUD_LOCATION:-us-central1}"
SERVICE_NAME="${SERVICE_NAME:-agent}"

# ID del Vertex AI Agent Engine
AGENT_ENGINE_ID="${AGENT_ENGINE_ID}"

if [ -z "$GOOGLE_CLOUD_PROJECT" ] || [ -z "$AGENT_ENGINE_ID" ]; then
  echo "❌ Error: GOOGLE_CLOUD_PROJECT y AGENT_ENGINE_ID deben estar definidos."
  echo "Puedes definirlos en tu sesión: export GOOGLE_CLOUD_PROJECT=tu-proyecto"
  exit 1
fi

# Ruta al código del agente (relativa al directorio de este script)
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
AGENT_PATH="$SCRIPT_DIR"

echo "══════════════════════════════════════════════════════════"
echo "  Desplegando Agente a Cloud Run"
echo "══════════════════════════════════════════════════════════"
echo "  Proyecto:            $GOOGLE_CLOUD_PROJECT"
echo "  Región:              $GOOGLE_CLOUD_LOCATION"
echo "  Servicio:            $SERVICE_NAME"
echo "  Agent Engine ID:     $AGENT_ENGINE_ID"
echo "  Session Service URI: agentengine://$AGENT_ENGINE_ID"
echo "  Agent Path:          $AGENT_PATH"
echo "══════════════════════════════════════════════════════════"

adk deploy cloud_run \
  --project="$GOOGLE_CLOUD_PROJECT" \
  --region="$GOOGLE_CLOUD_LOCATION" \
  --service_name="$SERVICE_NAME" \
  --session_service_uri="agentengine://$AGENT_ENGINE_ID" \
  "$AGENT_PATH"

echo ""
echo "✅ Agente desplegado exitosamente con sesiones persistentes (Vertex AI Agent Engine)."
