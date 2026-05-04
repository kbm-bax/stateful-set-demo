# Helm-Based StatefulSet Demo with RabbitMQ

This directory contains a Helm chart for deploying the RabbitMQ subscriber StatefulSet demo to Kubernetes.

## Overview

The Helm chart automatically:
1. Creates a StatefulSet with multiple subscriber pods
2. Connects to an external RabbitMQ broker
3. Runs an initialization job to create queues in RabbitMQ matching the pod names
4. Each pod subscribes to its corresponding queue

## Quick Start

### Prerequisites

- Kubernetes cluster (1.20+)
- Helm 3+
- RabbitMQ broker running and accessible from the cluster
- Docker image built: `rabbitmq-subscriber:latest`

### 1. Build the Docker Image

```bash
cd ..
docker build -t rabbitmq-subscriber:latest .
```

If using a local Kubernetes cluster:

```bash
# For minikube
minikube image load rabbitmq-subscriber:latest

# For kind
kind load docker-image rabbitmq-subscriber:latest
```

### 2. Configure Helm Values

Edit `values.yaml` to point to your RabbitMQ broker:

```yaml
rabbitmq:
  host: your-rabbitmq-host.example.com
  port: 5672
  username: guest
  password: guest
  managementHost: your-rabbitmq-host.example.com
  managementPort: 15672

statefulset:
  replicas: 3  # Number of subscriber pods
```

### 3. Initialize RabbitMQ Queues

Before deploying, create the queues in RabbitMQ:

```bash
# Using Python script directly
python3 ../scripts/init-rabbitmq-queues.py \
  --rabbitmq-host your-rabbitmq-host.example.com \
  --rabbitmq-port 15672 \
  --username guest \
  --password guest

# Or using bash script
../scripts/init-rabbitmq-queues.sh \
  --host your-rabbitmq-host.example.com \
  --port 15672 \
  --username guest \
  --password guest
```

### 4. Deploy with Helm

```bash
# Install the chart
helm install my-subscriber . \
  --namespace rabbitmq-demo \
  --create-namespace

# Or deploy specific values file
helm install my-subscriber . \
  --namespace rabbitmq-demo \
  --create-namespace \
  -f values-external-rabbitmq.yaml
```

### 5. Verify Deployment

```bash
# Check pods
kubectl get pods -n rabbitmq-demo

# Check StatefulSet
kubectl get statefulset -n rabbitmq-demo

# View logs
kubectl logs -f rabbitmq-subscriber-0 -n rabbitmq-demo
```

## Configuration

### Key Configuration Files

- `Chart.yaml` - Chart metadata
- `values.yaml` - Default configuration values
- `templates/statefulset.yaml` - StatefulSet definition
- `templates/service.yaml` - Headless service
- `templates/secret.yaml` - RabbitMQ credentials
- `templates/init-job.yaml` - Queue initialization job (optional)

### Important Values

| Key | Description | Default |
|-----|-------------|---------|
| `statefulset.name` | Name of the StatefulSet | `rabbitmq-subscriber` |
| `statefulset.replicas` | Number of pods to create | `3` |
| `image.repository` | Docker image repository | `rabbitmq-subscriber` |
| `image.tag` | Docker image tag | `latest` |
| `rabbitmq.host` | RabbitMQ broker hostname | `rabbitmq.default.svc.cluster.local` |
| `rabbitmq.port` | RabbitMQ AMQP port | `5672` |
| `rabbitmq.managementHost` | RabbitMQ management API hostname | `rabbitmq.default.svc.cluster.local` |
| `rabbitmq.managementPort` | RabbitMQ management API port | `15672` |
| `rabbitmq.username` | RabbitMQ username | `guest` |
| `rabbitmq.password` | RabbitMQ password | `guest` |

## Example Scenarios

### Local Kubernetes with Local RabbitMQ

```bash
# values-local.yaml
rabbitmq:
  host: rabbitmq.default.svc.cluster.local
  managementHost: rabbitmq.default.svc.cluster.local

helm install my-subscriber . \
  --namespace rabbitmq-demo \
  --create-namespace \
  -f values-local.yaml
```

### External RabbitMQ on Same Network

```bash
# values-external-same-network.yaml
rabbitmq:
  host: rabbitmq.internal.company.com
  managementHost: rabbitmq.internal.company.com

helm install my-subscriber . \
  --namespace rabbitmq-demo \
  --create-namespace \
  -f values-external-same-network.yaml
```

### Production Deployment

```bash
# values-production.yaml
statefulset:
  replicas: 5

image:
  repository: my-registry.example.com/rabbitmq-subscriber
  tag: v1.0.0
  pullPolicy: IfNotPresent

rabbitmq:
  host: rabbitmq-prod.company.com
  port: 5672
  username: prod-user
  password: <secure-password>
  managementHost: rabbitmq-prod-mgmt.company.com
  managementPort: 15672

resources:
  requests:
    memory: "256Mi"
    cpu: "200m"
  limits:
    memory: "512Mi"
    cpu: "500m"

helm install statefulset-demo . \
  --namespace production \
  --create-namespace \
  -f values-production.yaml
```

## Queue Initialization

### Automatic Initialization with Helm Job

The chart includes an optional initialization job that automatically creates queues:

```bash
helm install my-subscriber . \
  --set "initJob.enabled=true"
```

This runs a Kubernetes Job that:
1. Loads `values.yaml` 
2. Reads the StatefulSet replica count
3. Creates queues named `{statefulset-name}-0` through `{statefulset-name}-{replicas-1}`

### Manual Queue Creation

Create queues before deployment:

```bash
# Using Python script
python3 ../scripts/init-rabbitmq-queues.py \
  --rabbitmq-host rabbitmq.example.com \
  --rabbitmq-port 15672 \
  --username guest \
  --password guest \
  --dry-run false

# Or using Bash script
../scripts/init-rabbitmq-queues.sh \
  --host rabbitmq.example.com \
  --port 15672 \
  --dry-run false
```

### Queue Naming Convention

Queues are created with names following the StatefulSet pod naming convention:

- StatefulSet name: `rabbitmq-subscriber`
- Replicas: 3
- Queue names created: `rabbitmq-subscriber-0`, `rabbitmq-subscriber-1`, `rabbitmq-subscriber-2`

Each pod automatically subscribes to the queue matching its pod name.

## Testing

### View Logs

```bash
# View logs from a specific pod
kubectl logs -f rabbitmq-subscriber-0 -n rabbitmq-demo

# View logs from all pods in the StatefulSet
kubectl logs -f statefulset/rabbitmq-subscriber -n rabbitmq-demo
```

### Send Test Message

```bash
# Port-forward to RabbitMQ management UI
kubectl port-forward -n rabbitmq-demo svc/rabbitmq 15672:15672

# Open http://localhost:15672 (guest/guest)
# Or use the publisher script:

python3 ../publisher.py rabbitmq-subscriber-0 "Test message"
```

### Verify Queue Connections

Access the RabbitMQ management UI to see:
- Created queues
- Connected consumers
- Message counts
- Queue statistics

## Scaling

To add more subscribers, modify the replicas:

```bash
# Method 1: Update and reinstall
sed -i 's/replicas: 3/replicas: 5/' values.yaml
helm upgrade my-subscriber . \
  --namespace rabbitmq-demo

# Method 2: Direct helm upgrade
helm upgrade my-subscriber . \
  --set statefulset.replicas=5 \
  --namespace rabbitmq-demo
```

**Important**: Remember to create the additional queues in RabbitMQ:

```bash
python3 ../scripts/init-rabbitmq-queues.py \
  --rabbitmq-host rabbitmq.example.com
```

## Troubleshooting

### Pods not starting

Check pod logs:
```bash
kubectl describe pod rabbitmq-subscriber-0 -n rabbitmq-demo
kubectl logs rabbitmq-subscriber-0 -n rabbitmq-demo
```

### Connection refused

Verify RabbitMQ is accessible:
```bash
kubectl run -it --rm debug \
  --image=busybox \
  --restart=Never \
  -n rabbitmq-demo \
  -- nc -zv rabbitmq.default.svc.cluster.local 5672
```

### Queues not found

Initialize queues manually:
```bash
python3 ../scripts/init-rabbitmq-queues.py \
  --rabbitmq-host your-rabbitmq-host \
  --password your-password
```

## Cleanup

```bash
# Delete the release
helm uninstall my-subscriber -n rabbitmq-demo

# Delete the namespace
kubectl delete namespace rabbitmq-demo

# Delete queues from RabbitMQ
python3 ../scripts/init-rabbitmq-queues.py \
  --delete \
  --rabbitmq-host your-rabbitmq-host
```

## Advanced Usage

### Custom RabbitMQ Virtual Host

```yaml
# values.yaml
rabbitmq:
  vhost: /myapp
  host: rabbitmq.example.com
```

### Image Pull Secrets

```yaml
# For private Docker registries
imagePullSecrets:
  - name: docker-registry-secret
```

### Pod Affinity and Node Selection

```yaml
# values.yaml
pod:
  affinity:
    podAntiAffinity:
      preferredDuringSchedulingIgnoredDuringExecution:
      - weight: 100
        podAffinityTerm:
          labelSelector:
            matchExpressions:
            - key: app
              operator: In
              values:
              - rabbitmq-subscriber
          topologyKey: kubernetes.io/hostname
  nodeSelector:
    disktype: ssd
```

## Support and Contributing

For issues or contributions, please refer to the main project repository.
