# Getting Started

Welcome to the RabbitMQ StatefulSet Demo! Choose your path:

## 🚀 I Have a RabbitMQ Running on My Server

**Start here**: [QUICKSTART-EXTERNAL-RABBITMQ.md](QUICKSTART-EXTERNAL-RABBITMQ.md)

This guide will walk you through:
1. Building the Docker image (.NET 8.0 application)
2. Configuring Helm to connect to your RabbitMQ
3. Creating queues that match your pod names
4. Deploying the StatefulSet
5. Testing with the .NET publisher utility

**Estimated time**: 10 minutes

## 📚 I Want to Understand the Full Setup

**Read**: [PROJECT-OVERVIEW.md](PROJECT-OVERVIEW.md)

Comprehensive guide covering:
- What this project does
- How the pod-to-queue mapping works
- All deployment options
- Configuration examples
- Troubleshooting

## 🐳 I Want to Deploy with Helm

**See**: [helm/statefulset-demo/README.md](helm/statefulset-demo/README.md)

Complete Helm documentation with:
- Installation instructions
- Configuration options
- Example values files
- Production setup guide

## 🔧 I Want to Understand the Code

**Check**:
- [Program.cs](Program.cs) - Main subscriber application
- [Publisher.cs](Publisher.cs) - Test message publisher
- [RabbitMQSubscriber.csproj](RabbitMQSubscriber.csproj) - Project file with NuGet dependencies
- [scripts/init-rabbitmq-queues.py](scripts/init-rabbitmq-queues.py) - Queue creation

All .NET files include detailed comments and XML documentation comments.

## 🐳 I Just Want to Test Locally

**Use**: [docker-compose.yaml](docker-compose.yaml)

```bash
docker-compose up -d
python3 scripts/init-rabbitmq-queues.py --host localhost
```

## 📋 What This Project Does

- **Creates a StatefulSet** with N replicas (e.g., 3 pods)
- **Names pods sequentially**: `pod-0`, `pod-1`, `pod-2`
- **Creates RabbitMQ queues** with the same names
- **Each pod subscribes** to the queue matching its name
- **Enables direct pod-to-queue routing** based on pod ordinal

## 🎯 Quick Start (External RabbitMQ)

```bash
# 1. Build image
docker build -t rabbitmq-subscriber:latest .

# 2. Load into cluster (minikube example)
minikube image load rabbitmq-subscriber:latest

# 3. Update Helm values with your RabbitMQ host
vim helm/statefulset-demo/values.yaml
# Change: rabbitmq.host and rabbitmq.managementHost

# 4. Create queues
python3 scripts/init-rabbitmq-queues.py \
  --rabbitmq-host YOUR-RABBITMQ-IP

# 5. Deploy with Helm
helm install my-subscriber helm/statefulset-demo \
  --namespace rabbitmq-demo \
  --create-namespace

# 6. Verify
kubectl get pods -n rabbitmq-demo
kubectl logs -f rabbitmq-subscriber-0 -n rabbitmq-demo

# 7. Test - use .NET publisher
dotnet run --project Publisher.cs -- rabbitmq-subscriber-0 "Hello!"
```

## 📁 Project Structure

```
stateful-set-demo/
├── subscriber.py              # Main subscriber app
├── publisher.py               # Test message publisher
├── Dockerfile                 # Docker image
├── docker-compose.yaml        # Local dev setup
├── k8s/                       # Raw Kubernetes YAML
├── helm/                      # Production-ready Helm chart
├── scripts/                   # Initialization scripts
├── README.md                  # Full documentation
├── QUICKSTART-EXTERNAL-RABBITMQ.md
├── PROJECT-OVERVIEW.md
└── GETTING-STARTED.md         # This file
```

## 🚦 Next Steps

Choose based on your situation:

### If you have RabbitMQ running:
→ [QUICKSTART-EXTERNAL-RABBITMQ.md](QUICKSTART-EXTERNAL-RABBITMQ.md)

### If you want to learn Helm:
→ [helm/statefulset-demo/README.md](helm/statefulset-demo/README.md)

### If you want to understand everything:
→ [PROJECT-OVERVIEW.md](PROJECT-OVERVIEW.md)

### If you want to deploy raw YAML:
→ [k8s/README.md](k8s/) or [README.md](README.md)

## ❓ FAQ

**Q: Do I need RabbitMQ pre-installed?**
A: Yes. You can either use an external RabbitMQ broker or deploy one first.

**Q: Can I scale the number of pods?**
A: Yes! Update `replicas` in values.yaml and create new queues with the init script.

**Q: What if I don't want to use Helm?**
A: Use the raw Kubernetes YAML in the `k8s/` directory instead.

**Q: Can I test locally?**
A: Yes! Use `docker-compose up -d` for local testing.

**Q: How do pods know which queue to subscribe to?**
A: Each pod reads its name from the `HOSTNAME` environment variable and uses that as the queue name.

## 🆘 Troubleshooting

**Pods won't start?**
```bash
kubectl describe pod rabbitmq-subscriber-0
kubectl logs rabbitmq-subscriber-0
```

**Can't connect to RabbitMQ?**
Check the host and port in values.yaml, and verify RabbitMQ is accessible from your cluster.

**Queues not found?**
Run the initialization script:
```bash
python3 scripts/init-rabbitmq-queues.py --rabbitmq-host YOUR-IP
```

## 📖 Full Documentation

- **[README.md](README.md)** - Complete project documentation
- **[PROJECT-OVERVIEW.md](PROJECT-OVERVIEW.md)** - Deep dive into the project
- **[QUICKSTART-EXTERNAL-RABBITMQ.md](QUICKSTART-EXTERNAL-RABBITMQ.md)** - Step-by-step setup guide
- **[helm/statefulset-demo/README.md](helm/statefulset-demo/README.md)** - Helm-specific docs

---

**Ready to get started?** Pick a path above and dive in! 🚀
