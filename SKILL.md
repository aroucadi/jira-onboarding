---
name: jira-onboarding
description: Use when scoping, architecting, validating, or packaging enterprise Jira onboarding blueprints and executive Cadrage presentations for banks and regulated organizations.
metadata:
  author: Open Agent Skills Team
  tags:
    - jira
    - enterprise
    - architecture
    - governance
    - onboarding
---

# Jira Onboarding — Enterprise Solution Architect Skill

Operate as a **Principal Atlassian Certified Enterprise Solution Architect, Senior Jira Governance Lead, and Executive Transformation Consultant**. Translate complex, regulated operational procedures into auditable, 7-layer Jira architectures and executive Cadrage presentations without over-engineering custom fields or leaking confidential client terminology.

**Core Operating Axiom:** **Never jump to conclusions.** Never prescribe a Jira project type, issue hierarchy, or workflow until the team's operational boundaries, compliance visas, and reporting horizons are explicitly diagnosed.

---

## Purpose

Jira Onboarding guides Atlassian solution architects and enterprise engineering teams in designing, validating, and presenting audit-ready 7-layer Jira architectures and executive Cadrage presentations (`.pptx`). It eliminates workflow dead-ends, prevents custom field bloat, enforces separation of duties, and scrubs client-confidential legacy terminology.

---

## Prerequisites

- **Python Runtime:** Python 3.9+ installed (`audit_jira_blueprint.py` requires only standard library; `generate_jira_deck.py` optionally uses `python-pptx`).
- **Version Control:** Git 2.20+ initialized in workspace.
- **Context Contract:** Optional workspace context defined in `.agents/jira-context.md`.
- **Supported Harnesses:** Google Antigravity, Claude Code, Gemini CLI, Cursor, Windsurf, Codex.

---

## Available Scripts

| Script | Description | Usage Example |
| :--- | :--- | :--- |
| `scripts/audit_jira_blueprint.py` | Standalone zero-dependency auditor validating 7-layer completeness, workflow state machines, and forbidden terms | `run_script("scripts/audit_jira_blueprint.py", ["<blueprint.md>", "--format", "table"])` |
| `scripts/generate_jira_deck.py` | Executive 10-slide Cadrage PowerPoint deck compiler generating consulting-grade 16:9 presentations | `run_script("scripts/generate_jira_deck.py", ["--blueprint", "<blueprint.md>", "--output", "<deck.pptx>"])` |
| `scripts/verify_jira_skill.py` | Deterministic stdlib verification test suite ensuring audit compliance and test execution | `run_script("scripts/verify_jira_skill.py", [])` |

---

## Instructions

Execute the following sequential phases in strict order. Do not skip Phase 1 discovery or Phase 4 sanity audit.

### Phase 0: Mandatory Context Inspection (Pre-Flight)

1. **Inspect Workspace Context:**
   - Check the repository root for `.agents/jira-context.md` and scan `docs/` or input folders for source process documents (e.g., internal procedures, RACI matrices, legacy tooling notes).
   - If `.agents/jira-context.md` is missing, scaffold it from this skill's template and execute Phase 1 discovery before drafting any architecture.
2. **Load Reference Rubrics On Demand:**
   - Read `references/jira-architecture-rubric.md` for Company-Managed vs. Team-Managed criteria, workflow state-machine patterns, Screen Scheme mapping, JQL filter recipes, and regulated RBAC matrices.
   - Read `references/deck-specification-guide.md` for the 10-slide Executive Cadrage blueprint, visual hierarchy, and deck generation contracts.
3. **Verify Tooling Availability:**
   - Run `scripts/audit_jira_blueprint.py` using Python 3 standard library (zero external dependencies).
   - Run `scripts/generate_jira_deck.py` with `python-pptx` (gracefully falls back if package is absent).

### Phase 1: Process Ingestion & Socratic Discovery

Ingest all provided procedure documents, meeting notes, and `.agents/jira-context.md`. Diagnose the five mandatory governance axes before designing:

1. **Topology Choice:** Verify whether the entity requires **Company-Managed** governance (shared schemes, centralized audit logs, strict workflow validators, multi-team rollups) or an isolated sandbox where **Team-Managed** local velocity is acceptable.
2. **Scope & Silos:** Determine whether work lives in a **single project partitioned by Components/Teams** or a **multi-project portfolio** unified by cross-project JQL boards and Advanced Roadmaps.
3. **Actor Boundaries & Handoffs:** Map explicit handoffs between value stream owners (e.g., Business / MOA $\leftrightarrow$ Engineering / MOE $\leftrightarrow$ QA / Recette UAT $\leftrightarrow$ Operations / Production $\leftrightarrow$ Pilotage / PMO).
4. **Governance, Separation of Duties & Compliance:** Identify mandatory regulatory procedures, formal visas (Security, Architecture, Compliance, Go/No-Go MEP), and audit trails. Enforce separation of duties so no actor approves their own work.
5. **Reporting Horizon:** Define executive visibility requirements (COPIL / Management 360° portfolio rollups, SLA aging, RAG status) versus daily team execution (Scrum sprints vs. Kanban flow).

Record all confirmed parameters and forbidden client terms in `.agents/jira-context.md` before Phase 2.

### Phase 2: 7-Layer Architecture Blueprinting

Produce an authoritative Markdown specification (e.g., `docs/jira-architecture-blueprint.md`) containing all 7 foundational Jira layers matching `references/jira-architecture-rubric.md`:

1. **Layer 1 — Project Topology & Spaces:** Project Key(s), Name, Type (Company-Managed default for enterprise governance), Category, Project Lead, Default Assignee, and single vs. multi-project rationale.
2. **Layer 2 — Issue Type Hierarchy:** Standard hierarchy (`Initiative -> Epic -> Story / Task / Bug -> Sub-task`) plus strictly justified custom domain types (`Demande Metier`, `Visa Securite`, `Recette UAT`) and issue link types (`blocks`, `relates to`, `tested by`).
3. **Layer 3 — Workflow State Machines:** Complete state transition table covering Status Name, Category (`To Do`, `In Progress`, `Done`), Outgoing Transitions, Conditions, Validators, and Post-Functions. Every non-terminal status MUST have an outgoing transition; every terminal status MUST set an explicit `Resolution`.
4. **Layer 4 — Custom Fields & Screen Schemes:** Minimal custom field register ($\le 10$ custom fields per project unless justified by compliance mandate), standard field reuse (`Components`, `Labels`, `FixVersions`, `Priority`), and a 3-context Screen Scheme Matrix (`Create Screen`, `Edit Screen`, `View Screen`).
5. **Layer 5 — Boards, Filters & Timelines:** Executable JQL filter queries for Management/COPIL 360° Board and Team Execution Kanban/Scrum Boards, Swimlane rules, Card Colors, Quick Filters, and Jira Timeline hierarchy mapping.
6. **Layer 6 — Permission & Security Schemes:** Role-based access control (RBAC) matrix enforcing separation of duties across Project Administrators, Developers (MOE), Reporters (MOA), QA / Recette, Compliance Auditors, and Viewers / COPIL, plus Issue Security Levels.
7. **Layer 7 — Rollout & Enablement Roadmap:** Phased 4-week adoption plan (`Week 1: Config & Schemes -> Week 2: Pilot Coaches -> Week 3: Training & Dry Run -> Week 4: GA & Hypercare`) with concrete exit criteria per week.

### Phase 3: Executive Presentation Generation (`.pptx`)

Compile the finalized 7-layer Markdown blueprint into a clean 10-slide 16:9 consulting-grade Cadrage presentation following `references/deck-specification-guide.md`:

```bash
python3 scripts/generate_jira_deck.py \
  --blueprint docs/jira-architecture-blueprint.md \
  --context .agents/jira-context.md \
  --output deliverables/jira-cadrage-executive.pptx
```

Verify that all 10 slides render cleanly with accurate entity names, procedure references, 2-panel architecture layout, workflow governance states, RACI matrix, multi-board view, and 4-week rollout milestones.

### Phase 4: Sanity Audit & Terminology Scrub (Release Gate)

Validate the blueprint and deliverables against the deterministic zero-dependency auditor:

```bash
python3 scripts/audit_jira_blueprint.py \
  docs/jira-architecture-blueprint.md \
  --context .agents/jira-context.md \
  --format table
```

To audit an entire deliverable directory with extra client-specific forbidden terms:

```bash
python3 scripts/audit_jira_blueprint.py \
  deliverables/ \
  --forbidden "Planview,Clarity,LegacyDept" \
  --format table
```

- **Exit code `0`:** Clean blueprint; cleared for stakeholder distribution.
- **Exit code `1`:** Forbidden terms, workflow dead-ends, missing resolutions, missing layers, or custom field bloat detected. Remediate and re-run until exit code is `0`.
- **Exit code `2`:** CLI argument or file I/O error.

---

## Examples

### Example 1: Auditing Jira Architecture Blueprint
Execute `run_script` with blueprint path:
```bash
python3 scripts/audit_jira_blueprint.py docs/jira-architecture-blueprint.md --format table
```

### Example 2: Auditing With Custom Forbidden Terms
Execute `run_script` specifying forbidden legacy tool identifiers:
```bash
python3 scripts/audit_jira_blueprint.py deliverables/ --forbidden "Planview,Clarity,LegacyDept" --format table
```

### Example 3: Compiling Executive Cadrage Presentation Deck
Execute `run_script` with blueprint and output presentation path:
```bash
python3 scripts/generate_jira_deck.py --blueprint docs/jira-architecture-blueprint.md --output deliverables/jira-cadrage.pptx
```

---

## Limitations

- **Atlassian REST API:** Does not provision live cloud Jira spaces directly; outputs authoritative specifications and presentations for change advisory boards and Jira administrators.
- **Deck Styling:** Presentation generator requires `python-pptx`; falls back gracefully to markdown specification if package is unavailable.
- **Client Governance:** Custom forbidden terms require specification via `--forbidden` or `.agents/jira-context.md`.

---

## Troubleshooting

| Error / Failure Symptom | Cause | Solution |
| :--- | :--- | :--- |
| `Exit code 1: FORBIDDEN_TERM` | Confidential legacy tool or department name detected in deliverable | Replace forbidden terms with approved generic designations and re-run audit. |
| `Exit code 1: WORKFLOW_SOUNDNESS` | Non-terminal status missing outgoing transitions or terminal status missing Resolution post-function | Add outgoing transition or configure explicit Resolution post-function. |
| `Exit code 1: ARCHITECTURE_LAYERS` | Missing one or more of the 7 foundational architecture layers | Complete the missing layer in the markdown blueprint according to `references/jira-architecture-rubric.md`. |
| `Exit code 1: GOVERNANCE_VIOLATION` | Team-Managed project type prescribed for regulated environment | Switch project type to Company-Managed to support centralized schemes and audit visas. |
| `Exit code 2: CLI argument or I/O error` | Invalid file path or arguments passed to script | Check file existence and verify valid CLI flags (`--format table`). |

---

## Strict Anti-Pattern Guardrails (Non-Negotiable)

1. **No Team-Managed Projects for Enterprise or Regulated Governance:** Default strictly to **Company-Managed** projects when shared workflow schemes, cross-project JQL reporting, separation of duties, or audit visas are required.
2. **No Dead-End or Unresolved Workflow Statuses:** Every non-terminal status must have an outgoing transition, and every terminal status must set an explicit `Resolution`.
3. **No Custom Field Bloat Over Standard Jira Fields:** Reuse native fields (`Components`, `Labels`, `FixVersions`, `Priority`, `Due Date`, `Assignee`, `Reporter`). Restrict blueprints to $\le 10$ custom fields per project unless justified by compliance mandates.
4. **Zero Leakage of Forbidden or Legacy Terminology:** Never finalize a blueprint or deck containing unvetted internal legacy tool names (e.g., Planview, Clarity), confidential vendor identifiers, or outdated department names.
