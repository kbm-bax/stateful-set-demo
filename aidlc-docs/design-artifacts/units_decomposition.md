# Unit Decomposition — Queue Health Monitoring Dashboard

## Cohesion & Coupling Analysis

The stories naturally separate along a **frontend/backend boundary** with a well-defined API contract (US-09, US-10) serving as the integration specification. The backend is further cohesive around a single data source (RabbitMQ Management API), and the frontend groups around rendering + UX concerns.

---

## Unit 1: Dashboard Backend API

**Responsibility:** Provide a REST API that proxies, aggregates, and caches RabbitMQ Management API data for dashboard consumption.

### Assigned Stories
| Story | Summary |
|-------|---------|
| US-09 | Queue Statistics Endpoint (`GET /api/queues`) |
| US-10 | Consumer Details Endpoint (`GET /api/queues/{name}/consumers`) |
| US-11 | Health Check Endpoints (`/healthz`, `/readyz`) |

### Key Design Decisions
- .NET 8 Minimal API or Web API
- RabbitMQ Management API client with response caching (1s TTL)
- Service layer abstraction for data source interoperability (NFR)
- OpenAPI 3.0 spec generation

### Bolts
| Bolt | Scope | Est. Duration |
|------|-------|---------------|
| **Bolt 1.1** | Project scaffold + RabbitMQ Management API client service | Hours |
| **Bolt 1.2** | `GET /api/queues` endpoint with caching | Hours |
| **Bolt 1.3** | `GET /api/queues/{name}/consumers` endpoint | Hours |
| **Bolt 1.4** | Health endpoints + OpenAPI spec + unit tests | Hours |

### Integration Points (outbound)
- **Consumes:** RabbitMQ Management HTTP API (`http://{host}:15672/api/...`)
- **Exposes:** REST JSON API on port 5000 (consumed by Unit 2)

---

## Unit 2: Dashboard Frontend SPA

**Responsibility:** Render real-time queue health data with responsive layout, dark mode, and auto-refresh capabilities.

### Assigned Stories
| Story | Summary |
|-------|---------|
| US-01 | View All Queues Overview |
| US-02 | View Queue Depth in Real-Time |
| US-03 | View Message Rates |
| US-04 | View Consumer Health Status |
| US-05 | View Pod-to-Queue Mapping |
| US-06 | Dashboard Auto-Refresh |
| US-07 | Dashboard Dark Mode |
| US-08 | Responsive Layout |

### Key Design Decisions
- React 18+ with TypeScript
- CSS framework: Tailwind CSS (utility-first, supports dark mode natively)
- State management: React hooks + context (no Redux needed for this scope)
- Polling via `setInterval` + `fetch` (WebSocket upgrade path left open)

### Bolts
| Bolt | Scope | Est. Duration |
|------|-------|---------------|
| **Bolt 2.1** | React project scaffold + Tailwind + dark mode toggle (US-07, US-08) | Hours |
| **Bolt 2.2** | Queue list + queue cards with depth indicators (US-01, US-02) | Hours |
| **Bolt 2.3** | Message rates with sparklines (US-03) | Hours |
| **Bolt 2.4** | Consumer health + pod-to-queue mapping (US-04, US-05) | Hours |
| **Bolt 2.5** | Auto-refresh controls + staleness indicator (US-06) | Hours |

### Integration Points (inbound)
- **Consumes:** Backend API from Unit 1 (`GET /api/queues`, `GET /api/queues/{name}/consumers`)

---

## Unit 3: Deployment & Integration

**Responsibility:** Package both units into deployable artifacts, wire them together, and integrate into the existing Kubernetes/Helm setup.

### Scope
- Dockerfile (multi-stage: build React → build .NET → combine)
- Kubernetes Deployment + Service manifests
- Helm sub-chart or values extension
- Docker Compose update for local development
- End-to-end integration validation

### Bolts
| Bolt | Scope | Est. Duration |
|------|-------|---------------|
| **Bolt 3.1** | Dockerfile + Docker Compose integration | Hours |
| **Bolt 3.2** | Kubernetes manifests + Helm chart | Hours |
| **Bolt 3.3** | End-to-end validation | Hours |

---

## Integration Specification (Contract between Unit 1 ↔ Unit 2)

```
GET /api/queues
Response: {
  "fetched_at": "ISO8601",
  "queues": [
    {
      "name": "string",
      "messages_ready": number,
      "messages_unacknowledged": number,
      "messages_total": number,
      "publish_rate": number,
      "deliver_rate": number,
      "consumers": number,
      "state": "running|idle|down"
    }
  ]
}

GET /api/queues/{queueName}/consumers
Response: {
  "queue": "string",
  "consumers": [
    {
      "consumer_tag": "string",
      "channel_details": { "peer_host": "string", "peer_port": number },
      "prefetch_count": number,
      "ack_required": boolean
    }
  ]
}

GET /healthz → 200 { "status": "healthy" }
GET /readyz  → 200 { "status": "ready" } | 503 { "status": "not_ready", "reason": "..." }
```

---

## Execution Order

```
Unit 1 (Backend)  ──► Bolt 1.1 → 1.2 → 1.3 → 1.4
                                                    ╲
Unit 2 (Frontend) ──► Bolt 2.1 → 2.2 → 2.3 → 2.4 → 2.5 ──► Unit 3 (Deploy)
                                                    ╱         Bolt 3.1 → 3.2 → 3.3
```

**Units 1 and 2 can be built in parallel.** Unit 2 can use mock data during Bolts 2.1–2.4 and integrate with the real API in Bolt 2.5. Unit 3 depends on both being complete.
