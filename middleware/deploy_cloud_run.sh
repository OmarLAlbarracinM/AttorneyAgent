#!/bin/bash
set -e

# ──────────────────────────────────────────────────────────────
# Deploy Middleware Orchestrator to Cloud Run
# ──────────────────────────────────────────────────────────────

PROJECT_ID="${GOOGLE_CLOUD_PROJECT}"
LOCATION="${GOOGLE_CLOUD_LOCATION:-us-central1}"
SERVICE_NAME="middleware-orchestrator"
AGENT_SERVICE_URL="${AGENT_SERVICE_URL}"

if [ -z "$PROJECT_ID" ] || [ -z "$AGENT_SERVICE_URL" ]; then
  echo "❌ Error: GOOGLE_CLOUD_PROJECT y AGENT_SERVICE_URL deben estar definidos."
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "══════════════════════════════════════════════════════════"
echo "  Desplegando Middleware Orchestrator a Cloud Run"
echo "══════════════════════════════════════════════════════════"
echo "  Proyecto:          $PROJECT_ID"
echo "  Región:            $LOCATION"
echo "  Agent Service URL: $AGENT_SERVICE_URL"
echo "══════════════════════════════════════════════════════════"

gcloud run deploy "$SERVICE_NAME" \
  --source "$SCRIPT_DIR" \
  --platform managed \
  --region "$LOCATION" \
  --allow-unauthenticated \
  --set-env-vars "GCP_PROJECT=$PROJECT_ID,AGENT_SERVICE_URL=$AGENT_SERVICE_URL" \
  --port 8080 \
  --quiet

echo ""
echo "✅ Middleware desplegado exitosamente."
