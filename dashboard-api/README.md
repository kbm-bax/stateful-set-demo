# Queue Health Monitoring Dashboard

Real-time monitoring dashboard for RabbitMQ queue health, built for the StatefulSet subscriber system.

## Features

- **Queue overview** — all queues with depth, state, consumer count
- **Color-coded depth** — green (<100), amber (<1000), red (≥1000)
- **Message rate sparklines** — publish and deliver rates with 60-point rolling history
- **Consumer details** — expandable per-queue table showing consumer tag, host, port, prefetch, ack mode
- **Auto-refresh** — configurable 1s–60s interval with pause/resume and staleness indicator
- **Dark mode** — toggle with system preference detection and localStorage persistence
- **Responsive layout** — mobile-friendly grid

## Architecture

Single container (ADR-004): Kestrel serves both the React SPA and the REST API.

```
┌─────────────────────────────────┐
│  Browser                        │
│  React SPA (Tailwind CSS)       │
│    GET /api/queues              │
│    GET /api/queues/{n}/consumers│
└──────────┬──────────────────────┘
           │ HTTP
┌──────────▼──────────────────────┐
│  Kestrel (.NET 8)               │
│  ├── wwwroot/ (React build)     │
│  ├── /api/queues                │
│  ├── /api/queues/{n}/consumers  │
│  ├── /healthz (liveness)        │
│  ├── /readyz  (readiness)       │
│  └── /swagger                   │
└──────────┬──────────────────────┘
           │ HTTP :15672
┌──────────▼──────────────────────┐
│  RabbitMQ Management API        │
└─────────────────────────────────┘
```

## Quick Start

### Docker Compose (local)

```bash
docker compose up dashboard
```

Dashboard available at `http://localhost:5000`.

### Development (separate processes)

**Backend:**
```bash
cd dashboard-api
dotnet run
```

**Frontend (with hot reload + API proxy):**
```bash
cd dashboard-ui
npm run dev
```

Frontend dev server proxies `/api/*`, `/healthz`, `/readyz` to `http://localhost:5000`.

### Kubernetes

```bash
kubectl apply -f k8s/dashboard.yaml
```

Or via Helm (dashboard is enabled by default):

```bash
helm upgrade --install demo helm/statefulset-demo/
```

Disable with `--set dashboard.enabled=false`.

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/queues` | GET | All queues with depth, rates, consumer count |
| `/api/queues/{name}/consumers` | GET | Consumer details for a specific queue |
| `/healthz` | GET | Liveness probe (always healthy) |
| `/readyz` | GET | Readiness probe (checks RabbitMQ connectivity) |
| `/swagger` | GET | OpenAPI / Swagger UI |

## Configuration

Environment variables (override `appsettings.json`):

| Variable | Default | Description |
|----------|---------|-------------|
| `RabbitMq__ManagementUrl` | `http://localhost:15672` | RabbitMQ Management API URL |
| `RabbitMq__Username` | `guest` | RabbitMQ username |
| `RabbitMq__Password` | `guest` | RabbitMQ password |
| `Cache__TtlSeconds` | `1` | Response cache TTL in seconds |

## Project Structure

```
dashboard-api/          # .NET 8 Minimal API
  Program.cs            # DI, middleware, endpoints, SPA fallback
  Models/               # QueueInfo, ConsumerInfo, responses
  Services/             # RabbitMqManagementClient, QueueStatsService, HealthService
  Middleware/            # ErrorHandlingMiddleware
  Configuration/        # RabbitMqOptions
  Dockerfile            # Multi-stage: Node→React, SDK→API, Runtime

dashboard-api.Tests/    # xUnit + Moq (16 tests)

dashboard-ui/           # React 18 + TypeScript + Vite + Tailwind CSS
  src/
    api/client.ts       # Fetch wrapper
    types/api.ts        # TypeScript interfaces matching backend models
    hooks/              # useQueues, useConsumers, useDarkMode
    components/         # Header, QueueCard, ConsumerList, Sparkline, etc.
```

## Tests

```bash
cd dashboard-api.Tests && dotnet test
```

16 tests covering: QueueStatsService (5), HealthService (3), ErrorHandlingMiddleware (5), QueueInfo model (3).
