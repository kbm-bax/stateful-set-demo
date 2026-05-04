# RabbitMQ StatefulSet Demo

This demo shows how to create a Kubernetes StatefulSet with RabbitMQ subscribers where each pod connects to a RabbitMQ queue based on its pod name.

## Quick Links

- **[Helm Chart Documentation](helm/statefulset-demo/README.md)** - For production deployments with Helm
- **[Raw Kubernetes YAML](k8s/)** - For manual Kubernetes deployments
- **[Queue Initialization Scripts](scripts/)** - For creating RabbitMQ queues

## Architecture

- **RabbitMQ**: Message broker (can be external or in-cluster)
- **StatefulSet**: Creates N subscriber pods named `{name}-0`, `{name}-1`, etc.
- **Subscribers**: Each pod automatically subscribes to a queue with the same name as the pod
- **Queue Initialization**: Automatic queue creation matching the number of replicas
- **Technology**: .NET 8 C# application

## Deployment Methods

### Option 1: Helm (Recommended)

For production and complex deployments:

```bash
# Configure your RabbitMQ connection
cd helm/statefulset-demo
vim values.yaml  # Edit RabbitMQ connection details

# Install
helm install my-subscriber . --namespace rabbitmq-demo --create-namespace

# Initialize queues
python3 ../../scripts/init-rabbitmq-queues.py
```

See [Helm Documentation](helm/statefulset-demo/README.md) for detailed instructions.

### Option 2: Raw Kubernetes YAML

For simple deployments:

```bash
# Apply manifests
kubectl apply -f k8s/rabbitmq.yaml
kubectl apply -f k8s/subscriber-statefulset.yaml

# Initialize queues
python3 scripts/init-rabbitmq-queues.py
```

### Option 3: Docker Compose

For local development:

```bash
docker-compose up -d
python3 scripts/init-rabbitmq-queues.py --host localhost
```

## Files

- `Program.cs` - .NET subscriber application that subscribes to RabbitMQ using the pod name
- `Publisher.cs` - .NET test script to publish messages to queues
- `RabbitMQSubscriber.csproj` - .NET project file
- `Dockerfile` - Docker image for the subscriber application
- `docker-compose.yaml` - Docker Compose setup for local development
- `k8s/` - Raw Kubernetes YAML manifests
  - `rabbitmq.yaml` - RabbitMQ deployment and service
  - `subscriber-statefulset.yaml` - StatefulSet for the subscriber pods
- `helm/` - Helm chart for production deployments
  - `statefulset-demo/Chart.yaml` - Chart metadata
  - `statefulset-demo/values.yaml` - Default configuration
  - `statefulset-demo/values-*.yaml` - Example configurations
  - `statefulset-demo/templates/` - Kubernetes resource templates
- `scripts/` - Utility scripts
  - `init-rabbitmq-queues.py` - Python script to initialize RabbitMQ queues
  - `init-rabbitmq-queues.sh` - Bash script to initialize RabbitMQ queues
  - `deploy.sh` - Helper script for building and deploying

## Prerequisites

- Docker (for building the image)
- Kubernetes cluster (minikube, kind, or cloud-based)
- kubectl configured to access your cluster

## Building the Docker Image

```bash
docker build -t rabbitmq-subscriber:latest .
```

If using a local Kubernetes cluster (minikube/kind), load the image:

```bash
# For minikube
minikube image load rabbitmq-subscriber:latest

# For kind
kind load docker-image rabbitmq-subscriber:latest
```

## Building from Source (.NET)

If you want to build the application directly without Docker:

```bash
# Restore dependencies
dotnet restore

# Build the application
dotnet build

# Run the subscriber
HOSTNAME=local-0 dotnet run --project Program.cs

# Or publish for deployment
dotnet publish -c Release -o ./bin/publish
```

## Deploying to Kubernetes

1. **Create the namespace and RabbitMQ deployment:**
   ```bash
   kubectl apply -f k8s/rabbitmq.yaml
   ```

2. **Wait for RabbitMQ to be ready:**
   ```bash
   kubectl wait --for=condition=ready pod -l app=rabbitmq -n rabbitmq-demo --timeout=300s
   ```

3. **Deploy the StatefulSet:**
   ```bash
   kubectl apply -f k8s/subscriber-statefulset.yaml
   ```

4. **Verify the pods are running:**
   ```bash
   kubectl get pods -n rabbitmq-demo
   ```

## Quick Start: External RabbitMQ on Your Server

If you have a RabbitMQ broker already running on your server:

```bash
# 1. Build the Docker image
docker build -t rabbitmq-subscriber:latest .

# 2. Load into your Kubernetes cluster
minikube image load rabbitmq-subscriber:latest
# OR
kind load docker-image rabbitmq-subscriber:latest

# 3. Update Helm values with your RabbitMQ host
cd helm/statefulset-demo
# Edit values.yaml and set:
# rabbitmq:
#   host: your-rabbitmq-host-ip
#   managementHost: your-rabbitmq-host-ip

# 4. Initialize queues in your RabbitMQ
python3 ../../scripts/init-rabbitmq-queues.py \
  --rabbitmq-host your-rabbitmq-host-ip \
  --rabbitmq-port 15672 \
  --username guest \
  --password guest

# 5. Deploy with Helm
helm install my-subscriber . \
  --namespace rabbitmq-demo \
  --create-namespace

# 6. Watch deployment
kubectl get pods -n rabbitmq-demo -w
```

## Queue Initialization

The demo includes scripts to automatically create RabbitMQ queues matching your StatefulSet pods:

### Python Script (Recommended)

```bash
python3 scripts/init-rabbitmq-queues.py \
  --rabbitmq-host 192.168.1.100 \
  --rabbitmq-port 15672 \
  --username guest \
  --password guest \
  --dry-run false  # Set to true to preview without creating
```

### Bash Script

```bash
scripts/init-rabbitmq-queues.sh \
  --host 192.168.1.100 \
  --port 15672 \
  --username guest \
  --password guest
```

**What it does:**
- Reads your configuration (replica count, StatefulSet name)
- Creates a queue for each replica: `{statefulset-name}-0`, `{statefulset-name}-1`, etc.
- Each pod automatically subscribes to its matching queue

## Testing

### View logs from a subscriber

```bash
# View logs from rabbitmq-subscriber-0
kubectl logs -f rabbitmq-subscriber-0 -n rabbitmq-demo

# Follow all logs
kubectl logs -f statefulset/rabbitmq-subscriber -n rabbitmq-demo
```

### Send a message to a queue
How Pod-Queue Mapping Works

1. **StatefulSet Creation**: Creates pods named `{name}-0`, `{name}-1`, etc.
2. **Pod Hostname**: Kubernetes automatically sets the hostname to the pod name
3. **Queue Creation**: Scripts create queues with the same names as pods
4. **Subscription**: Each pod reads its hostname via the `HOSTNAME` environment variable
5. **Automatic Binding**: Pod automatically subscribes to the queue matching its name

Example:
```
StatefulSet: rabbitmq-subscriber (3 replicas)
    ├── Pod: rabbitmq-subscriber-0 → subscribes to queue: rabbitmq-subscriber-0
    ├── Pod: rabbitmq-subscriber-1 → subscribes to queue: rabbitmq-subscriber-1
    └── Pod: rabbitmq-subscriber-2 → subscribes to queue: rabbitmq-subscriber-2
```

## Environment Variables

The subscriber application uses these environment variables:

| Variable | Default | Source |
|----------|---------|--------|
| `HOSTNAME` | (required) | Pod metadata.name |
| `RABBITMQ_HOST` | `rabbitmq` | Configuration |
| `RABBITMQ_PORT` | `5672` | Configuration |
| `RABBITMQ_USERNAME` | `guest` | Configuration |
| `RABBITMQ_PASSWORD` | `guest` | Configuration |

## Notes

- Each subscriber has its own queue matching its pod name
- Messages are acknowledged after processing to prevent loss
- The application includes health checks (liveness, readiness probes)
- Automatic reconnection with exponential backoff
- Supports both external and in-cluster RabbitMQ brokers
- Production-ready with resource limits and security contextsmq 15672:15672
# Open: http://localhost:15672 (guest/guest)
```

### Verify queue connections

```bash
# Check RabbitMQ management API
curl -u guest:guest http://your-rabbitmq-host:15672/api/queues

# Or port-forward and check the web UI
kubectl port-forward -n rabbitmq-demo svc/rabbitmq 15672:15672
# Open http://localhost:15672
```

## How It Works

1. Each pod in the StatefulSet gets a unique ordinal suffix (0, 1, 2, etc.)
2. Kubernetes automatically assigns the hostname to `subscriber-0`, `subscriber-1`, `subscriber-2`
3. The `HOSTNAME` environment variable is passed to the subscriber application
4. The .NET application reads the hostname and uses it as the queue name
5. The application connects to RabbitMQ and subscribes to the queue with that name
6. When messages are published to a queue (e.g., `subscriber-0`), only that subscriber receives them

## Scaling

To scale up the number of subscribers, modify the `replicas` field in `k8s/subscriber-statefulset.yaml`:

```yaml
spec:
  replicas: 5  # Change from 3 to 5
```

Then apply the change:

```bash
kubectl apply -f k8s/subscriber-statefulset.yaml
```

## Cleanup

To remove all resources:

```bash
# For Helm deployment
helm uninstall my-subscriber -n rabbitmq-demo
kubectl delete namespace rabbitmq-demo

# Delete queues from RabbitMQ
python3 scripts/init-rabbitmq-queues.py \
  --delete \
  --rabbitmq-host your-rabbitmq-host
```

## Documentation

- [Helm Chart README](helm/statefulset-demo/README.md) - Complete Helm deployment guide
- [Queue Initialization Scripts](scripts/) - Details on queue creation
- Source code includes detailed comments and docstrings

## Contributing

Contributions welcome! Please ensure:
- Code is well-documented
- Scripts handle errors gracefully
- Examples are tested and working

## Notes

- The RabbitMQ image includes the management UI accessible on port 15672
- Default credentials are `guest`/`guest`
- Each subscriber has its own queue matching its pod name
- Messages are acknowledged after processing to prevent loss
- The liveness probe checks if the subscriber process is running
