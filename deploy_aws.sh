#!/bin/bash

# deploy DockerHub image to AWS and get the public URL

set -euo pipefail
set -a; source .env; set +a

IMAGE="docker.io/$DOCKERHUB_USER/photo-critic:${TAG:-v1}"
SERVICE="photo-critic"
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)

# set 2 roles
# one to allow the ECS task to pull the image from ECR
# and the other lets Express Mode build the load balancer and net working
if ! aws iam get-role --role-name ecsTaskExecutionRole >/dev/null 2>&1; then
  aws iam create-role --role-name ecsTaskExecutionRole --output text --query Role.Arn \
    --assume-role-policy-document '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"ecs-tasks.amazonaws.com"},"Action":"sts:AssumeRole"}]}'
  aws iam attach-role-policy --role-name ecsTaskExecutionRole \
    --policy-arn arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy
fi
if ! aws iam get-role --role-name ecsInfrastructureRoleForExpressServices >/dev/null 2>&1; then
  aws iam create-role --role-name ecsInfrastructureRoleForExpressServices --output text --query Role.Arn \
    --assume-role-policy-document '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"ecs.amazonaws.com"},"Action":"sts:AssumeRole"}]}'
  aws iam attach-role-policy --role-name ecsInfrastructureRoleForExpressServices \
    --policy-arn arn:aws:iam::aws:policy/service-role/AmazonECSInfrastructureRoleforExpressGatewayServices
  echo "Waiting a minute for the new roles to take effect..."; sleep 60
fi

SERVICE_ARN=$(aws ecs create-express-gateway-service \
  --service-name "$SERVICE" \
  --execution-role-arn "arn:aws:iam::$ACCOUNT:role/ecsTaskExecutionRole" \
  --infrastructure-role-arn "arn:aws:iam::$ACCOUNT:role/ecsInfrastructureRoleForExpressServices" \
  --primary-container "{\"image\":\"$IMAGE\",\"containerPort\":7860,\"environment\":[{\"name\":\"HF_TOKEN\",\"value\":\"$HF_TOKEN\"}]}" \
  --cpu 512 --memory 1024 \
  --health-check-path / \
  --scaling-target '{"minTaskCount":1,"maxTaskCount":1}' \
  --query service.serviceArn --output text)
echo "Service: $SERVICE_ARN"


URL=$(aws ecs describe-express-gateway-service --service-arn "$SERVICE_ARN" \
  --query 'service.activeConfigurations[0].ingressPaths[0].endpoint' --output text)
case "$URL" in http*) ;; *) URL="https://$URL" ;; esac
echo "Waiting for $URL to answer (usually 5-10 minutes)..."
until curl -fs -o /dev/null "$URL"; do sleep 20; printf "."; done
echo

echo "Public URL: $URL"