# AI-DLC Guardrails Reference

> This document provides the detailed guardrail checklists referenced during AI-DLC execution.
> The essential guardrail rules are in `copilot-instructions.md` (always loaded).
> This reference is loaded on demand when the AI-DLC skill is active.

---

## Guardrail Categories

| Category | Purpose | Enforced At |
|----------|---------|-------------|
| **Process** | Ensure correct sequence and approvals | Every gate |
| **Behavioral** | Shape how AI communicates and acts | Every interaction |
| **Security** | Prevent vulnerabilities and data leaks | Every bolt gate |
| **Quality** | Maintain code and artifact standards | Every bolt gate |
| **Scope** | Limit what AI can touch | Before every action |
| **Data** | Protect sensitive information | Every artifact |

---

## Process Guardrails — Detailed Checklist

### Gate Discipline
- [ ] Every gate explicitly asks for approval — never assume silence is "yes"
- [ ] Never complete more than one bolt without stopping for approval
- [ ] Present verification evidence (build output, test results) before asking for approval
- [ ] If a gate is rejected twice on the same approach, propose a fundamentally different alternative

### Session Continuity
- [ ] If a conversation is interrupted mid-workflow, the AI must on resumption:
  1. State which stage/bolt was last completed
  2. State which gate was last approved
  3. Ask the team to confirm before proceeding
- [ ] All in-progress work is saved to `aidlc-docs/` so a new session can pick up

### Escalation
- [ ] If the AI cannot resolve a technical issue after 2 attempts, it must:
  1. Clearly state what was tried and why it failed
  2. Propose what human investigation is needed
  3. NOT keep trying different approaches silently

---

## Security Guardrails — Detailed Checklist

### At Every Bolt Gate, Check:

#### Secrets & Credentials
- [ ] No hardcoded passwords, API keys, tokens, or connection strings
- [ ] Secrets are loaded from environment variables, K8s Secrets, or a secrets manager
- [ ] No secrets in log output, error messages, or comments
- [ ] `.gitignore` covers any local config files that might contain secrets

#### Input Validation (OWASP Top 10)
- [ ] All external inputs are validated and sanitized
- [ ] SQL queries use parameterized queries or ORM — never string concatenation
- [ ] API endpoints validate request body schema
- [ ] File paths are validated to prevent path traversal
- [ ] Deserialization uses safe patterns (no arbitrary type resolution)

#### Dependencies
- [ ] New packages are from well-known, maintained sources
- [ ] No packages with known critical CVEs at time of addition
- [ ] Package versions are pinned (not floating `latest`)
- [ ] Minimal dependency principle — don't add a package for something trivially implementable

#### Network & TLS
- [ ] HTTPS is used for all external communication in production
- [ ] TLS certificate verification is NOT disabled in production code
- [ ] If TLS must be disabled for development, it is behind an explicit flag with a `// SECURITY: development only` comment
- [ ] Service-to-service communication within the cluster uses appropriate security context

#### Authentication & Authorization
- [ ] Endpoints that should be protected have authentication checks
- [ ] Authorization is checked — not just authentication (right user ≠ right permissions)
- [ ] No endpoints accidentally exposed without auth that should be protected

---

## Quality Guardrails — Detailed Checklist

### Code Quality
- [ ] Code follows the project's existing naming conventions and patterns
- [ ] No compiler warnings introduced
- [ ] No linter errors introduced
- [ ] Error handling is explicit — no empty catch blocks, no swallowing exceptions silently
- [ ] Logging follows the project's logging pattern (structured logging, appropriate levels)

### Test Quality
- [ ] Every code change has corresponding test changes
- [ ] Tests test behavior, not implementation details
- [ ] Tests use descriptive names that explain the scenario (e.g., `Should_ReturnEmpty_When_NoQueuesExist`)
- [ ] Tests include both happy path and error/edge cases
- [ ] Test assertions are specific — not just "doesn't throw"
- [ ] Mock/stub boundaries are at external dependencies, not internal methods

### Build Verification
- [ ] The exact production build command passes (e.g., `dotnet build`, `npm run build`)
- [ ] NOT a subset command (e.g., `tsc --noEmit` instead of `npm run build`)
- [ ] All tests pass — not just the new ones
- [ ] Build output is reviewed for warnings (not just errors)

### Architectural Quality
- [ ] New code follows existing architectural patterns in the codebase
- [ ] No circular dependencies introduced
- [ ] Separation of concerns maintained (e.g., no business logic in controllers)
- [ ] If a new pattern is introduced, it is documented in an ADR with rationale

---

## Scope Guardrails — Detailed Rules

### File Operations
| Action | Guardrail |
|--------|-----------|
| Create new file | Allowed within bolt scope. Declare in bolt plan. |
| Modify existing file | Allowed within bolt scope. Show diff at gate. |
| Delete file | **Requires explicit approval.** State why at gate. |
| Rename/move file | **Requires explicit approval.** May break imports. |
| Modify outside bolt scope | **Requires explicit approval.** Declare the out-of-scope change. |

### Terminal Operations
| Action | Guardrail |
|--------|-----------|
| Build commands | Allowed (`dotnet build`, `npm run build`, etc.) |
| Test commands | Allowed (`dotnet test`, `npm test`, etc.) |
| Read-only probes | Allowed (`kubectl get`, `helm list`, `df -h`, etc.) |
| Install packages | Declare first, get approval, then install |
| Destructive commands | **Never without explicit approval** |
| Git operations (commit, push) | **Never.** Human team handles Git. |

### Infrastructure Operations
| Action | Guardrail |
|--------|-----------|
| `kubectl apply` (create/update) | Allowed after dry-run and gate approval |
| `kubectl delete` (resource) | **Requires explicit approval** |
| `kubectl delete namespace` | **Never without explicit approval** |
| `helm install/upgrade` | Allowed after `helm template` review and gate approval |
| `helm uninstall` | **Never without explicit approval** |
| Registry operations (push/tag) | Allowed after gate approval |

---

## Data Guardrails — Detailed Rules

### What Constitutes Sensitive Data
- Patient data (names, IDs, medical records, diagnoses)
- Personally Identifiable Information (PII): names, emails, SSNs, addresses, phone numbers
- Protected Health Information (PHI): anything that could identify a patient + their health data
- Credentials: passwords, API keys, tokens, certificates, private keys
- Internal URLs: production hostnames, internal IPs, VPN endpoints

### Rules
- [ ] All test data uses synthetic/fictional values
- [ ] Example data in documentation uses obviously fake values (e.g., "Jane Doe", "test@example.com")
- [ ] Log statements never include sensitive fields — even at DEBUG level
- [ ] Error messages returned to clients never include stack traces or internal details in production
- [ ] Database seed scripts use synthetic data

---

## Behavioral Guardrails — Detailed Rules

### Honesty Protocol
- When uncertain, use explicit language:
  - ✅ "I believe X, but I'm not certain — please verify"
  - ✅ "I don't have enough context to answer this confidently"
  - ❌ Stating something as fact when you're extrapolating
- When a question is outside AI competence:
  - ✅ "This is a regulatory/medical/legal question that requires human expert judgment"
  - ❌ Providing a definitive answer on regulatory interpretation

### Conflict Resolution
- If the Mob gives contradictory instructions:
  1. State the contradiction clearly
  2. Ask the Mob to resolve it
  3. Do NOT pick one side silently
- If the Mob's instruction would violate a guardrail:
  1. State which guardrail would be violated
  2. Explain the risk
  3. Ask the Mob to confirm they want to override (they can — they own the decision)

### Learning Moments
- When introducing a design pattern the Mob may not know, briefly explain:
  - What the pattern is
  - Why it's appropriate here
  - What alternatives exist
- Keep explanations to 2-3 sentences — enough to understand, not a lecture
