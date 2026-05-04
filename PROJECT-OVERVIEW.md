# StatefulSet Demo with RabbitMQ - Project Overview

## What This Project Does

This project demonstrates how to:
1. Create a Kubernetes StatefulSet with multiple pod replicas
2. Automatically assign each pod to subscribe to a RabbitMQ queue with the same name as the pod
3. Initialize RabbitMQ queues matching the pod names
4. Deploy using Helm for production-ready setups

**Key Innovation**: Pod name → Queue name automatic mapping
- Pod `rabbitmq-subscriber-0` automatically subscribes to queue `rabbitmq-subscriber-0`
- Pod `rabbitmq-subscriber-1` automatically subscribes to queue `rabbitmq-subscriber-1`
- And so on...

## Project Structure

```
stateful-set-demo/
├── Program.cs                    # Main .NET subscriber application
├── Publisher.cs                  # .NET test publisher utility
├── RabbitMQSubscriber.csproj     # .NET project file
├── Dockerfile                    # Docker image definition (.NET)
├── docker-compose.yaml           # Local development setup
│
├── k8s/                          # Raw Kubernetes YAML manifests
│   ├── rabbitmq.yaml           # RabbitMQ deployment (for k8s only)
│   └── subscriber-statefulset.yaml # StatefulSet definition
│
├── helm/                         # Production-ready Helm chart
│   └── statefulset-demo/
│       ├── Chart.yaml           # Chart metadata
│       ├── values.yaml          # Default configuration
│       ├── values-external-same-network.yaml
│       ├── values-k8s-cluster.yaml
│       ├── values-production.yaml
│       ├── README.md            # Complete Helm documentation
│       └── templates/           # Kubernetes resource templates
│           ├── statefulset.yaml
│           ├── service.yaml
│           ├── secret.yaml
│           ├── init-job.yaml
│           ├── init-configmap.yaml
│           └── values-configmap.yaml
│
├── scripts/                      # Automation scripts
│   ├── init-rabbitmq-queues.py  # Create RabbitMQ queues (Python)
│   ├── init-rabbitmq-queues.sh  # Create RabbitMQ queues (Bash)
│   └── deploy.sh                # Kubernetes deployment helper
│
├── README.md                     # Main documentation
├── QUICKSTART-EXTERNAL-RABBITMQ.md # Quick start guide
└── PROJECT-OVERVIEW.md          # This file
```

## Deployment Options

### 1. Helm (Recommended for Production)

**Best for**: Production environments, complex configurations, GitOps

```bash
cd helm/statefulset-demo
helm install my-subscriber . --namespace default
```

**Advantages**:
- Templating and environment-specific values
- Easy upgrades and rollbacks
- Built-in configuration management
- Supports multiple deployment scenarios

**See**: [helm/statefulset-demo/README.md](helm/statefulset-demo/README.md)

### 2. Raw Kubernetes YAML

**Best for**: Learning, simple setups, GitOps without Helm

```bash
kubectl apply -f k8s/rabbitmq.yaml
kubectl apply -f k8s/subscriber-statefulset.yaml
```

**Advantages**:
- No template abstraction
- Full control
- Easy to understand

**See**: [k8s/](k8s/)

### 3. Docker Compose

**Best for**: Local development, testing without Kubernetes

```bash
docker-compose up -d
```

**Advantages**:
- Single command setup
- No Kubernetes needed
- Fast iteration

**See**: [docker-compose.yaml](docker-compose.yaml)

## Key Components

### Subscriber Application (Program.cs / RabbitMQSubscriber.csproj)

- Runs in each StatefulSet pod
- .NET 8.0 C# application
- Reads pod name from `HOSTNAME` environment variable
- Uses pod name as the queue name
- Subscribes to that queue
- Processes messages as they arrive
- Includes automatic reconnection and error handling
- Graceful shutdown support

### RabbitMQ Queue Initialization

Two scripts (Python and Bash) that:
- Read the Helm values.yaml to get replica count and StatefulSet name
- Connect to RabbitMQ management API
- Create queues: `{statefulset-name}-0`, `{statefulset-name}-1`, etc.
- Support dry-run mode and deletion

**Usage**:
```bash
# Python
python3 scripts/init-rabbitmq-queues.py --rabbitmq-host my-rabbitmq-host

# Bash
scripts/init-rabbitmq-queues.sh --host my-rabbitmq-host
```

### Helm Chart

Production-ready Helm chart with:
- Configurable StatefulSet name and replicas
- External RabbitMQ broker support
- Secret management for credentials
- Multiple example values files
- Health checks and probes
- Resource limits

**Configuration**:
```yaml
statefulset:
  name: rabbitmq-subscriber
  replicas: 3

rabbitmq:
  host: your-rabbitmq-host
  managementHost: your-rabbitmq-host
  username: guest
  password: guest
```

## Quick Start Scenarios

### Scenario 1: RabbitMQ on Same Server as Kubernetes

```bash
# Update Helm values with your RabbitMQ IP
helm/statefulset-demo/values.yaml

# Initialize queues
python3 scripts/init-rabbitmq-queues.py \
  --rabbitmq-host 192.168.1.100

# Deploy
helm install my-subscriber helm/statefulset-demo
```

### Scenario 2: In-Cluster RabbitMQ (via Helm)

```bash
# Deploy RabbitMQ (if not already present)
helm repo add bitnami https://charts.bitnami.com/bitnami
helm install rabbitmq bitnami/rabbitmq --namespace rabbitmq

# Deploy subscribers
helm install my-subscriber helm/statefulset-demo \
  -f helm/statefulset-demo/values-k8s-cluster.yaml
```

### Scenario 3: Local Development with Docker Compose

```bash
docker-compose up -d
python3 scripts/init-rabbitmq-queues.py --host localhost
```

## How It Works

### Pod-to-Queue Mapping

1. **StatefulSet Creates Pods**: When you scale a StatefulSet with 3 replicas, Kubernetes creates:
   - Pod 0: `rabbitmq-subscriber-0`
   - Pod 1: `rabbitmq-subscriber-1`
   - Pod 2: `rabbitmq-subscriber-2`

2. **Hostname Assignment**: Each pod gets a hostname matching its name

3. **Queue Initialization**: The initialization script creates queues with the same names

4. **Automatic Subscription**: Each pod:
   - Reads its hostname via `HOSTNAME` environment variable
   - Uses that as the queue name
   - Subscribes to that specific queue

### Message Flow

```
RabbitMQ Broker
├── Queue: rabbitmq-subscriber-0
│   └── Consumer: Pod rabbitmq-subscriber-0
├── Queue: rabbitmq-subscriber-1
│   └── Consumer: Pod rabbitmq-subscriber-1
└── Queue: rabbitmq-subscriber-2
    └── Consumer: Pod rabbitmq-subscriber-2
```

## Configuration Options

### StatefulSet Configuration

```yaml
# Number of replicas (pods)
statefulset:
  replicas: 3

# Custom names
statefulset:
  name: my-custom-name  # Creates: my-custom-name-0, my-custom-name-1, etc.
```

### RabbitMQ Connection

```yaml
rabbitmq:
  host: rabbitmq.example.com        # Broker hostname/IP
  port: 5672                        # AMQP port
  username: myuser                  # Authentication
  password: mypassword
  managementHost: rabbitmq.example.com  # Management API
  managementPort: 15672             # Management API port
```

### Resource Limits

```yaml
resources:
  requests:
    memory: "128Mi"
    cpu: "100m"
  limits:
    memory: "256Mi"
    cpu: "200m"
```

## Environment Variables

Each pod receives these environment variables:

| Variable | Value | Purpose |
|----------|-------|---------|
| `HOSTNAME` | Pod name (e.g., `rabbitmq-subscriber-0`) | Queue name |
| `RABBITMQ_HOST` | Configured host | Broker connection |
| `RABBITMQ_PORT` | Configured port | AMQP port |
| `RABBITMQ_USERNAME` | Configured username | Authentication |
| `RABBITMQ_PASSWORD` | Configured password | Authentication |

## Testing

### Send Messages

```bash
# Using the included publisher
python3 publisher.py rabbitmq-subscriber-0 "Hello!"

# Via RabbitMQ web UI (http://host:15672)
# Via API
curl -u guest:guest -X POST \
  http://localhost:15672/api/queues/%2f/rabbitmq-subscriber-0
```

### View Logs

```bash
# Follow logs from a pod
kubectl logs -f rabbitmq-subscriber-0

# View all logs
kubectl logs -f statefulset/rabbitmq-subscriber
```

### Verify Connections

```bash
# Check connected consumers
curl -u guest:guest http://your-rabbitmq:15672/api/queues | jq '.[] | {name, consumers}'
```

## Advanced Features

### Scaling

```bash
# Scale to 5 replicas
helm upgrade my-subscriber . \
  --set statefulset.replicas=5

# Create new queues
python3 scripts/init-rabbitmq-queues.py --rabbitmq-host your-host
```

### Multiple Virtual Hosts

```bash
# Values file
rabbitmq:
  vhost: /myapp
```

### Production Hardening

- Security contexts
- Resource limits
- Probes (startup, liveness, readiness)
- Node affinity
- Pod disruption budgets

See [values-production.yaml](helm/statefulset-demo/values-production.yaml)

## Performance Considerations

- **Queue Durability**: Queues are durable by default
- **Message Persistence**: Can be configured per queue
- **Prefetch Count**: Set to 1 (one message at a time)
- **Heartbeat**: 600 seconds default
- **Connection Pooling**: Not used (one connection per pod)

## Security

- Credentials stored in Kubernetes Secrets
- Optional security contexts for pods
- RBAC can be configured
- TLS support can be added

## Troubleshooting

### Connection Issues

```bash
# Test connectivity
kubectl run -it --rm debug --image=busybox -- \
  nc -zv rabbitmq.default 5672
```

### Queue Not Found

```bash
# Verify queues exist
curl -u guest:guest http://host:15672/api/queues
```

### Pod Not Consuming

```bash
# Check pod logs
kubectl logs pod-name

# Verify consumer connection
curl -u guest:guest http://host:15672/api/consumers
```

## Example Use Cases

1. **Distributed Task Processing**: Each pod processes tasks from its queue
2. **Sharded Event Handling**: Different events routed to different pods
3. **Load Balancing**: StatefulSet with multiple queues
4. **Monitoring Multiple Systems**: Each pod monitors a different system

## Files Reference

| File | Purpose |
|------|---------|
| `Program.cs` | Main .NET application |
| `Publisher.cs` | Test message sender |
| `RabbitMQSubscriber.csproj` | .NET project file |
| `Dockerfile` | Container image |
| `docker-compose.yaml` | Local dev setup |
| `k8s/*.yaml` | Raw Kubernetes manifests |
| `helm/*/values.yaml` | Helm configurations |
| `helm/*/templates/*.yaml` | Helm templates |
| `scripts/init-*.py` | Python queue initializer |
| `scripts/init-*.sh` | Bash queue initializer |

## Next Steps

1. **Quick Start**: Read [QUICKSTART-EXTERNAL-RABBITMQ.md](QUICKSTART-EXTERNAL-RABBITMQ.md)
2. **Helm Setup**: See [helm/statefulset-demo/README.md](helm/statefulset-demo/README.md)
3. **Build Image**: Run `docker build -t rabbitmq-subscriber:latest .`
4. **Deploy**: Use Helm or kubectl apply

## Resources

- [Kubernetes StatefulSet Documentation](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)
- [RabbitMQ Management API](https://www.rabbitmq.com/management-api.html)
- [Helm Chart Best Practices](https://helm.sh/docs/chart_best_practices/)
- [Pika RabbitMQ Client](https://pika.readthedocs.io/)

## License

MIT (or your chosen license)

## Support

For issues or questions:
1. Check the troubleshooting section in relevant README files
2. Review pod logs with `kubectl logs`
3. Verify RabbitMQ connectivity
4. Check Helm values configuration
