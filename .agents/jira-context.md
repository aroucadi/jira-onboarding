# Jira Onboarding Workspace Context (`.agents/jira-context.md`)

> Drop this file into `.agents/jira-context.md` at the root of your engagement workspace. The `jira-onboarding` skill, `audit_jira_blueprint.py`, and `generate_jira_deck.py` inspect this file to align entity names, regulatory procedures, actor boundaries, and forbidden terminology.

---

## 1. Entity & Governance Profile

- **Entity Name:** `[Client Entity / Business Line / Department]`
- **Executive Sponsor:** `[Sponsor Name / Direction]`
- **Procedure Reference:** `[e.g., NP_234.02 — Internal Banking Change & Homologation Procedure]`
- **Project Key:** `[e.g., FINOPS]`
- **Project Name:** `[Full Target Jira Space Name]`
- **Project Type:** `Company-Managed` *(Mandatory for regulated, multi-team, or audit-gated workflows)*
- **Topology Pattern:** `[ ] Single Project + Components` | `[ ] Multi-Project Portfolio + Umbrella JQL Board`
- **Rollout Start Date:** `[YYYY-MM-DD]`

---

## 2. Primary Actors & Handoff Boundaries

| Role / Group | Organizational Function | Primary Jira Responsibilities | Separation-of-Duties Restriction |
| :--- | :--- | :--- | :--- |
| **Business / MOA** | `[Product / Metier Team]` | Demand intake, Cadrage, Business UAT validation | Cannot approve Security Visas or self-deploy to Prod |
| **Engineering / MOE** | `[Delivery / IT Squads]` | Technical sizing, development, peer code review | Cannot self-approve Code Review or UAT Homologation |
| **QA / Recette UAT** | `[Test & Homologation Team]` | UAT test execution, defect triage, PV sign-off | Cannot modify production code or delete audit tickets |
| **Compliance / Security** | `[Risk / RSSI / Audit]` | Mandatory regulatory visas & risk scoring | Read-only on operational build; exclusive Visa authority |
| **Pilotage / COPIL** | `[PMO / Executive Board]` | Portfolio prioritization, 360° roadmap tracking | Read-only executive oversight; no direct ticket mutation |
| **Operations / Release** | `[MEP / Production Ops]` | Production deployment gate & final ticket closure | Only authorized transitioner for `Ready for MEP -> Done` |

---

## 3. Mandatory Visas & Reporting Horizon

- **Required Regulatory Visas:**
  - [ ] Cadrage Scope Sign-Off (MOA + MOE)
  - [ ] Security / Architecture Visa (`Visa Securite`)
  - [ ] Formal Recette UAT Homologation PV (`NP_234.02`)
  - [ ] CAB / MEP Production Release Authorization
- **Executive Reporting Horizon:** `[e.g., Bi-weekly COPIL 360° Portfolio Board + Quarterly Advanced Roadmaps Timeline]`
- **Team Execution Cadence:** `[ ] Kanban (WIP-Limited Flow)` | `[ ] Scrum (2-Week Sprints)`

---

## 4. Forbidden Terms Registry (Auto-Enforced by `audit_jira_blueprint.py`)

*Every term listed in the first column below is automatically scrubbed and flagged as `CRITICAL` if it appears in any deliverable Markdown blueprint, JQL snippet, or Python deck script.*

| Forbidden Term | Approved Replacement | Reason |
| :--- | :--- | :--- |
| `Planview` | `Enterprise Portfolio Management` | Internal legacy tool name — confidential |
| `Clarity` | `Portfolio Tracking System` | Internal legacy tool name — confidential |
| `[Legacy-Dept-Name]` | `[Approved Entity Name]` | Outdated organizational structure |
| `[Confidential-Vendor-Sync]` | `External Data Interface` | Confidential vendor / country sync detail |

---

## 5. 4-Week Rollout Milestones & Pilot Squad

- **Pilot MOA Key Coach:** `[Name / Role]`
- **Pilot MOE Key Coach:** `[Name / Role]`
- **Pilot QA / Recette Key Coach:** `[Name / Role]`
- **Target Week 1 (Config & Sandbox Audit):** `[YYYY-MM-DD]`
- **Target Week 2 (Pilot Dry-Run):** `[YYYY-MM-DD]`
- **Target Week 3 (Role Workshops & Enablement):** `[YYYY-MM-DD]`
- **Target Week 4 (GA Cutover & First Live COPIL):** `[YYYY-MM-DD]`
