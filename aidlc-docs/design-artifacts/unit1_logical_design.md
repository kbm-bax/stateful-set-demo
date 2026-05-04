# Unit 1: Backend API — Logical Design

## Overview
This document translates the Domain Design (component model) into a logical architecture by applying NFRs, selecting design patterns, and defining the technical blueprint for implementation. All diagrams use Mermaid notation.

---

## 1. Architecture Overview

The backend follows a **layered architecture** with clear separation between HTTP handling, business logic, and external integration.

```mermaid
graph TB
    subgraph "Dashboard Backend (.NET 8 Minimal API)"
        direction TB
        
        subgraph "Presentation Layer"
            EP_Q["GET /api/queues"]
            EP_C["GET /api/queues/{name}/consumers"]
            EP_H["GET /healthz"]
            EP_R["GET /readyz"]
            MW["Middleware<br/>CORS · Error Handling · Request Logging"]
        end
        
        subgraph "Service Layer"
            QSS["QueueStatsService"]
            HS["HealthService"]
            MC["IMemoryCache<br/>(1s TTL)"]
        end
        
        subgraph "Integration Layer"
            IRMC["«interface»<br/>IRabbitMqManagementClient"]
            RMC["RabbitMqManagementClient"]
        end
    end
    
    EXT["RabbitMQ Management API<br/>http://host:15672/api/"]
    
    EP_Q --> QSS
    EP_C --> QSS
    EP_H --> HS
    EP_R --> HS
    QSS --> MC
    QSS --> IRMC
    HS --> IRMC
    IRMC -.-> RMC
    RMC --> EXT
    MW --> EP_Q
    MW --> EP_C
    MW --> EP_H
    MW --> EP_R
    
    style IRMC stroke-dasharray: 5 5
    style EXT fill:#f9f,stroke:#333
```

---

## 2. Sequence Diagrams

### 2.1 GET /api/queues — Queue Statistics (US-09)

```mermaid
sequenceDiagram
    participant FE as Frontend
    participant API as API Endpoint
    participant SVC as QueueStatsService
    participant Cache as IMemoryCache
    participant Client as RabbitMqManagementClient
    participant RMQ as RabbitMQ Mgmt API

    FE->>API: GET /api/queues
    API->>SVC: GetAllQueuesAsync()
    SVC->>Cache: TryGetValue("queues")
    
    alt Cache Hit
        Cache-->>SVC: cached QueueStatsResponse
        SVC-->>API: QueueStatsResponse
    else Cache Miss
        Cache-->>SVC: null
        SVC->>Client: GetQueuesAsync()
        Client->>RMQ: GET /api/queues
        RMQ-->>Client: JSON array of queues
        Client-->>SVC: List<QueueInfo>
        SVC->>SVC: Build QueueStatsResponse with fetchedAt
        SVC->>Cache: Set("queues", response, 1s TTL)
        SVC-->>API: QueueStatsResponse
    end
    
    API-->>FE: 200 OK (JSON)
```

### 2.2 GET /api/queues/{name}/consumers — Consumer Details (US-10)

```mermaid
sequenceDiagram
    participant FE as Frontend
    participant API as API Endpoint
    participant SVC as QueueStatsService
    participant Client as RabbitMqManagementClient
    participant RMQ as RabbitMQ Mgmt API

    FE->>API: GET /api/queues/{name}/consumers
    API->>SVC: GetConsumersForQueueAsync(name)
    SVC->>Client: GetConsumersAsync(name)
    Client->>RMQ: GET /api/queues/{name}
    
    alt Queue Exists
        RMQ-->>Client: JSON with consumer_details
        Client-->>SVC: List<ConsumerInfo>
        SVC->>SVC: Build ConsumerListResponse
        SVC-->>API: ConsumerListResponse
        API-->>FE: 200 OK (JSON)
    else Queue Not Found
        RMQ-->>Client: 404 Not Found
        Client-->>SVC: throws NotFoundException
        SVC-->>API: throws NotFoundException
        API-->>FE: 404 { error: "Queue not found" }
    end
```

### 2.3 Readiness Probe (US-11)

```mermaid
sequenceDiagram
    participant K8s as Kubernetes
    participant API as API Endpoint
    participant HS as HealthService
    participant Client as RabbitMqManagementClient
    participant RMQ as RabbitMQ Mgmt API

    K8s->>API: GET /readyz
    API->>HS: GetReadinessAsync()
    HS->>Client: CheckConnectivityAsync()
    Client->>RMQ: GET /api/overview (timeout: 3s)
    
    alt RabbitMQ Reachable
        RMQ-->>Client: 200 OK
        Client-->>HS: true
        HS-->>API: HealthResult { status: "ready" }
        API-->>K8s: 200 OK
    else RabbitMQ Unreachable
        RMQ--xClient: timeout / connection refused
        Client-->>HS: false
        HS-->>API: HealthResult { status: "not_ready", reason: "..." }
        API-->>K8s: 503 Service Unavailable
    end
```

---

## 3. Class Diagram

```mermaid
classDiagram
    class QueueInfo {
        +string Name
        +int MessagesReady
        +int MessagesUnacknowledged
        +int MessagesTotal
        +double PublishRate
        +double DeliverRate
        +int ConsumerCount
        +string State
    }

    class ConsumerInfo {
        +string ConsumerTag
        +string PeerHost
        +int PeerPort
        +int PrefetchCount
        +bool AckRequired
    }

    class QueueStatsResponse {
        +DateTime FetchedAt
        +List~QueueInfo~ Queues
    }

    class ConsumerListResponse {
        +string Queue
        +List~ConsumerInfo~ Consumers
    }

    class HealthResult {
        +string Status
        +string? Reason
    }

    class IRabbitMqManagementClient {
        <<interface>>
        +GetQueuesAsync() Task~List~QueueInfo~~
        +GetConsumersAsync(queueName: string) Task~List~ConsumerInfo~~
        +CheckConnectivityAsync() Task~bool~
    }

    class RabbitMqManagementClient {
        -HttpClient _httpClient
        -string _baseUrl
        -string _username
        -string _password
        +GetQueuesAsync() Task~List~QueueInfo~~
        +GetConsumersAsync(queueName: string) Task~List~ConsumerInfo~~
        +CheckConnectivityAsync() Task~bool~
    }

    class QueueStatsService {
        -IRabbitMqManagementClient _client
        -IMemoryCache _cache
        -TimeSpan _cacheTtl
        +GetAllQueuesAsync() Task~QueueStatsResponse~
        +GetConsumersForQueueAsync(queueName: string) Task~ConsumerListResponse~
    }

    class HealthService {
        -IRabbitMqManagementClient _client
        +GetLivenessAsync() Task~HealthResult~
        +GetReadinessAsync() Task~HealthResult~
    }

    IRabbitMqManagementClient <|.. RabbitMqManagementClient : implements
    QueueStatsService --> IRabbitMqManagementClient : uses
    QueueStatsService --> QueueStatsResponse : returns
    QueueStatsService --> ConsumerListResponse : returns
    HealthService --> IRabbitMqManagementClient : uses
    HealthService --> HealthResult : returns
    QueueStatsResponse --> QueueInfo : contains
    ConsumerListResponse --> ConsumerInfo : contains
    RabbitMqManagementClient --> QueueInfo : creates
    RabbitMqManagementClient --> ConsumerInfo : creates
```

---

## 4. Deployment Diagram

```mermaid
graph LR
    subgraph "Kubernetes Cluster"
        subgraph "rabbitmq-demo namespace"
            subgraph "Dashboard Pod"
                BE["Dashboard Backend<br/>.NET 8 · Port 5000"]
                FE["Static React SPA<br/>served by Kestrel"]
            end
            
            subgraph "StatefulSet Pods"
                P0["subscriber-0"]
                P1["subscriber-1"]
                P2["subscriber-2"]
            end
            
            SVC_D["dashboard-svc<br/>ClusterIP :80 → :5000"]
            SVC_R["rabbitmq-svc<br/>:5672 · :15672"]
            RMQ["RabbitMQ<br/>3.12-management"]
        end
    end
    
    Browser["Browser"] -->|HTTP| SVC_D
    SVC_D --> BE
    BE -->|"HTTP :15672<br/>Management API"| RMQ
    P0 -->|"AMQP :5672"| RMQ
    P1 -->|"AMQP :5672"| RMQ
    P2 -->|"AMQP :5672"| RMQ
    SVC_R --> RMQ
```

---

## 5. Architecture Decision Records (ADRs)

### ADR-001: Use .NET 8 Minimal API (not Controllers)

| Field | Value |
|-------|-------|
| **Status** | Proposed |
| **Context** | The backend has only 4 endpoints. Full MVC controller pattern adds unnecessary ceremony. |
| **Decision** | Use .NET 8 Minimal API with `MapGet()` route handlers. |
| **Consequences** | Less boilerplate, faster startup. Slightly less familiar to teams used to controllers. OpenAPI support via `WithOpenApi()`. |

### ADR-002: Cache-Through Pattern with IMemoryCache

| Field | Value |
|-------|-------|
| **Status** | Proposed |
| **Context** | Frontend polls every 1-5s. Hitting RabbitMQ Management API on every request risks rate limiting and added load (R1, R3). |
| **Decision** | Use `IMemoryCache` with 1-second TTL in `QueueStatsService`. Multiple concurrent frontend requests within the same second share one upstream call. |
| **Consequences** | Data freshness capped at 1s worst case. Acceptable given 5s default refresh. No distributed cache needed (single replica). |
| **Alternatives Rejected** | Redis (overkill for single replica), no caching (risk R1/R3). |

### ADR-003: Interface Abstraction for Data Source (Interoperability NFR)

| Field | Value |
|-------|-------|
| **Status** | Proposed |
| **Context** | Interoperability NFR requires the ability to swap data sources in the future (e.g., Prometheus exporter). |
| **Decision** | Define `IRabbitMqManagementClient` interface. Inject via DI. Current implementation uses RabbitMQ Management HTTP API. |
| **Consequences** | Future data sources only need to implement the interface. No changes to service or API layers. |

### ADR-004: Serve React SPA from Kestrel (Single Container)

| Field | Value |
|-------|-------|
| **Status** | Proposed |
| **Context** | Need to serve both the React frontend and .NET API. Options: (a) two containers + nginx, (b) single container with Kestrel serving static files + API. |
| **Decision** | Single container. Build React into `wwwroot/`, Kestrel serves static files via `UseStaticFiles()` and SPA fallback. API routes prefixed with `/api/`. |
| **Consequences** | Simpler deployment (1 pod, 1 image). No need for separate frontend service or reverse proxy. Scales as single unit. |

### ADR-005: Error Handling Strategy

| Field | Value |
|-------|-------|
| **Status** | Proposed |
| **Context** | Backend proxies an external API. Failures must be graceful (Availability NFR). |
| **Decision** | Global exception handler middleware returns structured JSON errors. `RabbitMqManagementClient` wraps HTTP failures in typed exceptions. `/api/queues` returns 503 when RabbitMQ is unreachable. |
| **Consequences** | Frontend receives consistent error shapes. No stack traces leaked. |

---

## 6. Configuration Model

```mermaid
graph TD
    subgraph "Configuration Sources"
        ENV["Environment Variables"]
        APS["appsettings.json"]
        HLM["Helm values.yaml"]
    end
    
    subgraph "Configuration Shape"
        RC["RabbitMq:ManagementUrl<br/>RabbitMq:Username<br/>RabbitMq:Password"]
        CC["Cache:TtlSeconds"]
        SC["Server:Port"]
    end
    
    ENV --> RC
    ENV --> CC
    ENV --> SC
    APS --> RC
    APS --> CC
    APS --> SC
    HLM -->|"injected as ENV"| ENV
```

| Config Key | Env Variable | Default | Description |
|------------|-------------|---------|-------------|
| `RabbitMq:ManagementUrl` | `RABBITMQ_MANAGEMENT_URL` | `http://localhost:15672` | RabbitMQ Management API base URL |
| `RabbitMq:Username` | `RABBITMQ_USERNAME` | `guest` | Management API username |
| `RabbitMq:Password` | `RABBITMQ_PASSWORD` | `guest` | Management API password |
| `Cache:TtlSeconds` | `CACHE_TTL_SECONDS` | `1` | Response cache duration |
| `Server:Port` | `ASPNETCORE_URLS` | `http://+:5000` | Backend listen port |

---

## 7. Error Handling Flow

```mermaid
flowchart TD
    REQ["Incoming Request"] --> MW["Error Handling Middleware"]
    MW --> ROUTE["Route Handler"]
    ROUTE --> SVC["Service Layer"]
    SVC --> CLIENT["RabbitMqManagementClient"]
    CLIENT --> RMQ["RabbitMQ API"]
    
    RMQ -->|"Success"| CLIENT
    CLIENT -->|"Success"| SVC
    SVC -->|"Success"| ROUTE
    ROUTE -->|"200 OK"| RES["Response"]
    
    RMQ -->|"404"| CLIENT
    CLIENT -->|"NotFoundException"| SVC
    SVC -->|"NotFoundException"| MW
    MW -->|"404 JSON"| RES
    
    RMQ -->|"Timeout/Error"| CLIENT
    CLIENT -->|"ServiceUnavailableException"| SVC
    SVC -->|"ServiceUnavailableException"| MW
    MW -->|"503 JSON"| RES
    
    CLIENT -->|"Unexpected Error"| MW
    MW -->|"500 JSON<br/>(no stack trace)"| RES
```

---

## 8. Project Structure (Proposed)

```
dashboard-api/
├── DashboardApi.csproj
├── Program.cs                         # App bootstrap, DI, route mapping
├── appsettings.json                   # Default configuration
├── Models/
│   ├── QueueInfo.cs                   # Queue data model
│   ├── ConsumerInfo.cs                # Consumer data model
│   ├── QueueStatsResponse.cs          # API response model
│   ├── ConsumerListResponse.cs        # API response model
│   └── HealthResult.cs                # Health check response
├── Services/
│   ├── IRabbitMqManagementClient.cs   # Interface (Interoperability)
│   ├── RabbitMqManagementClient.cs    # RabbitMQ HTTP API implementation
│   ├── QueueStatsService.cs           # Business logic + caching
│   └── HealthService.cs               # Health checks
├── Middleware/
│   └── ErrorHandlingMiddleware.cs     # Global error handler
├── Configuration/
│   └── RabbitMqOptions.cs             # Strongly-typed config
└── wwwroot/                           # React SPA build output (Unit 2)
```
