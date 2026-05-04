# Quick Start: External RabbitMQ Server

This guide walks you through deploying the StatefulSet demo to connect to your existing RabbitMQ broker.

## Prerequisites

- Kubernetes cluster running (minikube, kind, kubeadm, etc.)
- RabbitMQ broker running and accessible from the cluster
- Docker installed
- Helm 3+ installed
- kubectl configured to your cluster
- .NET SDK 8.0+ (optional, for building from source)

## Step 1: Build and Load the Docker Image

```bash
# Build the Docker image
docker build -t rabbitmq-subscriber:latest .

# Load into your Kubernetes cluster
# For minikube:
minikube image load rabbitmq-subscriber:latest

# For kind:
kind load docker-image rabbitmq-subscriber:latest

# For other clusters, push to a registry:
docker tag rabbitmq-subscriber:latest your-registry/rabbitmq-subscriber:latest
docker push your-registry/rabbitmq-subscriber:latest
```

## Step 2: Configure Helm Values

Edit `helm/statefulset-demo/values.yaml` to point to your RabbitMQ:

```yaml
namespace: default

statefulset:
  name: rabbitmq-subscriber
  replicas: 3  # Number of subscriber pods

image:
  repository: rabbitmq-subscriber
  tag: latest
  pullPolicy: IfNotPresent

rabbitmq:
  host: YOUR-RABBITMQ-IP-OR-HOSTNAME    # <-- CHANGE THIS
  port: 5672
  username: guest                        # <-- CHANGE IF NEEDED
  password: guest                        # <-- CHANGE IF NEEDED
  managementHost: YOUR-RABBITMQ-IP-OR-HOSTNAME
  managementPort: 15672
```

## Step 3: Initialize RabbitMQ Queues

The script reads the `values.yaml` file to determine:
- The StatefulSet name
- The number of replicas
- RabbitMQ connection details

Then it creates queues matching the pod names.

```bash
# Using Python script (recommended)
python3 scripts/init-rabbitmq-queues.py \
  --rabbitmq-host YOUR-RABBITMQ-IP-OR-HOSTNAME \
  --rabbitmq-port 15672 \
  --username guest \
  --password guest

# Or using Bash script
scripts/init-rabbitmq-queues.sh \
  --host YOUR-RABBITMQ-IP-OR-HOSTNAME \
  --port 15672 \
  --username guest \
  --password guest
```

### Verify Queues Were Created

Check your RabbitMQ management interface:

```bash
# Access via curl
curl -u guest:guest http://YOUR-RABBITMQ-IP:15672/api/queues

# Or open the web UI
http://YOUR-RABBITMQ-IP:15672
# Login with: guest / guest
```

You should see queues named:
- `rabbitmq-subscriber-0`
- `rabbitmq-subscriber-1`
- `rabbitmq-subscriber-2`

## Step 4: Deploy with Helm

```bash
cd helm/statefulset-demo

# Install
helm install my-subscriber . \
  --namespace rabbitmq-demo \
  --create-namespace

# Verify installation
kubectl get all -n rabbitmq-demo
```

## Step 5: Verify Pods Are Running

```bash
# Watch the deployment
kubectl get pods -n rabbitmq-demo -w

# Once all pods are running, check logs
kubectl logs rabbitmq-subscriber-0 -n rabbitmq-demo

# You should see:
# Pod name (queue name): rabbitmq-subscriber-0
# RabbitMQ host: YOUR-RABBITMQ-IP
# ✓ Connected to RabbitMQ
# ✓ Queue 'rabbitmq-subscriber-0' declared/verified
# Started consuming from queue 'rabbitmq-subscriber-0'
# Waiting for messages...
```

## Step 6: Test with Messages

### Method 1: Using the .NET Publisher

```bash
# Send a message to subscriber-0
dotnet run --project Publisher.cs -- rabbitmq-subscriber-0 "Hello from subscriber-0!"

# Or if you want to set custom RabbitMQ connection:
RABBITMQ_HOST=YOUR-RABBITMQ-IP dotnet run --project Publisher.cs -- \
  rabbitmq-subscriber-0 "Hello from subscriber-0!"

# Check the pod logs to see the message was received
kubectl logs rabbitmq-subscriber-0 -n rabbitmq-demo | tail -5
# Should show: Received message: Hello from subscriber-0!
```

### Method 2: Using RabbitMQ Web UI

1. Open: http://YOUR-RABBITMQ-IP:15672
2. Login with: guest / guest
3. Go to "Queues" tab
4. Click on queue `rabbitmq-subscriber-0`
5. Go to "Publish message" section
6. Enter a message and publish
7. Check pod logs to see it received the message

### Method 3: Using kubectl exec

```bash
# Connect to a pod and publish a message
kubectl exec -it rabbitmq-subscriber-0 -n rabbitmq-demo -- \
  dotnet Publisher.dll rabbitmq-subscriber-0 "Test message from exec!"
```

Or build the publisher image and use it as a utility container:

```bash
# Copy publisher to container and run it
kubectl exec -it rabbitmq-subscriber-0 -n rabbitmq-demo -- bash -c \
  'dotnet Publisher.dll rabbitmq-subscriber-0 "Hello from pod!"'
```

## Viewing Logs

```bash
# View logs from a specific pod
kubectl logs -f rabbitmq-subscriber-0 -n rabbitmq-demo

# View logs from all pods
kubectl logs -f statefulset/rabbitmq-subscriber -n rabbitmq-demo

# View last 50 lines
kubectl logs --tail=50 rabbitmq-subscriber-0 -n rabbitmq-demo

# Follow logs in real-time
kubectl logs -f rabbitmq-subscriber-0 -n rabbitmq-demo
```

## Scaling Up

To add more subscribers:

```bash
# Update values.yaml
sed -i 's/replicas: 3/replicas: 5/' helm/statefulset-demo/values.yaml

# Upgrade deployment
helm upgrade my-subscriber helm/statefulset-demo \
  --namespace rabbitmq-demo

# Initialize new queues
python3 scripts/init-rabbitmq-queues.py \
  --rabbitmq-host YOUR-RABBITMQ-IP
```

## Troubleshooting

### Pods stuck in CrashLoopBackOff

```bash
# Check pod status
kubectl describe pod rabbitmq-subscriber-0 -n rabbitmq-demo

# Check logs
kubectl logs rabbitmq-subscriber-0 -n rabbitmq-demo

# Common issues:
# 1. RabbitMQ not accessible - verify host and port
# 2. Queues not created - run init script
# 3. Authentication failed - verify username/password
```

### Connection Refused

```bash
# Test connectivity from a pod
kubectl run -it --rm debug \
  --image=busybox \
  --restart=Never \
  -n rabbitmq-demo \
  -- nc -zv YOUR-RABBITMQ-IP 5672

# If this fails, RabbitMQ is not accessible from the cluster
# Check:
# 1. RabbitMQ is running
# 2. Firewall allows port 5672 from your cluster network
# 3. Host IP is correct (not localhost if external)
```

### Queues Not Found

```bash
# Verify queues exist in RabbitMQ
curl -u guest:guest http://YOUR-RABBITMQ-IP:15672/api/queues | jq '.[] | .name'

# Create them manually
python3 scripts/init-rabbitmq-queues.py \
  --rabbitmq-host YOUR-RABBITMQ-IP \
  --dry-run false
```

### Messages Not Being Consumed

```bash
# Check if subscriber is connected
curl -u guest:guest http://YOUR-RABBITMQ-IP:15672/api/queues | jq '.[] | {name: .name, consumers: .consumers}'

# Should show consumers: 1 for each queue with a connected subscriber

# If no consumers, check pod logs for connection errors
kubectl logs rabbitmq-subscriber-0 -n rabbitmq-demo
```

## Cleanup

```bash
# Delete the Helm release
helm uninstall my-subscriber -n rabbitmq-demo

# Delete the namespace
kubectl delete namespace rabbitmq-demo

# Delete RabbitMQ queues (optional)
python3 scripts/init-rabbitmq-queues.py \
  --delete \
  --rabbitmq-host YOUR-RABBITMQ-IP
```

## Next Steps

- Read the [Helm Chart Documentation](helm/statefulset-demo/README.md) for advanced configurations
- Check [values-production.yaml](helm/statefulset-demo/values-production.yaml) for production settings
- Explore the [queue initialization scripts](scripts/) for more options

## Example: Complete Setup Commands

Here's a complete example assuming RabbitMQ at 192.168.1.100:

```bash
# 1. Build image
docker build -t rabbitmq-subscriber:latest .

# 2. Load into cluster
minikube image load rabbitmq-subscriber:latest

# 3. Update values
sed -i 's/managementHost: .*/managementHost: 192.168.1.100/' \
  helm/statefulset-demo/values.yaml
sed -i 's/host: .*/host: 192.168.1.100/' \
  helm/statefulset-demo/values.yaml

# 4. Create queues
python3 scripts/init-rabbitmq-queues.py \
  --rabbitmq-host 192.168.1.100

# 5. Deploy
helm install my-subscriber helm/statefulset-demo \
  --namespace rabbitmq-demo \
  --create-namespace

# 6. Verify
kubectl get pods -n rabbitmq-demo
kubectl logs -f rabbitmq-subscriber-0 -n rabbitmq-demo

# 7. Test - send a message
dotnet run --project Publisher.cs -- rabbitmq-subscriber-0 "Test message"
```

Good luck! If you encounter any issues, check the logs and troubleshooting section above.
