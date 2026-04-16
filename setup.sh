#!/bin/bash
set -e

echo "Starting Aegis-DID Environment Setup..."

# Step 1: Start Minikube
echo "Starting Minikube..."
minikube status || minikube start --cpus=4 --memory=8g

# Step 2: Add Helm Repos
echo "Adding Helm repositories..."
helm repo add jaegertracing https://jaegertracing.github.io/helm-charts
helm repo add opa https://open-policy-agent.github.io/kube-mgmt
helm repo add neo4j https://helm.neo4j.com/enterprise
helm repo update

# Step 3: Start Deploying Core Components
echo "Deploying Jaeger for OpenTelemetry..."
helm upgrade --install jaeger jaegertracing/jaeger \
    --set provisionDataStore.cassandra=false \
    --set allInOne.enabled=true \
    --set storage.type=memory

echo "Deploying Neo4j for StateGraph..."
helm upgrade --install neo4j neo4j/neo4j-standalone \
    --set neo4j.password="password" \
    --set volumes.data.mode=default

echo "Setup script completed successfully! The cluster is ready."
echo "Please wait a few minutes for all pods to be in 'Running' state."
echo "You can check status with: kubectl get pods"
