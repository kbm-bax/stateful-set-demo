# Day 0 Plan: Introducing AI-Driven Development to the Team

> **Purpose:** Day 0 is the foundational onboarding day. The goal is NOT to ship features — it is to establish shared mental models, align on prerogatives, and build confidence through hands-on practice.

---

## Agenda Overview

| # | Block | Duration | Format |
|---|-------|----------|--------|
| 1 | AI-Assisted Development Tooling | 60 min | Demo + Hands-on |
| 2 | Mob Programming | 45 min | Presentation + Live Session |
| 3 | Paradigm Shifts & Prerogatives | 45 min | Talk + Discussion |
| 4 | Skills, Agents & Open Spec | 45 min | Demo + Discussion |
| 5 | Baxter QMS & Software Safety | 45 min | Presentation + Mapping Exercise |
| 6 | AI-DLC Framework Walkthrough | 45 min | Presentation + Discussion |
| 7 | Hands-on: Full AI-DLC Session | 90 min | Live Mob Session |
| 8 | Retrospective & Next Steps | 30 min | Team Discussion |

**Total:** ~7 hours (full day with breaks)

---

## Block 1: Introduce AI-Assisted Development Tools (60 min)

### 1.1 VS Code as the AI-Native IDE (15 min)
- Why VS Code: extensions ecosystem, Copilot integration, agent mode, inline chat
- Key extensions: GitHub Copilot, Copilot Chat, Git Lens, relevant language extensions
- Tour of the Copilot UI surfaces: inline suggestions, chat panel, agent mode, edits mode

### 1.2 GitHub Copilot / Continue (20 min)
- **Code completion:** Tab-complete, multi-line suggestions, how to accept/reject/cycle
- **Inline chat:** Cmd+I for targeted edits, explain, fix, refactor
- **Chat panel:** Free-form conversation, `@workspace` for codebase context, `#file` references
- **Agent mode:** Autonomous multi-step task execution with tool use (terminal, file edit, search)
- **Continue (open-source alternative):** When and why you might use it alongside Copilot
- **Context management:** How to provide effective context to get better outputs
  - Keeping relevant files open
  - Using `#file`, `#selection`, `@workspace` effectively
  - Writing clear, specific prompts vs vague requests

### 1.3 Vibe Coding — Experience It (25 min)
- **What is vibe coding:** Describe intent in natural language → AI generates the implementation
- **When it works well:** Prototyping, boilerplate, well-understood patterns, CRUD, utilities
- **When it breaks down:** Complex domain logic, security-critical code, novel architecture
- **Hands-on exercise:** Each participant picks a small task:
  - "Create a REST endpoint that returns system uptime"
  - "Write a function that validates an email address"
  - "Create a React component that displays a sorted table"
- **Debrief:** What surprised you? What did the AI get wrong? How did you correct it?

### 1.4 Prompt Engineering Fundamentals (10 min — weave through demos)
- **Be specific:** "Add a retry with exponential backoff to the HTTP client" vs "make it more robust"
- **Provide context:** Include constraints, tech stack, existing patterns
- **Iterate:** First output is a draft — refine through follow-up prompts
- **Verify:** AI output requires the same review discipline as human-written code

---

## Block 2: Introduce Mob Programming (45 min)

### 2.1 What is Mob Programming? (15 min)
- The entire team working on the same thing, at the same time, on the same computer
- Why it works: knowledge sharing, real-time review, reduced rework, collective ownership
- How it maps to AI-DLC: AI is the Driver, Team is the Mob (Navigators)

### 2.2 Roles Explained (10 min)

| Role | Responsibility | In AI-DLC Context |
|------|---------------|-------------------|
| **Driver** | Types code, follows instructions from Navigator | AI (Copilot) — generates code, runs commands |
| **Navigator** | Directs the Driver with intent and strategy | Lead developer — guides the AI with prompts and decisions |
| **Mob** | Observes, asks questions, catches issues, suggests alternatives | Rest of the team — reviews AI output, raises concerns, approves gates |

- **Rotation cadence in traditional Mob:** Every 10-15 minutes, Navigator rotates
- **In AI-DLC Mob:** Navigator rotates, but Driver is always AI. Any team member can challenge AI output at any time.

### 2.3 Key Mob Programming Principles (5 min)
- **"For an idea to go from your head into the computer, it must go through someone else's hands"** — Llewellyn Falco
- Kindness, consideration, and respect
- Yes-and thinking: build on ideas rather than shooting them down
- Bias toward action: try it and learn, don't debate endlessly

### 2.4 Try Out a Mob Session (15 min)
- **Exercise:** Build a simple utility function as a Mob
  - Assign Navigator (rotates every 5 min), rest are Mob
  - Navigator directs the AI via Copilot Chat
  - Mob watches, challenges, and approves
  - Example task: "Build a function that takes a list of RabbitMQ queue names and returns the ones exceeding a depth threshold"
- **Debrief:** How did it feel? What was hard about navigating an AI? What would you do differently?

---

## Block 3: Paradigm Shifts & Prerogatives (45 min)

### 3.1 The Fundamental Shift (10 min)
- **Code generation is no longer the long pole in the tent**
  - Writing code was historically the bottleneck; now it can be generated in seconds
  - The new long poles are: **understanding the problem**, **designing the right solution**, **verifying correctness**, and **maintaining quality**
- **The value shifts from "writing code" to "making decisions"**
  - What to build, why, how it fits the system, what trade-offs to accept
  - AI accelerates execution, but judgment remains human

### 3.2 Primary Prerogatives (15 min)

#### Prerogative 1: Ensure Highest Quality in Deliverables
- Quality must be built in across ALL phases, not just code:
  - **User Needs:** Are we solving the right problem? AI can help explore edge cases and personas, but humans validate problem-market fit
  - **System Requirements:** AI can draft requirements, but completeness and correctness are human responsibilities
  - **Systems Thinking & Design:** AI can propose architectures, but humans must evaluate systemic impact (failure modes, scalability, maintainability)
  - **Architecture & Design:** AI-generated designs must be reviewed for SOLID principles, separation of concerns, and alignment with existing patterns
  - **Code Artifacts:** AI code must pass the same review bar as human code — tests, static analysis, security scanning
  - **Testing & Verification:** AI can generate tests, but humans must verify that the tests are actually testing the right things (not just achieving coverage)
  - **Validation:** Does the delivered system actually solve the user's problem?

#### Prerogative 2: Development Team Owns Delivery, Artifacts, and Outcomes
- **AI is NEVER responsible for decisions.** Period.
  - Every AI action must be: studied, understood, reviewed, vetted, verified, and approved by the Development Team
  - If an AI-generated artifact causes a defect, the team that approved it owns the defect
- **No unsolicited AI actions**
  - AI should not auto-commit, auto-deploy, auto-merge, or auto-modify without explicit human approval
  - Gate-based approval (as defined in AI-DLC) enforces this structurally
- **Traceability:** Every AI-generated artifact should be traceable to a human-approved decision

### 3.3 Secondary Prerogatives (10 min)

#### Learning & Skills Development
- When AI performs Systems Thinking, Architecture, and Design:
  - The team MUST use this as a **learning opportunity**
  - Ask: "Why did the AI choose this pattern?" "What alternatives exist?" "What are the trade-offs?"
  - Junior engineers especially benefit — they see expert-level design thinking in real-time
- Over time, the team should be able to **evaluate and challenge** AI proposals, not just rubber-stamp them

#### AI Artifacts Must Be: Reasonable, Explainable, Accountable
- **Reasonable:** Does the output make sense given the context? Would a competent engineer arrive at a similar conclusion?
- **Explainable:** Can the team articulate WHY each artifact exists and what problem it solves?
- **Accountable:** Is there a clear owner (human) for every artifact? Can we trace decisions back to approvals?

### 3.4 Tertiary Benefits (5 min)

#### Productivity Improvements
- Productivity is a **consequence**, not a goal
- Focus on quality → reduced rework → faster delivery (naturally)
- Premature focus on "going faster" leads to technical debt and quality erosion
- Metrics to track: defect escape rate, rework cycles, time-to-first-correct-implementation (not lines-of-code-per-hour)

### 3.5 Open Discussion (5 min)
- Team Q&A on prerogatives
- Surface concerns, anxieties, or skepticism — address them openly
- Common concerns to address proactively:
  - "Will AI replace my job?" → No. AI shifts your role from typist to decision-maker.
  - "Can I trust AI output?" → No more than you'd trust an untested PR from a new hire. Same review rigor applies.
  - "What about IP/confidentiality?" → Address data handling policies for the specific tools being used.

---

## Block 4: Skills, Agents & Open Spec (45 min)

### 4.1 Introduce Skills (15 min)

#### What Are Skills?
- Skills are **reusable packages of domain knowledge** that teach the AI how to work within a specific context
- They are markdown files (SKILL.md) with YAML frontmatter that Copilot discovers and invokes automatically
- Think of them as "playbooks" or "standard operating procedures" for the AI

#### Why Skills Matter
- Without skills, you re-explain context every conversation
- Skills encode: methodology (like AI-DLC), domain patterns, coding standards, deployment procedures
- They make AI assistance **repeatable and consistent** across team members

#### Anatomy of a Skill
```
.github/skills/<skill-name>/
├── SKILL.md              # Main skill definition (YAML frontmatter + instructions)
├── copilot-instructions.md  # Behavioral instructions loaded into every conversation
└── references/           # Supporting documents the skill can reference
```

- **YAML frontmatter:** `name`, `description` (triggers when Copilot matches intent), `argument-hint`
- **Body:** Step-by-step instructions the AI follows when the skill is invoked
- **copilot-instructions.md:** Always-on behavioral rules (e.g., "you are the Driver in Mob Programming")

#### Demo: The AI-DLC Skill
- Walk through the existing AI-DLC SKILL.md
- Show how it gets triggered when you say "build a feature using AI-DLC"
- Show how copilot-instructions.md shapes every interaction

#### How Teams Can Create Their Own Skills
- Identify repetitive workflows (code review checklist, deployment procedures, test generation patterns)
- Encode them as Skills
- Share across the team via the repository

### 4.2 Introduce Agents (15 min)

#### What Are Agents?
- Agents are **specialized AI personas** with defined tools, instructions, and scope
- They go beyond skills: agents can use tools (terminal, file system, browser, APIs) autonomously within their defined boundaries
- Think of agents as "specialized team members" with constrained authority

#### Types of Agents
- **Built-in agents:** `@workspace` (codebase-aware), `@terminal` (runs commands), `@vscode` (editor actions)
- **Custom agents (AGENTS.md):** Team-defined agents with specific instructions and tool access
- **Agent Mode:** Copilot operates autonomously — plans, executes, verifies — but still within human-approved boundaries

#### How Agents Relate to AI-DLC
- In AI-DLC, the AI operating in Agent Mode acts as the **Driver**
- The team constrains the agent via: skill instructions, gate approvals, and copilot-instructions.md
- Agents can be scoped: "This agent only modifies files under `src/`" or "This agent cannot run destructive terminal commands"

#### Anatomy of an Agent Definition (AGENTS.md)
```yaml
---
name: deployment-agent
description: Handles Kubernetes deployment tasks
tools:
  - run_in_terminal
  - read_file
  - replace_string_in_file
instructions: |
  You are a deployment specialist. You only modify files under k8s/ and helm/.
  Always run --dry-run before applying changes.
  Never delete namespaces or persistent volumes without explicit approval.
---
```

#### Demo: Using Agent Mode for a Construction Bolt
- Show Agent Mode executing a bolt: reading context, generating code, running tests, presenting results
- Show how the team reviews and approves at each gate

### 4.3 Introduce Open Spec (15 min)

#### What Is Open Spec?
- Open Spec is an **open standard for describing software specifications** in a structured, machine-readable format that both humans and AI can work with
- It bridges the gap between natural language requirements and implementable specifications
- Key idea: specifications should be **living documents** that evolve with the codebase

#### Why Open Spec Matters for AI-DLC
- AI-DLC generates artifacts (user stories, designs, plans) — Open Spec provides a **standard format** for these artifacts
- When specs follow a standard structure, AI can:
  - Parse and understand them consistently
  - Generate implementation that traces back to spec items
  - Verify that implementation covers all spec requirements
  - Detect spec drift (implementation diverges from spec)

#### How to Leverage Open Spec in AI-DLC
- **Inception Phase:** Generate user stories and requirements in Open Spec format → machine-parseable acceptance criteria
- **Construction Phase:** AI reads Open Spec to understand what to build → traceability from spec to code
- **Verification:** Automated checks that all spec items have corresponding tests
- **Living Documentation:** Spec updates as implementation evolves — bi-directional sync

#### Practical Integration Points
- User stories with structured acceptance criteria (Given/When/Then) already align with Open Spec thinking
- NFRs can be expressed as measurable spec items with verification methods
- Architecture Decision Records (ADRs) can reference spec items they address

---

## Block 5: Baxter QMS & Software Safety Classification (45 min)

### 5.1 Baxter Quality Management System Overview (10 min)
- **GQP-09-05:** Software Development Process
  - Defines the lifecycle phases: Requirements, Design, Implementation, Testing, Release
  - Maps to AI-DLC stages: Inception ≈ Requirements+Design, Construction ≈ Implementation+Testing, Operations ≈ Release
- **GQP-09-55:** Software Validation
  - Defines validation activities, documentation requirements, and evidence
  - AI-generated artifacts must meet the same documentation and traceability standards as human-generated ones

### 5.2 Software Safety Classification (15 min)
- IEC 62304 Software Safety Classification:
  - **Class A:** No injury or damage to health is possible
  - **Class B:** Non-serious injury is possible
  - **Class C:** Death or serious injury is possible
- **What is the Software Safety Classification of IQE/CQI?**
  - Determine classification based on intended use and risk analysis
  - What this classification means for:
    - Required documentation depth
    - Testing rigor (unit, integration, system, regression)
    - Review and approval workflows
    - Change control processes

### 5.3 What Safety Classification Means for Our SDLC (10 min)
- Higher classification → more rigorous documentation, review, and testing requirements
- AI-DLC's gate-based approval model naturally supports traceability and evidence generation
- Every gate approval is a documented decision point
- Every bolt completion is a verified, testable increment

### 5.4 Adding QMS Compliance to AI-DLC (10 min)
- **Map AI-DLC gates to QMS review points:**

| AI-DLC Gate | QMS Mapping | Evidence Generated |
|-------------|-------------|-------------------|
| Intent approval | Requirements Review | Approved intent document |
| User Stories approval | Requirements Specification Review | Stories with acceptance criteria |
| Tech Decisions approval | Architecture/Design Review | Technology decisions table, ADRs |
| Risk Register acknowledgment | Risk Analysis | Risk register with mitigations |
| Unit Decomposition approval | Design Review | Unit boundaries, integration contracts |
| Bolt approval (code) | Code Review | Diff summary, test results |
| Unit Verification gate | Integration Testing | Build + test pass evidence |
| Deployment verification | System Testing / Validation | Health check results, E2E test results |
| Operations sign-off | Release Review | Documentation, observability confirmation |

- **How this meets our prerogatives:**
  - Quality: Every phase produces reviewed, approved evidence
  - Ownership: Human approval at every gate = human accountability
  - Traceability: Gate → artifact → approval chain

---

## Block 6: Introduce AI-DLC Framework (45 min)

### 6.1 Framework Overview (15 min)
- Walk through the AI-DLC stages:
  1. **Inception (Mob Elaboration):** Intent → Stories → NFRs → Risks → Units → Bolts
  2. **Construction (per Unit):** Domain Design → Logical Design → Code Gen → Tests → Verify
  3. **Operations:** Deploy → Verify → Observe → Document
- Explain the **gate-based approval model** — AI proposes, human approves, iterate until right
- Explain **bolts** — small, independently verifiable increments (like atomic commits)

### 6.2 Roles & Responsibilities in AI-DLC (10 min)

| Role | Traditional Agile | Mob Programming | AI-DLC |
|------|------------------|-----------------|--------|
| Product Owner | Defines stories | Provides business context to Mob | Provides intent, approves stories |
| Scrum Master | Facilitates process | Facilitates Mob session | Ensures gates are followed, manages cadence |
| Developer | Writes code | Driver or Navigator | Navigator (AI is Driver) |
| QA | Tests after development | Part of the Mob | Part of the Mob — verifies at every gate |
| Architect | Designs upfront | Part of the Mob | Part of the Mob — reviews AI-generated designs |
| DevOps | Deploys after development | May join for deployment Mob | Part of the Mob for Deployment Unit |

### 6.3 How AI-DLC Relates to Existing Practices (10 min)
- **vs. Scrum:** AI-DLC operates within a sprint. Inception ≈ Sprint Planning + Refinement. Construction ≈ Sprint execution. Operations ≈ Release.
- **vs. SAFe:** AI-DLC units map to features/capabilities. Can be nested within PI planning.
- **vs. Waterfall:** AI-DLC is iterative by design. Each bolt is a mini-waterfall (plan-build-verify) but with rapid feedback loops.
- **vs. Pure Vibe Coding:** AI-DLC adds structure, quality gates, and human accountability around AI code generation. Vibe coding is useful within a bolt, but not as the overall methodology.

### 6.4 Key Differentiators (10 min)
- **Human-in-the-loop at every step** — not just at PR review
- **AI as Driver, not autopilot** — the team directs, AI executes
- **Quality by construction** — tests and verification at every bolt, not at the end
- **Progressive elaboration** — start vague, get specific through structured conversation
- **Deployment is a first-class unit** — not an afterthought (lesson learned from real practice)

---

## Block 7: Hands-on — Full AI-DLC Session for a Sample Feature (90 min)

### 7.1 Setup (10 min)
- Everyone has VS Code with Copilot configured
- Clone the demo repository
- Assign initial roles: Navigator, Mob members
- Choose a sample feature (suggestions below)

### 7.2 Sample Feature Options
Pick one that's relevant to the team's domain:

**Option A: "Add a health check summary endpoint"**
- Simple enough for Day 0, touches backend + API design
- Good for practicing the full Inception → Construction flow

**Option B: "Add queue depth alerting with configurable thresholds"**
- Moderate complexity, touches backend + frontend
- Good for practicing unit decomposition

**Option C: A real feature from the team's backlog**
- Maximum relevance, but scope carefully for 90 minutes
- Limit to Inception + 1-2 construction bolts

### 7.3 Run the AI-DLC Process (70 min)

#### Inception (30 min)
1. Navigator describes intent to AI (5 min)
2. AI generates user stories → Mob reviews and approves (10 min)
3. AI proposes tech decisions → Mob reviews (5 min)
4. AI identifies risks → Mob acknowledges (5 min)
5. AI decomposes into units and bolts → Mob approves (5 min)

#### Construction — 1 Bolt (30 min)
1. AI presents bolt scope (2 min)
2. AI generates code (5 min)
3. AI runs build and tests (5 min)
4. Mob reviews diff and test results (10 min)
5. Mob approves or requests changes (5 min)
6. Mark bolt complete (3 min)

#### Reflection During the Exercise (10 min, interspersed)
- Pause at each gate: "What did the AI get right? What did it miss?"
- Rotate Navigator at least once during the session
- Note down any process friction points

### 7.4 Debrief (10 min)
- What worked well in the AI-DLC process?
- What felt awkward or slow?
- Where did AI output need the most correction?
- How does this compare to how the team works today?

---

## Block 8: Retrospective & Next Steps (30 min)

### 8.1 Retrospective (20 min)
- **What went well today?**
- **What was confusing or needs more practice?**
- **What concerns do you have about adopting AI-DLC?**
- **What would you change about the process?**

### 8.2 Next Steps (10 min)
- **Day 1+:** Start applying AI-DLC to a real feature from the backlog
- **Skill creation:** Identify team-specific workflows to encode as Skills
- **QMS integration:** Begin mapping existing QMS templates to AI-DLC artifacts
- **Metrics baseline:** Establish current metrics (cycle time, defect rate, rework %) for later comparison
- **Feedback loop:** Weekly retro on AI-DLC adoption — what's working, what needs adjustment

---

## Pre-requisites for Day 0

### For Facilitator
- [ ] VS Code installed with GitHub Copilot extension on demo machine
- [ ] Demo repository cloned and working (builds, tests pass)
- [ ] AI-DLC SKILL.md and copilot-instructions.md committed to the repo
- [ ] Sample feature selected and scoped
- [ ] QMS documents (GQP-09-05, GQP-09-55) available for reference
- [ ] Software Safety Classification for IQE/CQI determined

### For Participants
- [ ] VS Code installed with GitHub Copilot access
- [ ] Repository cloned and building locally
- [ ] Basic familiarity with the team's tech stack (C#/.NET, React, Kubernetes)
- [ ] Read: AI-DLC SKILL.md (15 min pre-read)

---

## Key Messages to Reinforce Throughout the Day

1. **Quality first, speed follows.** We are not trying to "go faster" — we are trying to build better. Speed is a side effect.
2. **You own everything the AI produces.** If you approve it, it's yours. Review with the same rigor as a peer's PR.
3. **AI is a power tool, not autopilot.** A power drill doesn't replace the carpenter — it makes the carpenter more effective. Same discipline, better tools.
4. **It's okay to be skeptical.** Healthy skepticism of AI output is a feature, not a bug. Channel it into rigorous review.
5. **Learning is a first-class outcome.** When AI proposes a design pattern you haven't seen, that's a learning moment. Pause and understand it.

---

## Facilitation Tips & Anti-Patterns

### Do's
- **Set psychological safety early.** Open with: "There are no stupid questions. We are all learning this together."
- **Normalize failure.** When AI produces bad output, celebrate it — "This is exactly why we have gates."
- **Let silence happen.** After asking the Mob for feedback, wait 10 seconds. Don't fill the silence.
- **Rotate Navigator in Block 7.** Even if the first Navigator is doing great, rotation builds shared ownership.
- **Timebox ruthlessly.** Day 0 is about breadth, not depth. If a discussion goes deep, park it with: "Great topic — let's capture it and revisit on Day 1."
- **Use a parking lot.** Keep a visible list of questions/topics that arise but are out of scope for the current block.
- **Make it tangible.** Every block should end with something the team produced or experienced, not just heard about.

### Don'ts (Anti-Patterns)
- **Don't let one person dominate.** If a senior engineer keeps jumping in, gently redirect: "Let's hear from someone who hasn't navigated yet."
- **Don't skip the debrief.** The 5-minute debrief after each exercise is where learning crystallizes. Never cut it for time.
- **Don't over-polish demos.** If the AI generates bad code during a demo, that's a teaching moment. Don't pre-script everything.
- **Don't argue about tools.** "Copilot vs. Cursor vs. Continue" debates are not productive on Day 0. Standardize tooling before Day 0.
- **Don't conflate AI-DLC with "AI replacing developers."** If this narrative emerges, address it immediately and directly.
- **Don't skip Block 5 (QMS).** Teams sometimes want to skip compliance topics. This block is what makes AI-DLC enterprise-ready, not just a tech demo.
- **Don't rush Block 3 (Prerogatives).** This is the philosophical foundation. If the team doesn't internalize these prerogatives, everything else is just tooling.

---

## Timing Buffer & Schedule Adjustments

### Recommended Schedule with Breaks

| Time | Block | Notes |
|------|-------|-------|
| 9:00 – 10:00 | Block 1: AI-Assisted Dev Tools | |
| 10:00 – 10:15 | **Break** | |
| 10:15 – 11:00 | Block 2: Mob Programming | |
| 11:00 – 11:45 | Block 3: Paradigm Shifts & Prerogatives | |
| 11:45 – 12:00 | **Break** | |
| 12:00 – 12:45 | Block 4: Skills, Agents & Open Spec | |
| 12:45 – 13:30 | **Lunch** | |
| 13:30 – 14:15 | Block 5: QMS & Software Safety | |
| 14:15 – 15:00 | Block 6: AI-DLC Framework | |
| 15:00 – 15:15 | **Break** | |
| 15:15 – 16:45 | Block 7: Hands-on Full AI-DLC Session | |
| 16:45 – 17:15 | Block 8: Retrospective & Next Steps | |

### If Running Over Time
- **Cut first:** Extended Q&A in Blocks 4 and 6 — these can become follow-up reading
- **Shorten second:** Block 7 from 90 min to 60 min — do Inception only, defer Construction to Day 1
- **Never cut:** Block 3 (Prerogatives), Block 8 (Retrospective)

### If Running Under Time
- **Extend Block 7** — add a second bolt or rotate Navigator more frequently
- **Add a "Stump the AI" round** — team members try to get the AI to produce obviously wrong output (security flaws, logic errors) to build skepticism muscles
- **Start Day 1 planning** — identify the real feature the team will tackle first

---

## Appendix A: Prompt Library for Day 0 Exercises

### Block 1 — Vibe Coding Exercises

**Beginner Prompts:**
```
Create a C# class called UptimeService that returns the system uptime 
as a TimeSpan. Include a method GetFormattedUptime() that returns a 
human-readable string like "3 days, 4 hours, 12 minutes".
```

```
Write a TypeScript function called validateEmail that takes a string 
and returns { valid: boolean, reason?: string }. Handle edge cases 
like missing @, double dots, and spaces.
```

```
Create a React component called SortableTable that accepts an array 
of objects and renders a table with clickable column headers for sorting. 
Support ascending and descending sort.
```

**Intermediate Prompts (if team is advanced):**
```
Create a C# middleware for ASP.NET Core that implements rate limiting 
using a sliding window algorithm. Support configurable window size 
and max requests. Return 429 Too Many Requests when the limit is exceeded.
```

```
Write a TypeScript hook called usePolling that takes a fetch function 
and an interval. It should return { data, error, isLoading, stop, start }. 
Handle cleanup on unmount and support pausing/resuming.
```

### Block 2 — Mob Session Exercise

**Navigator Script (Guide):**
```
Step 1: "Create a function called filterQueuesByDepth that takes 
a list of QueueInfo objects and a threshold number."

Step 2: "Add input validation — threshold must be positive, 
list must not be null."

Step 3: "Return the queues where messageCount exceeds the threshold, 
sorted by messageCount descending."

Step 4: "Add XML doc comments and write 3 unit tests covering: 
empty list, no matches, multiple matches."
```

### Block 7 — Full AI-DLC Session

**Option A Inception Prompt:**
```
I want to build a health check summary endpoint for our dashboard API. 
The endpoint should aggregate health status from RabbitMQ, 
the subscriber pods, and the API itself. It should return a JSON response 
with overall status (healthy/degraded/unhealthy), individual component 
statuses, and timestamps. This will be consumed by the dashboard UI 
and by Kubernetes liveness/readiness probes.
```

**Option B Inception Prompt:**
```
I want to add queue depth alerting to our RabbitMQ monitoring dashboard. 
Users should be able to configure depth thresholds per queue. 
When a queue exceeds its threshold, the dashboard should show a visual 
alert and the API should expose this in a dedicated endpoint. 
Thresholds should be persisted (not lost on restart). 
We also need a way to acknowledge alerts to prevent alert fatigue.
```

---

## Appendix B: Extended FAQ

### Process Questions

**Q: How long does a typical AI-DLC Inception take for a real feature?**
A: For a well-scoped feature (1-2 sprint's worth of work), Inception typically takes 2-4 hours with the full Mob. For larger features, break into multiple Inception sessions, each focused on a subset of units.

**Q: What if the team disagrees with the AI's design proposal?**
A: That's exactly what gates are for. The Navigator directs the AI to revise: "We disagree with using a NoSQL database for this. Propose an alternative using our existing PostgreSQL instance, and explain the trade-offs." The AI iterates until the Mob approves.

**Q: Can we use AI-DLC for bug fixes, or only new features?**
A: AI-DLC works for any non-trivial work. For bug fixes, Inception is lighter (intent = root cause analysis + fix strategy), but Construction follows the same bolt-by-bolt pattern with gates.

**Q: How do we handle AI-DLC across multiple teams?**
A: Each team runs their own AI-DLC sessions. Cross-team coordination happens at the unit decomposition level — if a feature spans teams, decompose so that each team owns complete units with well-defined integration contracts.

**Q: What if the AI generates code in a language or framework we don't use?**
A: This happens. The copilot-instructions.md and Skills should specify your tech stack explicitly. If the AI still drifts, the Navigator corrects: "We use C# with .NET 8, not Java. Regenerate using our stack." This is why review gates exist.

### Technical Questions

**Q: Does AI-DLC require GitHub Copilot specifically?**
A: No. AI-DLC is tooling-agnostic. The methodology works with any AI coding assistant that supports chat-based interaction and ideally agent mode (autonomous execution). Copilot, Cursor, Continue, Cline — all work. The key is the process, not the tool.

**Q: How do we handle sensitive code that can't be sent to cloud AI?**
A: Options: (1) Use locally-hosted models via Continue + Ollama/vLLM. (2) Use GitHub Copilot for Business with data privacy guarantees. (3) For classified/regulated code, establish a data classification policy that defines which code can use which AI tools. AI-DLC's gate model helps here — gates can include a "data classification check."

**Q: What about AI hallucinations in generated tests?**
A: This is a real risk. AI often generates tests that test the implementation rather than the requirement. The Mob must verify: "Does this test actually validate the acceptance criteria, or does it just exercise the code the AI wrote?" Focus on behavioral tests tied to user stories.

**Q: Can we use AI-DLC for infrastructure/DevOps work?**
A: Yes. Deployment is a first-class unit in AI-DLC. Infrastructure-as-code (Helm charts, Terraform, Kubernetes manifests) follows the same bolt pattern. The verification gate for infra bolts includes `--dry-run`, plan review, and staged rollout — not just "does it compile."

### Cultural Questions

**Q: Our senior engineers are resistant. How do we get buy-in?**
A: Start with Block 3 (Prerogatives). Emphasize: AI-DLC elevates senior engineers from "code writers" to "decision makers and reviewers." Their expertise is MORE valuable, not less — they're the ones who catch what AI gets wrong. Give them the Navigator role first.

**Q: What if someone on the team just copies AI output without reviewing?**
A: The Mob format structurally prevents this — the whole team sees everything. In async work (solo AI-DLC), enforce gate approvals via PR reviews with a checklist: "Did you verify the AI output against the acceptance criteria?" Build the habit in Day 0; reinforce in daily practice.

**Q: How do we measure success of AI-DLC adoption?**
A: Track these metrics over 2-3 sprints:
- **Defect escape rate:** Defects found after merge / total defects (should decrease)
- **Rework cycles:** Number of times a PR is sent back for changes (should decrease)
- **Time-to-first-correct-implementation:** Time from story start to passing tests (should decrease)
- **Team confidence:** Self-reported comfort with AI tools (survey, should increase)
- **Gate rejection rate:** Percentage of gates that require AI revision (high is healthy — it means the team is reviewing)

---

## Appendix C: Readiness Assessment

Use this rubric after Day 0 to assess team readiness for Day 1+ adoption.

### Individual Readiness Checklist

| Competency | Not Yet | Developing | Ready |
|-----------|---------|------------|-------|
| Can use Copilot inline suggestions (accept, reject, cycle) | ☐ | ☐ | ☐ |
| Can use Copilot Chat with `@workspace` and `#file` context | ☐ | ☐ | ☐ |
| Can navigate an AI session (give clear prompts, iterate) | ☐ | ☐ | ☐ |
| Understands the difference between vibe coding and AI-DLC | ☐ | ☐ | ☐ |
| Can articulate the three prerogatives | ☐ | ☐ | ☐ |
| Understands gate-based approval and why it matters | ☐ | ☐ | ☐ |
| Can identify when AI output needs correction | ☐ | ☐ | ☐ |
| Knows the team's Software Safety Classification and its implications | ☐ | ☐ | ☐ |

### Team Readiness Checklist

| Competency | Not Yet | Developing | Ready |
|-----------|---------|------------|-------|
| Team can run a Mob session with AI as Driver | ☐ | ☐ | ☐ |
| Team can complete Inception for a scoped feature | ☐ | ☐ | ☐ |
| Team can complete at least one Construction bolt end-to-end | ☐ | ☐ | ☐ |
| Team has agreed on tooling (IDE, AI assistant, extensions) | ☐ | ☐ | ☐ |
| Team understands QMS mapping to AI-DLC gates | ☐ | ☐ | ☐ |
| Team has identified their first real feature for AI-DLC | ☐ | ☐ | ☐ |
| At least 2 team members are comfortable as Navigator | ☐ | ☐ | ☐ |

### Readiness Levels

- **All "Ready":** Proceed to Day 1 with a real feature. Full Mob AI-DLC.
- **Mostly "Developing":** Proceed to Day 1 but use a lower-risk feature. Facilitator stays closely involved.
- **Several "Not Yet":** Schedule a half-day follow-up session focused on the gaps before starting real work. Pair the "Not Yet" individuals with "Ready" team members.

---

## Appendix D: Post-Day 0 Follow-Up Cadence

### Week 1: First Real Feature

| Day | Activity |
|-----|----------|
| Day 1 | Full Mob: Inception for first real feature (2-3 hours) |
| Day 2 | Full Mob: Construction bolts 1-3 (full day) |
| Day 3 | Full Mob: Construction bolts 4+ or start Unit 2 |
| Day 4 | Pair/Solo: Continue construction with async gate approvals via PRs |
| Day 5 | Full Mob: Operations unit (deployment) + Weekly Retro |

### Week 2-4: Building Muscle Memory

- **Mob sessions:** At least 2-3 per week for the first month
- **Solo AI-DLC:** Permitted for low-risk, well-understood bolts after Week 1
- **Weekly retro:** Dedicated 30-min retro on AI-DLC process (separate from sprint retro)
- **Skill creation:** Each team member creates at least one Skill encoding a team workflow
- **Metrics review:** Compare Week 1 vs Week 4 on the key metrics

### Month 2+: Steady State

- **Mob for complex work:** Inception and high-risk bolts remain Mob activities
- **Solo/Pair for routine bolts:** Team members run AI-DLC independently for well-understood patterns
- **Skills library grows:** Team has 5-10 custom Skills covering their common workflows
- **QMS evidence generation:** AI-DLC gates produce audit-ready artifacts naturally
- **Continuous improvement:** Monthly review of AI-DLC process — what to keep, change, discard

---

## Appendix E: Facilitator Preparation Checklist

### 2 Weeks Before Day 0
- [ ] Confirm participant list and ensure everyone has Copilot licenses
- [ ] Select and scope the sample feature for Block 7
- [ ] Pre-run Block 7 yourself — ensure the AI can handle the feature with reasonable output
- [ ] Prepare parking lot board (physical or digital)
- [ ] Obtain Software Safety Classification documentation for the team's product
- [ ] Review GQP-09-05 and GQP-09-55 for accurate QMS references

### 1 Week Before Day 0
- [ ] Send pre-read materials: AI-DLC SKILL.md, brief Copilot overview
- [ ] Verify demo machine setup: VS Code, Copilot, extensions, repo cloned and building
- [ ] Prepare backup exercises in case primary exercises don't resonate
- [ ] Test screen sharing / projector setup if in-person
- [ ] Prepare printed handouts: Prerogatives summary, Gate mapping table, Readiness checklist

### Day Before
- [ ] Do a dry run of Block 1 demos — ensure Copilot is responsive and producing reasonable output
- [ ] Pre-stage the repository at a clean state (committed, tests passing, no WIP)
- [ ] Prepare a "reset" script to quickly restore repo state between exercises
- [ ] Charge backup laptop
- [ ] Set up the room (if in-person): U-shape or theater seating facing one screen

### Day Of — Before Start
- [ ] Arrive 30 minutes early
- [ ] Test all AV equipment
- [ ] Open VS Code with demo repo, Copilot Chat panel open
- [ ] Open parking lot (whiteboard, Miro, or shared doc)
- [ ] Place printed materials at each seat
- [ ] Deep breath — you're prepared

---

## Appendix F: Reference Materials & Further Reading

### AI-DLC Core
- AI-DLC SKILL.md (in this repository)
- copilot-instructions.md (in this repository)

### Mob Programming
- Woody Zuill — *Mob Programming: A Whole Team Approach* (2014 Agile Conference paper)
- Llewellyn Falco — "Strong-Style Pairing" (the principle behind Navigator/Driver)
- Hunter Industries case study — original Mob Programming team

### GitHub Copilot
- [GitHub Copilot Documentation](https://docs.github.com/en/copilot)
- Copilot Chat: `@workspace`, `#file`, inline chat, agent mode
- Copilot for Business: data privacy and IP protections

### Software Safety & QMS
- IEC 62304: Medical Device Software — Software Life Cycle Processes
- IEC 62443: Industrial Automation and Control Systems Security
- FDA Guidance: Software as a Medical Device (SaMD)

### Prompt Engineering
- Anthropic Prompt Engineering Guide
- OpenAI Prompt Engineering Best Practices
- "Chain of Thought" prompting — Wei et al. (2022)
