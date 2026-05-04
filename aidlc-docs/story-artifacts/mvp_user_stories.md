# MVP User Stories — Queue Health Monitoring Dashboard

---

## US-01: View All Queues Overview
**As a** DevOps engineer,
**I want to** see a list of all RabbitMQ queues on the dashboard,
**So that** I can quickly assess the overall state of the messaging system.

### Acceptance Criteria
- [ ] Dashboard displays all queues from the connected RabbitMQ instance
- [ ] Each queue shows: name, message count (ready + unacked), consumer count, state
- [ ] Queues are sorted alphabetically by default
- [ ] Empty state shown when no queues exist
- [ ] Data refreshes automatically at a configurable interval (default 5s)

---

## US-02: View Queue Depth in Real-Time
**As a** DevOps engineer,
**I want to** see the current message depth for each queue,
**So that** I can identify queues that are backing up and need attention.

### Acceptance Criteria
- [ ] Each queue card displays messages ready, messages unacknowledged, and total
- [ ] Visual indicator (color coding) when queue depth exceeds configurable thresholds (warning/critical)
- [ ] Warning threshold default: 100 messages; Critical threshold default: 1000 messages
- [ ] Thresholds are configurable via the UI or environment variables

---

## US-03: View Message Rates
**As a** developer,
**I want to** see the publish and consume rates for each queue,
**So that** I can understand message throughput and detect bottlenecks.

### Acceptance Criteria
- [ ] Each queue displays: publish rate (msg/s), deliver/consume rate (msg/s)
- [ ] Rates shown as numeric values and a mini sparkline (last 60 data points)
- [ ] Rate of 0 msg/s for >30s on a non-empty queue triggers a visual warning
- [ ] Rates update in sync with the global refresh interval

---

## US-04: View Consumer Health Status
**As a** DevOps engineer,
**I want to** see the health status of each consumer (subscriber pod) connected to a queue,
**So that** I can detect disconnected or struggling consumers.

### Acceptance Criteria
- [ ] For each queue, display list of connected consumers with: consumer tag, channel, prefetch count, acknowledgement mode
- [ ] Consumers shown with status: connected (green), idle (yellow), disconnected (red)
- [ ] A queue with 0 consumers shows a prominent "No Consumers" warning
- [ ] Consumer list is expandable/collapsible per queue

---

## US-05: View Pod-to-Queue Mapping
**As a** developer,
**I want to** see which StatefulSet pod is consuming from which queue,
**So that** I can trace issues to specific pods.

### Acceptance Criteria
- [ ] Dashboard shows pod name → queue name mapping derived from consumer tags
- [ ] Pod ordinal index is visually highlighted (e.g., subscriber-0, subscriber-1, subscriber-2)
- [ ] Clicking a pod name shows its consumer details (channel, prefetch, ack mode)

---

## US-06: Dashboard Auto-Refresh
**As a** user,
**I want** the dashboard to auto-refresh data at a configurable interval,
**So that** I always see current state without manual action.

### Acceptance Criteria
- [ ] Default refresh interval: 5 seconds
- [ ] User can change interval via dropdown (1s, 2s, 5s, 10s, 30s, 60s)
- [ ] User can pause/resume auto-refresh
- [ ] Last-updated timestamp displayed prominently
- [ ] Visual indicator shows when a refresh is in progress

---

## US-07: Dashboard Dark Mode
**As a** user,
**I want to** toggle between light and dark themes,
**So that** I can use the dashboard comfortably in different environments.

### Acceptance Criteria
- [ ] Theme toggle button in the header
- [ ] Dark mode uses high-contrast colors suitable for monitoring screens
- [ ] Theme preference persisted in browser localStorage
- [ ] All components (cards, charts, tables) render correctly in both themes

---

## US-08: Responsive Layout
**As a** user,
**I want** the dashboard to work on desktop and mobile devices,
**So that** I can check queue health from any device.

### Acceptance Criteria
- [ ] Desktop: multi-column grid layout for queue cards
- [ ] Tablet: 2-column layout
- [ ] Mobile: single-column stacked layout
- [ ] All interactive elements are touch-friendly on mobile
- [ ] No horizontal scrolling on any viewport

---

## US-09: Backend API — Queue Statistics Endpoint
**As a** frontend application,
**I want** an API endpoint that returns queue statistics,
**So that** I can display real-time queue data on the dashboard.

### Acceptance Criteria
- [ ] `GET /api/queues` returns list of all queues with: name, messages_ready, messages_unacknowledged, message_stats (publish_rate, deliver_rate), consumers, state
- [ ] Response is JSON with consistent schema
- [ ] API proxies and aggregates data from RabbitMQ Management API
- [ ] Response includes `fetched_at` timestamp
- [ ] Response cached for 1s to avoid hammering RabbitMQ Management API
- [ ] Returns HTTP 503 with meaningful error when RabbitMQ is unreachable

---

## US-10: Backend API — Consumer Details Endpoint
**As a** frontend application,
**I want** an API endpoint that returns consumer details for a specific queue,
**So that** I can display consumer health information.

### Acceptance Criteria
- [ ] `GET /api/queues/{queueName}/consumers` returns list of consumers with: consumer_tag, channel_details, prefetch_count, ack_required
- [ ] Response is JSON with consistent schema
- [ ] Returns empty array when no consumers connected
- [ ] Returns HTTP 404 when queue does not exist

---

## US-11: Backend API — Health Check Endpoint
**As a** Kubernetes cluster,
**I want** a health check endpoint on the dashboard backend,
**So that** liveness and readiness probes can verify the service is operational.

### Acceptance Criteria
- [ ] `GET /healthz` returns HTTP 200 when service is healthy
- [ ] `GET /readyz` returns HTTP 200 when RabbitMQ Management API is reachable, HTTP 503 otherwise
- [ ] Responses include JSON body with status and optional details

---

## Non-Functional Requirements (NFRs)

| Category | Requirement |
|----------|------------|
| **Performance** | API response time < 500ms p95; Dashboard initial load < 2s |
| **Refresh Rate** | Data freshness within 5s (configurable down to 1s) |
| **Availability** | Dashboard degrades gracefully when RabbitMQ Management API is unavailable |
| **Security** | No authentication (internal cluster only); no sensitive data exposed in API |
| **Scalability** | Single replica sufficient; stateless design allows horizontal scaling if needed |
| **Maintainability** | Clean separation between frontend and backend; API contract documented via OpenAPI spec; code follows consistent conventions with automated linting; modular component architecture allowing independent updates |
| **Interoperability** | Backend exposes standard REST/JSON API consumable by any client; API follows OpenAPI 3.0 specification; RabbitMQ Management API integration abstracted behind a service layer to support alternative data sources (e.g., Prometheus) in the future |
| **Compatibility** | Chrome, Firefox, Safari, Edge (latest 2 versions); mobile browsers |
| **Accessibility** | Color-coded indicators supplemented with icons/text for color-blind users |

---

## Risk Register

| ID | Risk | Likelihood | Impact | Mitigation |
|----|------|-----------|--------|------------|
| R1 | RabbitMQ Management API rate limiting under heavy polling | Medium | High | Configurable poll interval, server-side response caching (1s TTL) |
| R2 | Stale data displayed during network partition | Medium | Medium | Show last-updated timestamp, visual staleness warning after 15s |
| R3 | Dashboard adds significant load to RabbitMQ | Low | Medium | Aggregate API calls, cache responses, single polling source |
| R4 | Consumer tag format changes breaking pod name extraction | Low | Low | Configurable consumer tag parsing pattern |
| R5 | Large number of queues degrading dashboard performance | Low | Medium | Virtualized list rendering, pagination for >50 queues |
