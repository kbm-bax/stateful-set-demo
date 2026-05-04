# Unit 1 Backend — Domain Design Plan

## Objective
Design the component model for the Backend API Unit, modeling all components, attributes, behaviors, and interactions needed to implement US-09, US-10, US-11. No code generation yet.

## Steps

- [x] **Step 1: Identify domain components and their responsibilities**
  9 components identified: QueueInfo, ConsumerInfo, RabbitMqManagementClient, QueueStatsService, HealthService, 3 response models, API endpoints.

- [x] **Step 2: Define component attributes and behaviors**
  All attributes, types, and method signatures documented.

- [x] **Step 3: Model component interactions (dynamic model)**
  3 scenarios modeled: queue stats retrieval, consumer details, readiness probe.

- [x] **Step 4: Document the component model**
  Written to design-artifacts/unit1_component_model.md
