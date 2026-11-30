#!/bin/bash
# build the Photo Critique image for 3 cloud services to run and push it Dockerhub
# run: ./build_and_push.sh

set -euo pipefail
set -a; source .env; set +a
IMAGE="docker.io/${DOCKERHUB_USER}/photo-critic:${TAG:-v1}"

# --provenance=false: one plain image
docker build --platform=linux/amd64 --provenance=false -t "${IMAGE}" .
docker push "${IMAGE}"
echo "Pushed ${IMAGE} to Dockerhub"