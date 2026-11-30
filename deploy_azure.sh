#!/bin/bash

# deploy DockerHub image to Azure and get the public URL

set -euo pipefail
set -a; source .env; set +a
IMAGE="docker.io/$DOCKERHUB_USER/photo-critic:${TAG:-v1}"
GROUP="photo-critic-rg"
ENVIRONMENT="photo-critic-env"
APP="photo-critic"
LOCATION="${AZURE_LOCATION:-eastus}"

if az containerapp show --name "$APP" --resource-group "$GROUP" --output none 2>/dev/null; then
  az containerapp update --name "$APP" --resource-group "$GROUP" --image "$IMAGE" --output none
else
  az group create --name "$GROUP" --location "$LOCATION" --output none
  az containerapp env create --name "$ENVIRONMENT" --resource-group "$GROUP" --location "$LOCATION" --output none
  az containerapp create \
    --name "$APP" --resource-group "$GROUP" --environment "$ENVIRONMENT" \
    --image "$IMAGE" \
    --ingress external --target-port 7860 \
    --cpu 0.5 --memory 1.0Gi \
    --min-replicas 0 --max-replicas 1 \
    --secrets "hf-token=$HF_TOKEN" \
    --env-vars "HF_TOKEN=secretref:hf-token" \
    --output none
fi

echo "Public URL: https://$(az containerapp show --name "$APP" --resource-group "$GROUP" --query properties.configuration.ingress.fqdn --output tsv)"