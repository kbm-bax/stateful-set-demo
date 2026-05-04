# StatefulSet RabbitMQ Demo - Start Here

Welcome! This project demonstrates Kubernetes StatefulSets with RabbitMQ where each pod automatically connects to a queue matching its name.

## 📌 Start Here

### If you're in a hurry
👉 **[QUICKSTART-EXTERNAL-RABBITMQ.md](QUICKSTART-EXTERNAL-RABBITMQ.md)** - 10 minute setup

### If you want to understand everything
👉 **[GETTING-STARTED.md](GETTING-STARTED.md)** - Navigation guide for all docs

### If you have questions
👉 **[SETUP-SUMMARY.md](SETUP-SUMMARY.md)** - Complete overview of what was created

## 🎯 What This Project Does

Creates a Kubernetes StatefulSet with .NET subscribers where:
- Each pod is named sequentially: `pod-0`, `pod-1`, `pod-2`, etc.
- RabbitMQ queues are created with the same names
- Each pod automatically subscribes to its matching queue
- No manual configuration per pod needed
- Built with .NET 8.0 C# using RabbitMQ.Client library

## 📚 Documentation

| Document | Best For |
|----------|----------|
| **[QUICKSTART-EXTERNAL-RABBITMQ.md](QUICKSTART-EXTERNAL-RABBITMQ.md)** | Step-by-step setup with your RabbitMQ |
| **[README.md](README.md)** | Complete project documentation |
| **[PROJECT-OVERVIEW.md](PROJECT-OVERVIEW.md)** | Technical architecture & design |
| **[GETTING-STARTED.md](GETTING-STARTED.md)** | Navigation guide between all docs |
| **[helm/statefulset-demo/README.md](helm/statefulset-demo/README.md)** | Helm chart documentation |
| **[COMMAND-REFERENCE.md](COMMAND-REFERENCE.md)** | All useful commands |
| **[SETUP-SUMMARY.md](SETUP-SUMMARY.md)** | What was created & overview |

## 🚀 Quick Commands

```bash
# 1. Build Docker image
docker build -t rabbitmq-subscriber:latest .

# 2. Create queues in your RabbitMQ
python3 scripts/init-rabbitmq-queues.py \
  --rabbitmq-host YOUR-RABBITMQ-IP

# 3. Deploy with Helm
helm install my-subscriber helm/statefulset-demo \
  --set rabbitmq.host=YOUR-RABBITMQ-IP \
  --namespace rabbitmq-demo --create-namespace

# 4. Build and test publisher
dotnet run --project Publisher.cs -- rabbitmq-subscriber-0 "Test message"
```

## 📂 What's Included

```
├── subscriber.py              # Main application
├── publisher.py               # Test message sender
├── Dockerfile                 # Docker image
├── docker-compose.yaml        # Local dev setup
├── k8s/                       # Raw Kubernetes YAML
├── helm/                      # Production Helm chart
├── scripts/                   # Queue initialization scripts
└── [Documentation files]      # All the guides you see below
```

## 🎓 Choose Your Path

### "I have RabbitMQ running on my server"
→ [QUICKSTART-EXTERNAL-RABBITMQ.md](QUICKSTART-EXTERNAL-RABBITMQ.md)

### "I want to learn Helm"
→ [helm/statefulset-demo/README.md](helm/statefulset-demo/README.md)

### "I want to understand the architecture"
→ [PROJECT-OVERVIEW.md](PROJECT-OVERVIEW.md)

### "I need to find a specific command"
→ [COMMAND-REFERENCE.md](COMMAND-REFERENCE.md)

### "I'm not sure where to start"
→ [GETTING-STARTED.md](GETTING-STARTED.md)

## ✨ Key Features

- ✅ Automatic pod-to-queue mapping
- ✅ Automatic queue creation via scripts
- ✅ Helm chart for production
- ✅ Raw YAML for simplicity
- ✅ Docker Compose for local testing
- ✅ External RabbitMQ support
- ✅ Production-ready with health checks
- ✅ Comprehensive documentation

## 🔄 How It Works (30 second overview)

1. **StatefulSet** creates pods: `pod-0`, `pod-1`, `pod-2`
2. **Queue Initialization** script creates matching queues
3. **Each pod** reads its name via `HOSTNAME` environment variable
4. **Pod-0** subscribes to queue `pod-0`, **Pod-1** to queue `pod-1`, etc.
5. **Messages** sent to a queue only go to the matching pod

## 💡 Quick Facts

- **Pod-to-Queue**: Automatic based on pod name
- **Scaling**: Add more pods → create more queues → scale automatically
- **RabbitMQ**: Can be external or in-cluster
- **Deployment**: Helm (recommended), YAML, or Docker Compose
- **Production**: Includes health checks, security, resource limits

## 📞 Get Started Now

**Recommended path for external RabbitMQ:**

1. Read [QUICKSTART-EXTERNAL-RABBITMQ.md](QUICKSTART-EXTERNAL-RABBITMQ.md)
2. Build the Docker image
3. Run the queue initialization script
4. Deploy with Helm
5. Test with the publisher script

**Not sure?** Start with [GETTING-STARTED.md](GETTING-STARTED.md) - it will guide you.

---

**Time to get started? Pick a document above and dive in!** 🚀
