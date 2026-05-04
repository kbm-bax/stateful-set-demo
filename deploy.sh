#!/bin/bash

# Helper script for building and deploying the StatefulSet demo

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IMAGE_NAME="rabbitmq-subscriber:latest"
NAMESPACE="rabbitmq-demo"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

usage() {
    cat << EOF
Usage: $0 {build|load|deploy|logs|cleanup|test}

Commands:
  build       Build the Docker image
  load        Load image into local Kubernetes cluster (minikube/kind)
  deploy      Deploy RabbitMQ and StatefulSet to the cluster
  logs        Show logs from subscriber pods
  cleanup     Remove all resources from the cluster
  test        Send a test message to subscriber-0
  status      Show the status of pods and services

EOF
    exit 1
}

cmd_build() {
    print_info "Building Docker image: $IMAGE_NAME"
    docker build -t "$IMAGE_NAME" "$SCRIPT_DIR"
    print_info "Image built successfully!"
}

cmd_load() {
    print_info "Detecting Kubernetes environment..."
    
    if command -v minikube &> /dev/null && minikube status &> /dev/null; then
        print_info "Loading image into minikube..."
        minikube image load "$IMAGE_NAME"
        print_info "Image loaded into minikube!"
    elif command -v kind &> /dev/null; then
        print_info "Loading image into kind cluster..."
        kind load docker-image "$IMAGE_NAME"
        print_info "Image loaded into kind!"
    else
        print_error "Could not detect minikube or kind. Please load the image manually or push to a registry."
        exit 1
    fi
}

cmd_deploy() {
    print_info "Deploying RabbitMQ and StatefulSet..."
    
    # Deploy RabbitMQ
    print_info "Creating namespace and RabbitMQ deployment..."
    kubectl apply -f "$SCRIPT_DIR/k8s/rabbitmq.yaml"
    
    # Wait for RabbitMQ to be ready
    print_info "Waiting for RabbitMQ to be ready..."
    kubectl wait --for=condition=ready pod -l app=rabbitmq -n "$NAMESPACE" --timeout=300s
    
    # Deploy StatefulSet
    print_info "Creating StatefulSet..."
    kubectl apply -f "$SCRIPT_DIR/k8s/subscriber-statefulset.yaml"
    
    # Wait for StatefulSet to be ready
    print_info "Waiting for subscribers to be ready..."
    kubectl wait --for=condition=ready pod -l app=subscriber -n "$NAMESPACE" --timeout=300s
    
    print_info "Deployment complete!"
    cmd_status
}

cmd_logs() {
    SUBSCRIBER_NAME="${1:-subscriber-0}"
    print_info "Showing logs from $SUBSCRIBER_NAME..."
    kubectl logs -f "$SUBSCRIBER_NAME" -n "$NAMESPACE"
}

cmd_status() {
    print_info "Pods in namespace '$NAMESPACE':"
    kubectl get pods -n "$NAMESPACE" -o wide
    echo
    print_info "Services in namespace '$NAMESPACE':"
    kubectl get svc -n "$NAMESPACE"
    echo
    print_info "StatefulSet status:"
    kubectl get statefulset -n "$NAMESPACE"
}

cmd_test() {
    print_info "Sending test message to subscriber-0..."
    kubectl exec -it subscriber-0 -n "$NAMESPACE" -- python3 << 'EOF'
import pika
import os

try:
    credentials = pika.PlainCredentials('guest', 'guest')
    connection = pika.BlockingConnection(pika.ConnectionParameters(
        host='rabbitmq.rabbitmq-demo.svc.cluster.local',
        credentials=credentials,
        connection_attempts=3,
        retry_delay=2
    ))
    channel = connection.channel()
    channel.queue_declare(queue='subscriber-0', durable=True)
    message = 'Hello from test script!'
    channel.basic_publish(exchange='', routing_key='subscriber-0', body=message)
    connection.close()
    print(f"✓ Test message sent successfully: '{message}'")
except Exception as e:
    print(f"✗ Failed to send message: {e}")
    exit(1)
EOF
}

cmd_cleanup() {
    print_warn "Removing all resources from namespace '$NAMESPACE'..."
    read -p "Are you sure? (y/N) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        kubectl delete namespace "$NAMESPACE"
        print_info "Cleanup complete!"
    else
        print_info "Cleanup cancelled."
    fi
}

# Main logic
if [ $# -eq 0 ]; then
    usage
fi

case "$1" in
    build)
        cmd_build
        ;;
    load)
        cmd_load
        ;;
    deploy)
        cmd_deploy
        ;;
    logs)
        cmd_logs "${2:-subscriber-0}"
        ;;
    status)
        cmd_status
        ;;
    test)
        cmd_test
        ;;
    cleanup)
        cmd_cleanup
        ;;
    *)
        print_error "Unknown command: $1"
        usage
        ;;
esac
