#!/bin/bash
set -e

echo "Building images and deploying to Minikube..."

# Evaluate Minikube Docker env
eval $(minikube docker-env)

echo "Building human-app..."
docker build -t human-app:latest ./human_app

echo "Building ai-agent..."
docker build -t ai-agent:latest ./ai_agent

echo "Building analytics-engine..."
docker build -t analytics-engine:latest ./analytics_engine

echo "Building dashboard..."
docker build -t dashboard:latest ./dashboard

echo "Deploying OPA policy..."
kubectl create configmap authz-policy --from-file=./k8s/policy.rego -n default --dry-run=client -o yaml | kubectl apply -f -

echo "Deploying Kubernetes manifests..."
kubectl apply -f ./k8s/deployment.yaml

echo "Deployment submitted successfully!"
echo "Check pods status using 'kubectl get pods'."
echo "To view the dashboard, run: minikube service dashboard"
