#!/bin/bash

# deploy DockerHub image to GCP and get the public URL
# INFERENCE_PROVIDER=vertex to get critique from Gemini on Vertex AI

set -euo pipefail
set -a; source .env; set +a
PROJECT=$(gcloud config get-value project)

IMAGE="docker.io/${DOCKERHUB_USER}/photo-critic:${TAG:-v1}"
SERVICE="photo-critic"
REGION="us-central1"

# turn on required GCP services
gcloud services enable run.googleapis.com aiplatform.googleapis.com

gcloud run deploy "$SERVICE" \
  --image "$IMAGE" \
  --region "$REGION" \
  --allow-unauthenticated \
  --port 7860 \
  --cpu 1 --memory 1Gi \
  --min-instances 0 --max-instances 1 \
  --set-env-vars "HF_TOKEN=$HF_TOKEN,INFERENCE_PROVIDER=vertex,GOOGLE_CLOUD_PROJECT=$PROJECT"

echo "Public URL: $(gcloud run services describe "$SERVICE" --region "$REGION" --format 'value(status.url)')"