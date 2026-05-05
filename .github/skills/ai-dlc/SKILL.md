---
name: ai-dlc
description: 'AI-DLC (AI-Driven Development Lifecycle by Raja SP). Use when: building new features, creating applications, planning development work, running AI-DLC methodology, inception phase, construction phase, operations phase, mob elaboration, bolt-by-bolt construction, deployment planning, containerization, Helm charts, Kubernetes deployment. Orchestrates human-in-the-loop accelerated development across 6 stages: Inception → Construction (per unit) → Operations.'
argument-hint: 'Describe the feature or capability to build using AI-DLC'
---

# AI-DLC — AI-Driven Development Lifecycle

> **Methodology by Raja SP** — Accelerate development while keeping humans accountable for every decision.

## Core Philosophy

AI-DLC balances **speed** (AI generates code fast) with **understanding** (humans approve every change). The human stays in the loop not as a bottleneck, but as the **accountable decision-maker** who understands and owns every work product.

### Guiding Principles

| Principle | Meaning |
|-----------|---------|
| **Systems Thinking** | Every component exists in a system — understand the whole before building parts |
| **Architectural Clarity** | Make technology decisions explicit, documented, and traceable |
| **Design Thinking** | Start from user needs, decompose into buildable units, validate continuously |
| **Software Quality** | Tests, probes, error handling — quality is built in, not bolted on |
| **Human Accountability** | AI proposes, human approves — every bolt gets explicit sign-off |
| **Progressive Elaboration** | Plan → elaborate → build → verify, with feedback loops at every stage |

---

## Stage Overview

```
┌─────────────────────────────────────────────────────────────────┐
│ Stage 1: INCEPTION (Mob Elaboration)                            │
│   Intent → Stories → NFRs → Risks → Units → Bolts              │
├─────────────────────────────────────────────────────────────────┤
│ Stage 2–N: CONSTRUCTION (per Unit)                              │
│   Domain Design → Logical Design → Code Gen → Tests → Verify   │
│   (each bolt = human-approved increment)                        │
├─────────────────────────────────────────────────────────────────┤
│ Stage N+1: CONSTRUCTION — Deployment Unit                       │
│   Environment Discovery → Containerization → Manifests → Deploy │
├─────────────────────────────────────────────────────────────────┤
│ Stage N+2: OPERATIONS                                           │
│   Deploy → Verify → Observe → Document                          │
└─────────────────────────────────────────────────────────────────┘
```

---

## Stage 1: Inception Phase (Mob Elaboration)

**Goal:** Transform a vague intent into a fully elaborated, buildable plan.

### Step 1.1 — Capture Intent
- Ask the user to describe what they want to build in 1-3 sentences
- Identify target users, business value, and success criteria
- **GATE: Present intent summary → human approves**

### Step 1.2 — Elaborate User Stories
- Generate user stories with acceptance criteria (Given/When/Then)
- Include both functional and non-functional requirements (NFRs)
- Cover: performance, security, observability, accessibility
- **GATE: Present stories → human approves each story**

### Step 1.3 — Technology Decisions
- Propose technology choices with rationale
- Document as a Technology Decisions table (Component | Choice | Rationale)
- Consider constraints: existing codebase, team skills, infrastructure
- **GATE: Present tech decisions → human approves**

### Step 1.4 — Risk Identification
- Identify technical, operational, and integration risks
- Propose mitigations for each
- **GATE: Present risk register → human acknowledges**

### Step 1.5 — Unit Decomposition
- Decompose stories into independently buildable **Units** (see [units reference](./references/units-and-bolts.md))
- Perform cohesion/coupling analysis to validate boundaries
- Define integration contracts between units
- **CRITICAL: Always include a Deployment Unit** — see Step 1.6
- **GATE: Present unit decomposition → human approves boundaries**

### Step 1.6 — Deployment Unit Planning
> **Lesson learned:** Deployment is NOT a trivial afterthought. It requires its own unit with full elaboration.

The Deployment Unit MUST include these bolts:

| Bolt | Activity | Why It Matters |
|------|----------|----------------|
| **Environment Discovery** | Probe target cluster: namespaces, existing services, DNS names, ports, TLS config, credentials, path prefixes, available build tools, disk space, registry availability | Avoids deployment-time surprises (wrong ports, HTTPS vs HTTP, path prefixes like `/rabbit`, self-signed certs) |
| **Containerization** | Dockerfile (multi-stage or runtime-only), build tool selection (docker/buildah/podman/kaniko), image tagging strategy | Must account for what's actually available on the target machine |
| **Manifest Generation** | K8s Deployment, Service, ConfigMap, Secret — with correct env vars pointing to actual discovered endpoints | Config must match reality, not assumptions |
| **Helm Integration** | Values, templates, conditionals — chart must render cleanly | Helm upgrade must not fail on immutable resources |
| **Networking** | Service type (ClusterIP/NodePort/LoadBalancer), port mapping, firewall rules, ingress | Users need to actually reach the service |
| **Verification** | Pod status, probe health, API responses, end-to-end connectivity from outside the cluster | Deployment isn't done until verified from the user's perspective |

### Step 1.7 — Bolt Planning (per Unit)
- Define **Bolts** (small, independently verifiable increments) for each unit
- Each bolt has: scope, inputs, outputs, verification criteria
- **Verification must use the actual build command** (e.g., `npm run build`, not `tsc --noEmit` separately)
- **GATE: Present bolt plan → human approves**

### Inception Artifacts
Save all artifacts under `aidlc-docs/`:
```
aidlc-docs/
├── plans/
│   ├── level1_plan.md          # Master plan with all stages
│   ├── user_stories_plan.md    # Stories + acceptance criteria
│   └── units_plan.md           # Unit decomposition + bolt schedule
├── design-artifacts/
│   ├── units_decomposition.md  # Cohesion/coupling analysis
│   └── unit{N}_*.md            # Per-unit design docs
├── requirements/
│   └── nfrs.md                 # Non-functional requirements
└── prompts.md                  # Key prompts used (for reproducibility)
```

---

## Stage 2–N: Construction Phase (per Unit)

**Goal:** Build each unit bolt-by-bolt with human approval at every step.

### Construction Workflow (per Bolt)

```
┌──────────────────────────────────────────┐
│  1. PRESENT bolt scope to human          │
│  2. GENERATE code / config / tests       │
│  3. VERIFY (build, test, lint)           │
│  4. PRESENT diff summary to human        │
│  5. GATE: Human approves or requests     │
│     changes                              │
│  6. Mark bolt complete, move to next     │
└──────────────────────────────────────────┘
```

### Per-Unit Steps

#### Step C.1 — Domain Design
- Entity/model identification
- Relationship mapping
- **GATE: Present domain model → human approves**

#### Step C.2 — Logical Design
- Architecture patterns (e.g., cache-through, middleware pipeline)
- API design, data flow, error handling strategy
- **Produce ADRs** (Architecture Decision Records) for non-obvious choices
- **GATE: Present logical design → human approves**

#### Step C.3 — Code Generation (Bolt-by-Bolt)
For each bolt:
1. State what will be created/changed
2. Generate the code
3. **Run the actual build command** — not a subset of it
4. **Run tests**
5. Present summary: files changed, test results, any warnings
6. **GATE: Human reviews and approves**

#### Step C.4 — Verification Gate
After all bolts in a unit are complete:
- Full build passes
- All tests pass
- No lint warnings
- **Use production build commands** (e.g., `npm run build` not `npx tsc --noEmit`)
- **GATE: Human confirms unit is complete**

### Construction — Deployment Unit

The Deployment Unit follows the same bolt-by-bolt pattern but with infrastructure-specific activities:

#### Bolt D.1 — Environment Discovery
```
Probe and document:
- [ ] Target cluster type and version (microk8s/k3s/EKS/GKE/etc.)
- [ ] Available namespaces and where related services live
- [ ] Service DNS names, ports, and protocols (HTTP vs HTTPS)
- [ ] TLS configuration (self-signed certs? path prefixes?)
- [ ] Credentials (from existing secrets, Helm values, etc.)
- [ ] Available build tools (docker/buildah/podman)
- [ ] Container registry (local registry addon? ECR? ACR?)
- [ ] Disk space on build machine (root vs /home partitions)
- [ ] SDK/runtime availability (dotnet, node, npm)
```
**GATE: Present discovery findings → human confirms accuracy**

#### Bolt D.2 — Containerization
- Choose build tool based on what's available
- Create Dockerfile appropriate for the environment
- Build image and verify size
- **GATE: Image builds successfully → human approves**

#### Bolt D.3 — Image Distribution
- Import/push image to target registry or containerd
- Tag appropriately for K8s image pull policy
- **GATE: Image available in target runtime → human confirms**

#### Bolt D.4 — Manifest Generation
- Generate K8s manifests or Helm templates using **actual discovered values**
- Environment variables must point to **real endpoints** (not placeholders)
- Include health probes, resource limits, security context
- **GATE: `helm template` or `kubectl apply --dry-run` passes → human reviews**

#### Bolt D.5 — Deploy & Verify
- Apply manifests / Helm install
- Watch pod status until Ready
- Test health endpoints from inside the cluster
- Test connectivity from outside (port-forward, NodePort, Ingress)
- **GATE: Dashboard/service accessible and returning real data → human confirms**

---

## Stage N+1: Operations Phase

**Goal:** Ensure the deployed system is observable, documented, and maintainable.

### Step O.1 — Observability
- Health endpoints responding
- Logging configured
- Metrics exposure (if applicable)
- **GATE: Human confirms observability is sufficient**

### Step O.2 — Documentation
- Update README with deployment instructions
- Document access URLs, credentials, architecture
- Record lessons learned
- **GATE: Human reviews documentation**

---

## Human-in-the-Loop Protocol

Every **GATE** follows this pattern:

1. **AI presents** a clear summary of what was done and what artifacts were produced
2. **AI asks** "Do you approve?" or "Any changes needed?"
3. **Human responds** with one of:
   - ✅ Approve — proceed to next step
   - 🔄 Revise — AI adjusts based on feedback
   - ❌ Reject — AI proposes alternative approach
   - ❓ Explain — AI provides deeper rationale

### What NOT to Do
- Do NOT skip gates to move faster
- Do NOT batch multiple bolts without individual approval
- Do NOT use different verification commands than what production uses
- Do NOT assume environment details — always discover first

---

## Lessons Learned (Built into the Methodology)

These are real issues encountered in practice and now embedded as checks:

| Issue | Root Cause | Prevention |
|-------|-----------|------------|
| Build passes in bolt but fails in CI | Used `tsc --noEmit` instead of `npm run build` (different tsconfig) | Always use the **exact production build command** for verification |
| Wrong RabbitMQ port at deploy time | Assumed HTTP/15672, actual was HTTPS/15671 with path prefix | **Environment Discovery bolt** before writing any manifests |
| `ErrImageNeverPull` in K8s | Image tag didn't match containerd's resolved name | Tag with `docker.io/library/` prefix for short names |
| Helm upgrade fails on Job | Jobs are immutable in K8s | Delete completed Jobs before upgrade, or use `helm.sh/hook-delete-policy` |
| Out of disk space during build | Root filesystem at 97%, build tools default to `/var/lib` | Check disk space in discovery, redirect storage to available partition |
| Self-signed TLS cert rejection | .NET HttpClient validates certs by default | Discover TLS config during environment probing |
| Port not accessible externally | NodePort range 30000-32767, org firewall restrictions | Discover accessible ports during environment probing |

---

## Guardrails

At every gate, apply the guardrail checks from the [guardrails reference](./references/guardrails.md). The essential rules (always loaded) are in `copilot-instructions.md`. The detailed checklists for security, quality, scope, and data handling are in the reference document.

---

## Quick Start

When the user invokes this skill, follow this sequence:

1. **Ask**: "What do you want to build?" (capture intent)
2. **Run Stage 1** (Inception) with gates at each step
3. **Run Stage 2–N** (Construction) bolt-by-bolt with gates
4. **Run Operations** with verification gates
5. **Summarize**: What was built, how to access it, what to monitor
