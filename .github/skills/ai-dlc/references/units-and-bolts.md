# Units and Bolts — AI-DLC Building Blocks

## What is a Unit?

A **Unit** is an independently buildable, cohesive module with clear boundaries. Units are identified during Inception via cohesion/coupling analysis.

### Unit Types

| Type | Purpose | Examples |
|------|---------|----------|
| **Feature Unit** | Delivers user-facing functionality | Backend API, Frontend SPA |
| **Deployment Unit** | Packages and deploys feature units | Dockerfile, Helm chart, K8s manifests |
| **Integration Unit** | Validates cross-unit contracts | API contract tests, E2E tests |

### Unit Boundaries Checklist

- [ ] Each unit has a single, clear responsibility
- [ ] Units communicate through defined contracts (API specs, shared models)
- [ ] A unit can be built and tested independently
- [ ] A unit can be assigned to a single construction phase

### The Deployment Unit

**Every project MUST have a Deployment Unit.** This is not optional and not a minor afterthought.

The Deployment Unit covers:
1. **Environment Discovery** — What exists in the target environment
2. **Containerization** — How to package the application
3. **Distribution** — How to get the image to the runtime
4. **Orchestration** — K8s manifests, Helm charts, service configuration
5. **Networking** — How users reach the service
6. **Verification** — Proving it works end-to-end

---

## What is a Bolt?

A **Bolt** is the smallest independently verifiable increment of work within a unit. Think of it as a single "commit-worthy" change.

### Bolt Properties

| Property | Description |
|----------|-------------|
| **Scope** | What files/components are created or changed |
| **Inputs** | What must exist before this bolt starts |
| **Outputs** | What artifacts are produced |
| **Verification** | How to confirm the bolt is complete and correct |
| **Gate** | Human approval checkpoint |

### Bolt Size Guidelines

- **Too small**: Changing a single import statement
- **Right size**: Adding an API endpoint with its service method and test
- **Too large**: Building the entire backend in one bolt

### Verification Rules

1. **Use production build commands** — If the CI runs `npm run build`, use that, not `npx tsc --noEmit`
2. **Run all tests** — Not just the new ones
3. **Check for warnings** — Treat `noUnusedLocals` and similar strictness settings seriously
4. **Build the container** — Don't just check the code compiles
5. **Test the deployment** — Don't just apply manifests, verify the pod is Ready and responding

### Bolt Sequencing

Bolts within a unit are ordered by dependency:

```
Bolt 1: Scaffold + models (no dependencies)
   ↓
Bolt 2: Service layer (depends on models)
   ↓
Bolt 3: API endpoints (depends on services)
   ↓
Bolt 4: Tests + verification (depends on all above)
```

For the Deployment Unit:

```
Bolt D.1: Environment Discovery (no dependencies)
   ↓
Bolt D.2: Containerization (depends on feature units being built)
   ↓
Bolt D.3: Image Distribution (depends on container image)
   ↓
Bolt D.4: Manifest Generation (depends on discovery + image)
   ↓
Bolt D.5: Deploy & Verify (depends on all above)
```
