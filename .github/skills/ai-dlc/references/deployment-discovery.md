# Deployment Unit — Environment Discovery Checklist

## Pre-Deployment Discovery

Run these checks BEFORE writing any Dockerfile, manifest, or Helm values.

### 1. Cluster & Runtime

```bash
# Cluster type and version
kubectl version --short
microk8s status --wait-ready  # or k3s, kind, minikube

# Available namespaces
kubectl get ns

# Where do related services live?
kubectl get pods --all-namespaces | grep <service-name>
kubectl get svc --all-namespaces | grep <service-name>
```

### 2. Service Endpoints

```bash
# Exact DNS name and port
kubectl get svc <service> -n <namespace> -o wide

# Check if port is actually listening (from inside the cluster)
kubectl exec -n <ns> <pod> -- curl -v http://localhost:<port>/

# Check protocol (HTTP vs HTTPS)
kubectl exec -n <ns> <pod> -- ss -tlnp | grep <port>

# Check for path prefixes
kubectl exec -n <ns> <pod> -- <app-specific-command>
# Example for RabbitMQ:
#   rabbitmqctl eval 'application:get_env(rabbitmq_management, path_prefix).'
```

### 3. TLS Configuration

```bash
# Check if service uses TLS
kubectl exec -n <ns> <pod> -- cat /etc/<app>/conf.d/*.conf | grep -i ssl

# Test with self-signed cert
kubectl exec -n <ns> <pod> -- curl -sk https://localhost:<port>/
```

### 4. Credentials

```bash
# From existing Helm values
helm get values <release> -n <ns>

# From K8s secrets
kubectl get secret <name> -n <ns> -o jsonpath='{.data.password}' | base64 -d
```

### 5. Build Tools

```bash
# What's available?
which docker buildah podman nerdctl

# Container runtime
microk8s ctr images ls  # or crictl images

# Registry addon
microk8s status | grep registry
```

### 6. Disk Space

```bash
# Check ALL partitions — root may be full but /home may have space
df -h / /home /tmp

# Container storage location
cat /etc/containers/storage.conf | grep graphroot
```

### 7. SDK & Tools

```bash
# .NET
dotnet --version || ls ~/.dotnet/dotnet

# Node.js
node --version || nvm ls

# Helm
helm version
```

## Discovery Output Template

After running the checks, document findings:

```markdown
## Environment Discovery Results

| Item | Value |
|------|-------|
| Cluster | microk8s v1.30 on RHEL 8.10 |
| Target namespace | ns |
| Service DNS | bdhp-rabbitmq.ns.svc.cluster.local |
| Management port | 15671 (HTTPS, NOT 15672) |
| Path prefix | /rabbit |
| TLS | Self-signed cert, must skip validation |
| Credentials | admin / <from-helm-values> |
| Build tool | buildah (no docker) |
| Registry | None (use microk8s images import) |
| Disk space | Root: 315MB free, /home: 3.2GB free |
| Image tag strategy | dashboard:latest + docker.io/library/ alias |
```
