# Command Reference

Quick reference for all common commands in the StatefulSet demo project.

## Setup Commands

### Build Docker Image

```bash
docker build -t rabbitmq-subscriber:latest .
```

### Load Image into Local Kubernetes

```bash
# For minikube
minikube image load rabbitmq-subscriber:latest

# For kind
kind load docker-image rabbitmq-subscriber:latest
```

### Push to Docker Registry

```bash
docker tag rabbitmq-subscriber:latest your-registry/rabbitmq-subscriber:latest
docker push your-registry/rabbitmq-subscriber:latest
```

## Queue Initialization

### Python Script (Recommended)

```bash
# Create queues
python3 scripts/init-rabbitmq-queues.py \
  --rabbitmq-host rabbitmq.example.com \
  --rabbitmq-port 15672 \
  --username guest \
  --password guest

# Dry-run to preview
python3 scripts/init-rabbitmq-queues.py \
  --rabbitmq-host rabbitmq.example.com \
  --dry-run

# Delete queues
python3 scripts/init-rabbitmq-queues.py \
  --delete \
  --rabbitmq-host rabbitmq.example.com
```

### Bash Script

```bash
# Create queues
scripts/init-rabbitmq-queues.sh \
  --host rabbitmq.example.com \
  --port 15672 \
  --username guest \
  --password guest

# Dry-run
scripts/init-rabbitmq-queues.sh \
  --host rabbitmq.example.com \
  --dry-run

# Delete queues
scripts/init-rabbitmq-queues.sh \
  --delete \
  --host rabbitmq.example.com
```

## Helm Deployment

### Install Release

```bash
# Basic installation
helm install my-subscriber helm/statefulset-demo \
  --namespace rabbitmq-demo \
  --create-namespace

# With custom values file
helm install my-subscriber helm/statefulset-demo \
  --namespace rabbitmq-demo \
  --create-namespace \
  -f helm/statefulset-demo/values-external-same-network.yaml

# With inline values
helm install my-subscriber helm/statefulset-demo \
  --set rabbitmq.host=your-host \
  --set statefulset.replicas=5 \
  --namespace rabbitmq-demo \
  --create-namespace
```

### Upgrade Release

```bash
# Basic upgrade
helm upgrade my-subscriber helm/statefulset-demo \
  --namespace rabbitmq-demo

# Update specific values
helm upgrade my-subscriber helm/statefulset-demo \
  --set statefulset.replicas=5 \
  --namespace rabbitmq-demo

# Rollback to previous version
helm rollback my-subscriber 1 --namespace rabbitmq-demo
```

### Uninstall Release

```bash
helm uninstall my-subscriber --namespace rabbitmq-demo
```

### List Releases

```bash
helm list --namespace rabbitmq-demo
helm list --all-namespaces
```

### Get Values

```bash
helm get values my-subscriber --namespace rabbitmq-demo
helm get all my-subscriber --namespace rabbitmq-demo
```

### Lint Chart

```bash
helm lint helm/statefulset-demo
```

## Kubernetes Deployment

### Apply Manifests

```bash
# Deploy RabbitMQ
kubectl apply -f k8s/rabbitmq.yaml

# Deploy StatefulSet
kubectl apply -f k8s/subscriber-statefulset.yaml

# Deploy both
kubectl apply -f k8s/
```

### Delete Manifests

```bash
kubectl delete -f k8s/
kubectl delete namespace rabbitmq-demo
```

## Pod Management

### List Pods

```bash
# All pods in namespace
kubectl get pods -n rabbitmq-demo

# Watch pods
kubectl get pods -n rabbitmq-demo -w

# With more details
kubectl get pods -n rabbitmq-demo -o wide

# As YAML
kubectl get pods -n rabbitmq-demo -o yaml
```

### Describe Pod

```bash
kubectl describe pod rabbitmq-subscriber-0 -n rabbitmq-demo
```

### View Logs

```bash
# View logs from pod
kubectl logs rabbitmq-subscriber-0 -n rabbitmq-demo

# Follow logs (tail -f)
kubectl logs -f rabbitmq-subscriber-0 -n rabbitmq-demo

# Last 50 lines
kubectl logs --tail=50 rabbitmq-subscriber-0 -n rabbitmq-demo

# Previous pod logs (if pod crashed)
kubectl logs --previous rabbitmq-subscriber-0 -n rabbitmq-demo

# From all pods in StatefulSet
kubectl logs -f statefulset/rabbitmq-subscriber -n rabbitmq-demo
```

### Execute Commands in Pod

```bash
# Interactive shell
kubectl exec -it rabbitmq-subscriber-0 -n rabbitmq-demo -- /bin/sh

# Run single command
kubectl exec rabbitmq-subscriber-0 -n rabbitmq-demo -- ps aux

# With multiple lines
kubectl exec -it rabbitmq-subscriber-0 -n rabbitmq-demo -- python3 << 'EOF'
import os
print("Pod name:", os.environ.get('HOSTNAME'))
EOF
```

### Port Forward

```bash
# RabbitMQ Management UI
kubectl port-forward -n rabbitmq-demo svc/rabbitmq 15672:15672

# Direct to pod
kubectl port-forward -n rabbitmq-demo pod/rabbitmq-subscriber-0 5672:5672
```

### Delete Pod

```bash
kubectl delete pod rabbitmq-subscriber-0 -n rabbitmq-demo
```

## StatefulSet Management

### List StatefulSets

```bash
kubectl get statefulset -n rabbitmq-demo
```

### Describe StatefulSet

```bash
kubectl describe statefulset rabbitmq-subscriber -n rabbitmq-demo
```

### Scale StatefulSet

```bash
# Scale to 5 replicas
kubectl scale statefulset rabbitmq-subscriber --replicas=5 -n rabbitmq-demo

# With Helm
helm upgrade my-subscriber helm/statefulset-demo \
  --set statefulset.replicas=5 \
  --namespace rabbitmq-demo
```

### Delete StatefulSet

```bash
# Delete StatefulSet only (pods remain)
kubectl delete statefulset rabbitmq-subscriber -n rabbitmq-demo

# Delete StatefulSet and pods
kubectl delete statefulset rabbitmq-subscriber -n rabbitmq-demo --cascade=foreground
```

## Service Management

### List Services

```bash
kubectl get svc -n rabbitmq-demo
```

### Describe Service

```bash
kubectl describe svc rabbitmq-subscriber -n rabbitmq-demo
```

### Test Service Connectivity

```bash
# From within cluster
kubectl run -it --rm debug --image=busybox \
  --restart=Never -n rabbitmq-demo -- \
  nc -zv rabbitmq.rabbitmq-demo.svc.cluster.local 5672

# DNS resolution
kubectl run -it --rm debug --image=busybox \
  --restart=Never -n rabbitmq-demo -- \
  nslookup rabbitmq-subscriber.rabbitmq-demo
```

## RabbitMQ Management

### Check RabbitMQ API (from outside cluster)

```bash
# List queues
curl -u guest:guest http://rabbitmq.example.com:15672/api/queues

# Get specific queue info
curl -u guest:guest http://rabbitmq.example.com:15672/api/queues/%2f/rabbitmq-subscriber-0

# List consumers
curl -u guest:guest http://rabbitmq.example.com:15672/api/consumers

# Check overview
curl -u guest:guest http://rabbitmq.example.com:15672/api/overview | jq
```

### RabbitMQ Management UI

```bash
# Access via port-forward
kubectl port-forward -n rabbitmq-demo svc/rabbitmq 15672:15672
open http://localhost:15672
# Login: guest / guest

# Direct access (if accessible)
open http://rabbitmq.example.com:15672
```

## Testing

### Send Test Message

```bash
python3 publisher.py rabbitmq-subscriber-0 "Test message"
python3 publisher.py rabbitmq-subscriber-1 "Message for pod 1"
```

### Check Message in Queue

```bash
curl -u guest:guest http://rabbitmq.example.com:15672/api/queues/%2f/rabbitmq-subscriber-0 | jq '.messages'
```

## Debugging

### Check Event Logs

```bash
kubectl describe node
kubectl get events -n rabbitmq-demo
kubectl get events -n rabbitmq-demo --sort-by='.lastTimestamp'
```

### Check Pod Readiness

```bash
kubectl wait --for=condition=ready pod \
  -l app=rabbitmq-subscriber \
  -n rabbitmq-demo \
  --timeout=300s
```

### Debug Deployment

```bash
# Get detailed info
kubectl get statefulset rabbitmq-subscriber \
  -n rabbitmq-demo -o yaml

# Get pod template
kubectl get statefulset rabbitmq-subscriber \
  -n rabbitmq-demo -o jsonpath='{.spec.template}'

# Check resources
kubectl top pods -n rabbitmq-demo
```

### Verify Connectivity

```bash
# Test from pod
kubectl exec -it rabbitmq-subscriber-0 -n rabbitmq-demo -- python3 << 'EOF'
import socket
host = 'rabbitmq.rabbitmq-demo.svc.cluster.local'
port = 5672
sock = socket.socket()
result = sock.connect_ex((host, port))
print(f"Connection to {host}:{port}: {'OK' if result == 0 else 'FAILED'}")
EOF
```

## Namespace Management

### Create Namespace

```bash
kubectl create namespace rabbitmq-demo
```

### List Namespaces

```bash
kubectl get namespaces
```

### Delete Namespace

```bash
kubectl delete namespace rabbitmq-demo
```

### Set Default Namespace

```bash
kubectl config set-context --current --namespace=rabbitmq-demo
```

## Docker Compose

### Start Services

```bash
docker-compose up -d
```

### View Logs

```bash
docker-compose logs -f subscriber-0
docker-compose logs -f rabbitmq
```

### Stop Services

```bash
docker-compose down
```

### Remove Everything

```bash
docker-compose down -v
```

## Local Development

### Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Run Subscriber Locally

```bash
HOSTNAME=local-0 RABBITMQ_HOST=localhost python3 subscriber.py
```

### Run Publisher Locally

```bash
python3 publisher.py local-0 "Test message"
```

## Cleanup Commands

### Remove Helm Release

```bash
helm uninstall my-subscriber -n rabbitmq-demo
```

### Delete Namespace

```bash
kubectl delete namespace rabbitmq-demo
```

### Delete Queues from RabbitMQ

```bash
python3 scripts/init-rabbitmq-queues.py \
  --delete \
  --rabbitmq-host rabbitmq.example.com
```

### Clean Docker

```bash
# Remove image
docker rmi rabbitmq-subscriber:latest

# Clean up containers and volumes
docker system prune -a --volumes
```

### Complete Cleanup

```bash
# Delete everything from Kubernetes
kubectl delete namespace rabbitmq-demo

# Delete from RabbitMQ
python3 scripts/init-rabbitmq-queues.py \
  --delete \
  --rabbitmq-host your-host

# Clean Docker
docker rmi rabbitmq-subscriber:latest
docker system prune -a --volumes
```

## Useful Aliases

Add to your `.bashrc` or `.zshrc`:

```bash
# Kubernetes shortcuts
alias k=kubectl
alias kn='kubectl config set-context --current --namespace='
alias kgp='kubectl get pods -n rabbitmq-demo'
alias kl='kubectl logs -f'
alias kd='kubectl describe'

# Project specific
alias build-image='docker build -t rabbitmq-subscriber:latest .'
alias init-queues='python3 scripts/init-rabbitmq-queues.py'
alias deploy='helm install my-subscriber helm/statefulset-demo --namespace rabbitmq-demo --create-namespace'
```

## Common Workflows

### Complete Setup from Scratch

```bash
# 1. Build image
docker build -t rabbitmq-subscriber:latest .

# 2. Load into cluster
minikube image load rabbitmq-subscriber:latest

# 3. Create queues
python3 scripts/init-rabbitmq-queues.py --rabbitmq-host 192.168.1.100

# 4. Deploy
helm install my-subscriber helm/statefulset-demo \
  --namespace rabbitmq-demo \
  --create-namespace

# 5. Verify
kubectl get pods -n rabbitmq-demo -w
```

### Scale Deployment

```bash
# 1. Update replicas
helm upgrade my-subscriber helm/statefulset-demo \
  --set statefulset.replicas=5 \
  --namespace rabbitmq-demo

# 2. Create new queues
python3 scripts/init-rabbitmq-queues.py \
  --rabbitmq-host your-host

# 3. Verify
kubectl get pods -n rabbitmq-demo
```

### Update Configuration

```bash
# 1. Edit values
vim helm/statefulset-demo/values.yaml

# 2. Upgrade release
helm upgrade my-subscriber helm/statefulset-demo \
  --namespace rabbitmq-demo

# 3. Verify
kubectl rollout status statefulset/rabbitmq-subscriber -n rabbitmq-demo
```

### Monitor Deployment

```bash
# Terminal 1: Watch pods
kubectl get pods -n rabbitmq-demo -w

# Terminal 2: Follow logs
kubectl logs -f statefulset/rabbitmq-subscriber -n rabbitmq-demo

# Terminal 3: Monitor RabbitMQ
watch -n 2 'curl -s -u guest:guest http://your-host:15672/api/queues | jq ".[] | {name, messages, consumers}"'
```

---

**Tip**: Copy any command and adapt it for your environment (change hostnames, namespaces, etc.)
