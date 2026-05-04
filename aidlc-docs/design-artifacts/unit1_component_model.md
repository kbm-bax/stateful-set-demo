# Unit 1: Backend API — Component Model

## Overview
This model describes the components, their attributes, behaviors, and interactions for the Dashboard Backend API. The backend serves as a **proxy and aggregation layer** between the RabbitMQ Management API and the frontend dashboard.

---

## Static Model — Components

### 1. QueueInfo
**Responsibility:** Represents the state of a single RabbitMQ queue at a point in time.

| Attribute | Type | Description |
|-----------|------|-------------|
| name | string | Queue name (matches pod name in StatefulSet) |
| messagesReady | int | Messages available for delivery |
| messagesUnacknowledged | int | Messages delivered but not yet acknowledged |
| messagesTotal | int | messagesReady + messagesUnacknowledged |
| publishRate | double | Incoming message rate (msg/s) |
| deliverRate | double | Outgoing message rate (msg/s) |
| consumerCount | int | Number of active consumers |
| state | string | Queue state: "running", "idle", "down" |

**Behaviors:** None — this is a data transfer object.

---

### 2. ConsumerInfo
**Responsibility:** Represents a single consumer connected to a queue.

| Attribute | Type | Description |
|-----------|------|-------------|
| consumerTag | string | Consumer identifier (contains pod name) |
| peerHost | string | IP address of the consumer connection |
| peerPort | int | Port of the consumer connection |
| prefetchCount | int | Channel prefetch limit |
| ackRequired | boolean | Whether messages require acknowledgement |

**Behaviors:** None — this is a data transfer object.

---

### 3. RabbitMqManagementClient
**Responsibility:** Communicates with the RabbitMQ Management HTTP API. Encapsulates all external API calls behind a clean interface.

| Attribute | Type | Description |
|-----------|------|-------------|
| baseUrl | string | RabbitMQ Management API base URL |
| credentials | (string, string) | Username and password for Basic Auth |
| httpClient | HttpClient | HTTP client for making requests |

| Behavior | Input | Output | Description |
|----------|-------|--------|-------------|
| GetQueuesAsync() | — | List\<QueueInfo\> | Fetches all queues from `GET /api/queues` and maps to QueueInfo |
| GetConsumersAsync(queueName) | string | List\<ConsumerInfo\> | Fetches consumers for a queue from `GET /api/queues/{name}` and extracts consumer details |
| CheckConnectivityAsync() | — | bool | Pings `GET /api/overview` to verify RabbitMQ is reachable |

**Design Note:** This component is the **sole integration point** with the external RabbitMQ system. Abstracting it behind an interface (`IRabbitMqManagementClient`) supports the Interoperability NFR — alternative data sources can be swapped in.

---

### 4. QueueStatsService
**Responsibility:** Business logic layer that orchestrates data retrieval, applies caching, and transforms raw data into API response models.

| Attribute | Type | Description |
|-----------|------|-------------|
| managementClient | IRabbitMqManagementClient | Injected data source |
| cache | IMemoryCache | In-memory response cache |
| cacheTtl | TimeSpan | Cache duration (default: 1 second) |

| Behavior | Input | Output | Description |
|----------|-------|--------|-------------|
| GetAllQueuesAsync() | — | QueueStatsResponse | Returns cached queue list with `fetched_at` timestamp. Cache miss → calls managementClient.GetQueuesAsync() |
| GetConsumersForQueueAsync(queueName) | string | ConsumerListResponse | Returns consumers for a specific queue. Throws NotFoundException if queue doesn't exist |

---

### 5. HealthService
**Responsibility:** Determines the health and readiness of the dashboard backend.

| Attribute | Type | Description |
|-----------|------|-------------|
| managementClient | IRabbitMqManagementClient | For readiness check |

| Behavior | Input | Output | Description |
|----------|-------|--------|-------------|
| GetLivenessAsync() | — | HealthResult | Always returns healthy if the process is running |
| GetReadinessAsync() | — | HealthResult | Checks RabbitMQ Management API reachability via managementClient.CheckConnectivityAsync() |

---

### 6. QueueStatsResponse (Response Model)
**Responsibility:** Shapes the API response for `GET /api/queues`.

| Attribute | Type | Description |
|-----------|------|-------------|
| fetchedAt | DateTime | Timestamp when data was fetched |
| queues | List\<QueueInfo\> | List of queue states |

---

### 7. ConsumerListResponse (Response Model)
**Responsibility:** Shapes the API response for `GET /api/queues/{name}/consumers`.

| Attribute | Type | Description |
|-----------|------|-------------|
| queue | string | Queue name |
| consumers | List\<ConsumerInfo\> | List of consumers on the queue |

---

### 8. HealthResult (Response Model)
**Responsibility:** Shapes the API response for health endpoints.

| Attribute | Type | Description |
|-----------|------|-------------|
| status | string | "healthy", "ready", "not_ready" |
| reason | string? | Optional reason for non-ready state |

---

### 9. API Endpoints (Controllers / Route Handlers)
**Responsibility:** HTTP entry points that delegate to services and return responses.

| Endpoint | Method | Delegates To | Response |
|----------|--------|-------------|----------|
| `/api/queues` | GET | QueueStatsService.GetAllQueuesAsync() | 200: QueueStatsResponse, 503: error |
| `/api/queues/{name}/consumers` | GET | QueueStatsService.GetConsumersForQueueAsync(name) | 200: ConsumerListResponse, 404: not found |
| `/healthz` | GET | HealthService.GetLivenessAsync() | 200: HealthResult |
| `/readyz` | GET | HealthService.GetReadinessAsync() | 200 or 503: HealthResult |

---

## Dynamic Model — Interactions

### Scenario 1: Frontend requests queue statistics (US-09)

```
Frontend ──GET /api/queues──► API Endpoint
                                   │
                                   ▼
                            QueueStatsService.GetAllQueuesAsync()
                                   │
                            ┌──────┴───────┐
                            │ Cache hit?   │
                            ├── Yes ───────┤──► Return cached QueueStatsResponse
                            ├── No ────────┤
                            │              ▼
                            │   RabbitMqManagementClient.GetQueuesAsync()
                            │              │
                            │              ▼
                            │   GET http://{rabbitmq}:15672/api/queues
                            │              │
                            │              ▼
                            │   Map JSON → List<QueueInfo>
                            │              │
                            │              ▼
                            │   Store in cache (1s TTL)
                            │              │
                            └──────────────┤
                                           ▼
                                   Return QueueStatsResponse { fetchedAt, queues }
```

### Scenario 2: Frontend requests consumer details (US-10)

```
Frontend ──GET /api/queues/{name}/consumers──► API Endpoint
                                                    │
                                                    ▼
                                        QueueStatsService.GetConsumersForQueueAsync(name)
                                                    │
                                                    ▼
                                        RabbitMqManagementClient.GetConsumersAsync(name)
                                                    │
                                                    ▼
                                        GET http://{rabbitmq}:15672/api/queues/{name}
                                                    │
                                              ┌─────┴──────┐
                                              │ Exists?    │
                                              ├── No ──────┤──► Return 404
                                              ├── Yes ─────┤
                                              │            ▼
                                              │  Extract consumer_details from response
                                              │            │
                                              │            ▼
                                              │  Map → List<ConsumerInfo>
                                              └────────────┤
                                                           ▼
                                                   Return ConsumerListResponse { queue, consumers }
```

### Scenario 3: Kubernetes readiness probe (US-11)

```
Kubernetes ──GET /readyz──► API Endpoint
                                │
                                ▼
                        HealthService.GetReadinessAsync()
                                │
                                ▼
                        RabbitMqManagementClient.CheckConnectivityAsync()
                                │
                                ▼
                        GET http://{rabbitmq}:15672/api/overview
                                │
                          ┌─────┴──────┐
                          │ Reachable? │
                          ├── Yes ─────┤──► Return 200 { status: "ready" }
                          ├── No ──────┤──► Return 503 { status: "not_ready", reason: "..." }
                          └────────────┘
```

---

## Component Dependency Graph

```
┌─────────────────────────────────────────────┐
│               API Endpoints                  │
│  /api/queues  /api/queues/{n}/consumers      │
│  /healthz     /readyz                        │
└──────┬──────────────────┬────────────────────┘
       │                  │
       ▼                  ▼
┌──────────────┐  ┌──────────────┐
│ QueueStats   │  │ Health       │
│ Service      │  │ Service      │
└──────┬───────┘  └──────┬───────┘
       │                  │
       ▼                  │
┌──────────────┐          │
│ IMemoryCache │          │
└──────────────┘          │
       │                  │
       ├──────────────────┘
       ▼
┌─────────────────────────────────┐
│  IRabbitMqManagementClient      │  ◄── Interface (Interoperability NFR)
│  └─ RabbitMqManagementClient    │  ◄── Implementation
└──────────────┬──────────────────┘
               │
               ▼
┌──────────────────────────────┐
│  RabbitMQ Management HTTP API │  (External)
│  http://{host}:15672/api/    │
└──────────────────────────────┘
```
