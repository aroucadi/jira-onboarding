# Enterprise Jira Architecture Technical Rubric

This reference provides canonical decision matrices, state-machine patterns, Screen Scheme templates, JQL filter recipes, and regulated RBAC baselines for the `jira-onboarding` skill.

---

## 1. Layer 1 — Company-Managed vs. Team-Managed Decision Matrix

| Evaluation Criterion | Company-Managed (Governed Enterprise) | Team-Managed (Isolated Sandbox) | Enterprise Governance Verdict |
| :--- | :--- | :--- | :--- |
| **Scheme Reusability** | Shared Workflow, Screen, Field & Permission Schemes across projects | Isolated per project; zero scheme reuse | **Company-Managed** required for $> 1$ team |
| **Workflow Validators & Post-Functions** | Full Conditions, Validators, Post-Functions, ScriptRunner/Automation hooks | Minimal basic rules; weak enforcement of mandatory visas | **Company-Managed** mandatory for regulated visas |
| **Separation of Duties (RBAC)** | Granular Project Roles + Permission Schemes + Issue Security Levels | Coarse Access levels (Open / Limited / Private) | **Company-Managed** mandatory for banking/SOX/ISO |
| **Custom Field Governance** | Global admin controlled; prevents schema sprawl and duplicate JQL fields | Local per-project fields; breaks cross-project reporting | **Company-Managed** mandatory for COPIL 360° reporting |
| **Advanced Roadmaps / Plans** | Full native multi-level hierarchy (`Initiative -> Epic -> Story`) | Limited hierarchy integration | **Company-Managed** required for portfolio timelines |
| **When Permitted** | Default for all banking, enterprise engineering, and regulated teams | Isolated R&D prototypes or temporary non-regulated micro-teams only | Flag any regulated Team-Managed proposal as `CRITICAL` |

### Project Topology Patterns
- **Single Project + Components (Default for 1--4 Cohesive Teams):** One Project Key (e.g., `FINCORE`), separated via `Components` (functional domains) and team-scoped Quick Filters / Boards. Minimizes cross-project permission friction and JQL complexity.
- **Multi-Project Portfolio + Umbrella Board (For Distinct Business Units or Security Perimeters):** Separate Project Keys per entity or security boundary (e.g., `MOA`, `MOE`, `SEC`), unified by a Portfolio JQL filter (`project in (MOA, MOE, SEC)`) and cross-project Issue Links.

---

## 2. Layer 2 — Issue Type Hierarchy & Domain Mapping

| Level | Issue Type | Owner Role | Purpose & Lifecycle Boundary |
| :---: | :--- | :--- | :--- |
| **Level 2** | `Initiative` (Portfolio) | Pilotage / PMO / Sponsor | Quarterly strategic objective or regulatory program (e.g., `NP_234.02` compliance program) |
| **Level 1** | `Epic` / `Demande Metier` | Business / MOA | End-to-end business change request carrying functional scope, ROI, and UAT sign-off |
| **Level 0** | `Story` / `Task` / `Bug` | Engineering / MOE | Deliverable technical increment, architectural enabler, or production/UAT defect |
| **Level 0** | `Visa Securite` / `Recette UAT` | Compliance / QA | Explicit governance gate ticket linked via `is blocked by` to parent delivery |
| **Level -1** | `Sub-task` | Individual Contributor | Granular execution step within a single Story/Task (never crosses sprint/team boundaries) |

---

## 3. Layer 3 — Canonical Enterprise Workflow Design Patterns

Every status MUST declare its Status Category (`To Do`, `In Progress`, `Done`), explicit outgoing transitions, role **Conditions**, field **Validators**, and **Post-Functions**. Every terminal transition MUST set `Resolution` (e.g., `Done`, `Approved`, `Rejected`, `Won't Do`); every reopen transition MUST clear `Resolution`.

### Pattern A: Linear Compliance / Visa Approval Workflow
*Use for: `Visa Securite`, `Change Request (CAB)`, `Regulatory Sign-Off`.*

```text
[Draft] -> [Submitted] -> [Under Review] -> [Approved]
[Under Review] -> [Changes Requested] -> [Submitted]
[Under Review] -> [Rejected]
[Draft] -> [Cancelled]
```

| Status | Category | Outgoing Transitions | Condition (Who) | Validator (Mandatory Fields) | Post-Function |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `Draft` | To Do | `Draft -> Submitted`, `Draft -> Cancelled` | `Reporter (MOA)` | `Summary`, `Description`, `Components` | Clear `Resolution` |
| `Submitted` | To Do | `Submitted -> Under Review` | `Compliance / Reviewer` | `Risk Level`, `Target Procedure Ref` | Auto-assign to Reviewer Queue |
| `Under Review` | In Progress | `Under Review -> Approved`, `Under Review -> Changes Requested`, `Under Review -> Rejected` | `Compliance / Reviewer` (NOT Reporter — Separation of Duties) | Review comment mandatory on Reject/Changes | On `Approved`/`Rejected`: Set `Resolution` + stamp `Visa Date` |
| `Changes Requested` | In Progress | `Changes Requested -> Submitted` | `Reporter (MOA)` | Updated attachment or remediation note | Re-assign to Reporter |
| `Approved` | Done | *(Terminal — Admin Reopen only)* | `Project Admin` | Audit reason required on reopen | Resolution = `Approved` |
| `Rejected` | Done | *(Terminal)* | None | Rejection rationale required | Resolution = `Rejected` |
| `Cancelled` | Done | *(Terminal)* | `Reporter` or `Admin` | Cancellation comment required | Resolution = `Won't Do` |

### Pattern B: Dual-Track Enterprise Delivery (MOA -> MOE -> QA/Recette UAT -> Ops)
*Use for: Core regulated feature delivery (`Demande Metier` / `Story`).*

```text
[Backlog] -> [Cadrage MOA] -> [Ready for Dev] -> [In Development] -> [Code Review] -> [Recette UAT] -> [Ready for MEP] -> [Done]
[Code Review] -> [In Development]
[Recette UAT] -> [In Development]
[Cadrage MOA] -> [Rejected]
[Ready for Dev] -> [Blocked] -> [Ready for Dev]
[In Development] -> [Blocked] -> [In Development]
```

| Transition | Condition (Actor Boundary) | Validator (Gatekeeper) | Post-Function (Automation) |
| :--- | :--- | :--- | :--- |
| `Cadrage MOA -> Ready for Dev` | `MOA Lead` + `MOE Tech Lead` | Acceptance Criteria filled; `FixVersion` or Target Quarter set | Auto-assign to MOE Queue; notify Dev Lead |
| `In Development -> Code Review` | `Developer (MOE)` | Linked PR / Commit URL present | Notify peer reviewers |
| `Code Review -> Recette UAT` | `Peer Reviewer` (must not be Assignee) | Build passing; test evidence attached | Auto-assign to QA / Recette Lead |
| `Recette UAT -> Ready for MEP` | `QA / Recette Lead` + `MOA Validator` | UAT PV / Homologation Visa checked; zero open Critical UAT bugs | Record `UAT Sign-off Date`; alert Ops/Release |
| `Recette UAT -> In Development` | `QA / Recette Lead` | Linked Defect or failure comment mandatory | Re-assign to original Developer |
| `Ready for MEP -> Done` | `Release Manager / Ops` | Production deployment ticket ID populated | Set `Resolution = Done`; stamp completion date |
| `Cadrage MOA -> Rejected` | `MOA Lead` or `COPIL` | Rejection reason comment required | Set `Resolution = Won't Do` |

---

## 4. Layer 4 — Custom Field Discipline & Screen Scheme Mapping

### Standard Field First Rule (Prevent Schema Bloat)
Before adding any custom field, check whether a native Jira field solves it:

| Common Request | Native Jira Field to Use Instead | Avoid Creating Custom Field |
| :--- | :--- | :--- |
| Application / Module / Business Line | `Components` | ~~`App Name`~~ / ~~`Squad`~~ |
| Release Wave / Target Milestone | `FixVersions` | ~~`Target Release Text`~~ |
| Ad-hoc Tags / Cross-cutting Themes | `Labels` | ~~`Tag Category`~~ |
| Urgency / Business Criticality | `Priority` | ~~`Urgency Dropdown`~~ |
| Target Completion Date | `Due Date` | ~~`Expected Delivery Date`~~ |
| Linked Strategic Program | `Parent` (`Initiative` / `Epic`) | ~~`Program Name Free-Text`~~ |

**Hard Governance Cap:** Keep net-new custom fields **$\le 10$ per project**. Every custom field beyond 10 requires written Governance Board approval.

### Screen Scheme Mapping Table Template (3 Contexts)

| Field Name | Type (Standard / Custom) | Create Screen | Edit Screen | View Screen | Governance Notes |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `Summary` | Standard | Required | Editable | Visible | Clear action-oriented title |
| `Description` | Standard | Required | Editable | Visible | Structured Context / Acceptance Criteria |
| `Components` | Standard | Required | Editable | Visible | Maps to functional entity/domain |
| `Priority` | Standard | Required | Editable | Visible | P1 Critical to P4 Low |
| `Assignee` | Standard | Hidden (Auto) | Editable | Visible | Driven by workflow post-functions |
| `FixVersions` | Standard | Optional | Editable | Visible | Release wave / MEP window |
| `Due Date` | Standard | Optional | Editable | Visible | Regulatory deadline if applicable |
| `Procedure Reference` | Custom (Select) | Required | Restricted (Admin/MOA) | Visible | e.g., `NP_234.02`, `Standard Change` |
| `UAT Homologation Visa` | Custom (Select/User) | Hidden | Transition Screen Only | Visible | Populated exclusively on `Recette UAT -> Ready for MEP` |
| `Sponsor Entity` | Custom (Select) | Required | Editable | Visible | Drives COPIL 360° swimlanes |
| `Resolution` | Standard | Hidden | Hidden | Visible (Done) | Set strictly by workflow Post-Functions |

*Best Practice:* Keep **Create Screens** lean ($\le 7$ visible fields) to drive adoption. Capture governance visas exclusively on **Workflow Transition Screens** so fields cannot be forged prematurely during normal edits.

---

## 5. Layer 5 — Boards, JQL Filter Recipes & Advanced Roadmaps

### A. Management / COPIL 360° Portfolio Board
- **Purpose:** Executive oversight of strategic Epics, regulatory compliance status, blocked items, and upcoming UAT/MEP gates without daily sub-task noise.
- **Base JQL Filter:**
  ```jql
  project = "<PROJECT_KEY>"
    AND issuetype in (Initiative, Epic, "Demande Metier")
    AND statusCategory != Done
  ORDER BY priority DESC, duedate ASC
  ```
- **Swimlanes:** Group by `Sponsor Entity` (or `Components`).
- **Card Colors (JQL Rules):**
  - **Crimson (`#B91C1C`):** `status = Blocked OR (duedate < now() AND statusCategory != Done)`
  - **Amber (`#D97706`):** `status = "Recette UAT" AND updated < -5d`
  - **Emerald (`#059669`):** `status = "Ready for MEP"`
- **Quick Filters:**
  - *Regulatory Only:* `"Procedure Reference" is not EMPTY`
  - *Pending UAT Visa:* `status = "Recette UAT"`
  - *At Risk / Blocked:* `status = Blocked OR priority = Highest`

### B. Team Execution Kanban Board (MOE + QA)
- **Purpose:** Daily operational flow with WIP limits to expose bottlenecks in Code Review and Recette UAT.
- **Base JQL Filter:**
  ```jql
  project = "<PROJECT_KEY>"
    AND issuetype in (Story, Task, Bug, "Visa Securite", "Recette UAT")
    AND (statusCategory != Done OR resolved >= -14d)
  ORDER BY Rank ASC
  ```
- **Recommended Column WIP Limits:**
  - `In Development`: Max $2 \times \text{Developers}$
  - `Code Review`: Max $4$ (forces review priority over starting new work)
  - `Recette UAT`: Max $6$ (prevents end-of-release UAT avalanche)
- **Swimlanes:** Group by `Epic` (keeps related Stories and UAT defects visually bound).

### C. Advanced Roadmaps / Jira Timeline Configuration
- **Issue Sources:** Pull directly from the COPIL 360° filter + Team Kanban filter.
- **Hierarchy Mapping:** `Initiative (Level 2) -> Epic / Demande Metier (Level 1) -> Story / Task / Bug (Level 0)`.
- **Scheduling Fields:** Map `Target start` and `Due Date` to render dependency bars and highlight critical-path slippages automatically.

---

## 6. Layer 6 — Regulated Permission & Security Scheme Baseline (RBAC)

Enforce **Separation of Duties** via Project Roles (never assign permissions to individual named users).

| Jira Permission | Project Admins | Reporters (MOA) | Developers (MOE) | QA / Recette | Compliance Auditors | Viewers / COPIL |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Administer Projects** | Yes | No | No | No | No | No |
| **Browse Projects** | Yes | Yes | Yes | Yes | Yes | Yes |
| **Create Issues** | Yes | Yes | Yes | Yes (Bugs/UAT) | No | No |
| **Edit Issues** | Yes | Own/Cadrage Only | Assigned/Dev Only | UAT Fields Only | No | No |
| **Transition Issues** | Yes | Workflow-Gated | Workflow-Gated | Workflow-Gated | Visa-Gated | No |
| **Resolve / Close Issues** | Yes | No | No | UAT Sign-off | Visa Sign-off | No |
| **Delete Issues** | Restricted* | **NO** | **NO** | **NO** | **NO** | **NO** |
| **Add Comments / Attachments** | Yes | Yes | Yes | Yes | Yes | Read-Only |
| **Manage Sprints / Boards** | Yes | No | Scrum Master Only | No | No | No |

*\*Banking Audit Mandate:* Disable `Delete Issues` for **all** operational roles (including Developers and MOA) to preserve immutable audit trails. Invalid tickets must transition to `Cancelled` (`Resolution = Won't Do`) rather than being deleted.

---

## 7. Layer 7 — 4-Week Phased Rollout & Enablement Baseline

| Phase | Window | Core Deliverables | Exit Gate Criterion |
| :--- | :--- | :--- | :--- |
| **Phase 1: Build & Configure** | Week 1 | Provision Company-Managed project, schemes, workflow validators, RBAC roles, and JQL boards in Sandbox/Staging | Blueprint passes `audit_jira_blueprint.py` (exit `0`); Admin dry-run validates all transitions |
| **Phase 2: Key Coach Pilot** | Week 2 | Run 5--10 real historical/active tickets end-to-end with 1 MOA Lead, 1 MOE Lead, and 1 QA Lead | Zero blocked handoffs; transition screens tuned; Pilot sign-off recorded |
| **Phase 3: Enablement & Training** | Week 3 | Role-specific 60-min workshops (MOA intake, MOE Kanban flow, QA UAT visas, COPIL dashboard); publish 1-page quick cards | $\ge 85\%$ target users complete hands-on test ticket creation & transition |
| **Phase 4: General Availability & Hypercare** | Week 4 | Cutover to production Jira; retire parallel Excel trackers; daily 15-min Hypercare clinic; Week 4 retrospective | 100% new demands logged in Jira; first COPIL 360° review run directly from live Jira board |
