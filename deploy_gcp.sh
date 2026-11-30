#!/bin/bash

# deploy DockerHub image to GCP and get the public URL

set -euo pipefail
set -a; source .env; set +a

IMAGE="docker.io/${DOCKERHUB_USER}/photo-critic:${TAG:-v1}"
SERVICE="photo-critic"
REGION="us-central1"

gcloud run deploy "$SERVICE" \
  --image "$IMAGE" \
  --region "$REGION" \
  --allow-unauthenticated \
  --port 7860 \
  --cpu 1 --memory 1Gi \
  --min-instances 0 --max-instances 1 \
  --set-env-vars "HF_TOKEN=$HF_TOKEN"

echo "Public URL: $(gcloud run services describe "$SERVICE" --region "$REGION" --format 'value(status.url)')"