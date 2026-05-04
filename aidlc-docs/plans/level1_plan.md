# Level 1 Plan — Message Processing Dashboard for Queue Health Monitoring

## Intent
Build a real-time message processing dashboard that monitors RabbitMQ queue health, providing visibility into queue depth, message rates, and consumer (pod) health for the StatefulSet-based subscriber system.

## Target Users
- DevOps / SRE engineers
- Developers
- Product / Business stakeholders

## Technology Decisions
| Component | Choice | Rationale |
|-----------|--------|-----------|
| Frontend | React SPA | Rich interactivity for real-time data |
| Backend API | .NET 8 Web API | Consistent with existing subscriber codebase |
| Data Source | RabbitMQ Management HTTP API | No additional infrastructure, uses existing RabbitMQ |
| Deployment | Kubernetes (same cluster) | Co-located with subscribers for low-latency access |

---

## Workflow Stages

### Stage 1: Inception Phase (Mob Elaboration)
- [x] Elaborate intent into detailed User Stories with Acceptance Criteria
- [x] Define Non-Functional Requirements (NFRs)
- [x] Identify Risks
- [x] Decompose User Stories into independently buildable Units
- [x] Define Bolts (iteration plan) for each Unit

### Stage 2: Construction Phase — Backend Unit
- [x] Domain Design: Model entities (Queue, Consumer, Message Rate, Health Status)
- [x] Logical Design: API architecture, polling strategy, caching, error handling
- [x] Code Generation: .NET 8 Web API with RabbitMQ Management API integration
- [x] Unit Tests: API endpoint tests, service layer tests

### Stage 3: Construction Phase — Frontend Unit
- [x] Domain Design: Component model (Dashboard, QueueCard, ConsumerList, MetricsChart)
- [x] Logical Design: State management, real-time polling/WebSocket, responsive layout
- [x] Code Generation: React SPA with component hierarchy
- [x] Unit Tests: Component tests, integration tests

### Stage 4: Construction Phase — Integration Unit
- [x] API contract validation between frontend and backend
- [x] End-to-end integration testing
- [x] Docker multi-stage build for combined deployment

### Stage 5: Operations Phase — Deployment
- [x] Kubernetes manifests (Deployment, Service)
- [x] Helm chart integration (added to existing chart with dashboard.enabled flag)
- [x] Health probes and resource limits
- [x] Docker Compose update for local development

### Stage 6: Operations Phase — Observability
- [x] Dashboard self-monitoring (health endpoint, error logging)
- [x] Documentation update

---

## Measurement Criteria
| Metric | Target |
|--------|--------|
| Queue depth visibility | Real-time within 5s refresh |
| Consumer status accuracy | Reflects actual pod state within 10s |
| Dashboard load time | < 2 seconds |
| API response time | < 500ms p95 |

## Risks
| Risk | Mitigation |
|------|------------|
| RabbitMQ Management API rate limits | Implement polling interval config + response caching |
| Stale data during network partitions | Show last-updated timestamp, visual staleness indicator |
| Dashboard adds load to RabbitMQ | Configurable poll interval, aggregate requests |
