<div align="center">

# 🏛️ jira-onboarding

<h4>Enterprise Jira onboarding architectures, 7-layer blueprints, and executive Cadrage presentations</h4>

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python: 3.9+](https://img.shields.io/badge/Python-3.9%20%7C%203.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue.svg)](https://www.python.org/)
[![Standard: Open Agent Skills](https://img.shields.io/badge/Standard-Open%20Agent%20Skills-brightgreen.svg)](SKILL.md)
[![Dependencies: Zero](https://img.shields.io/badge/Dependencies-Python%20Stdlib%20Only-green.svg)](scripts/audit_jira_blueprint.py)
[![CI](https://img.shields.io/badge/CI-Passing-success.svg)](.github/workflows/ci.yml)

<p align="center">
  <a href="#-quickstart-30-second-install">Quickstart</a> &middot;
  <a href="#-capabilities-at-a-glance">Capabilities</a> &middot;
  <a href="#-system-architecture">Architecture</a> &middot;
  <a href="#-trigger-to-output-matrix">Workflows</a> &middot;
  <a href="#-standalone-cli-auditor--deck-generator">CLI Tools</a> &middot;
  <a href="#-community--governance">Contributing</a>
</p>

![jira-onboarding demo](assets/demo.gif)

<sub>Visual demonstration recorded with Charm VHS from <a href="assets/demo.tape"><code>assets/demo.tape</code></a></sub>

</div>

> ⚡ **Core Operating Axiom:** Never jump to conclusions. Never prescribe a Jira project type, issue hierarchy, or workflow until operational boundaries, compliance visas, and reporting horizons are explicitly diagnosed.

**`jira-onboarding`** guides enterprise Atlassian solution architects and engineering organizations through translating complex operational procedures into auditable, 7-layer Jira architectures and executive Cadrage presentations without over-engineering custom fields or leaking confidential client terminology.

---

## ⚡ Capabilities at a Glance

<table><tbody><tr valign="top">
<td width="33%">

### 🔬 1. Socratic Discovery
Diagnose enterprise operations before prescribing topology:
- Topology boundaries (Company- vs. Team-Managed)
- Actor handoffs (MOA $\leftrightarrow$ MOE $\leftrightarrow$ QA $\leftrightarrow$ MEP)
- Regulatory visas & audit compliance gates

</td>
<td width="33%">

### 📐 2. 7-Layer Blueprinting
Produce complete, auditable Markdown specifications:
- Topology & Spaces
- Issue Type Hierarchy
- Workflow State Machines
- Minimal Custom Fields ($\le 10$)
- JQL Boards & Filters
- Separation-of-Duties RBAC
- 4-Week Rollout Roadmap

</td>
<td width="33%">

### 🛡️ 3. Audit & Executive Deck
Deterministic validation and Cadrage presentation:
- Zero-dependency static audit of state machines and forbidden terms
- Automated 10-slide 16:9 executive PowerPoint compiler (`.pptx`)
- Enforces zero confidential legacy tool leakage

</td>
</tr></tbody></table>

---

## 📐 System Architecture

`jira-onboarding` operates as a 4-stage pipeline translating operational constraints into validated Atlassian topologies and executive deliverables:

```mermaid
flowchart TD
    subgraph INTAKE["1. Socratic Discovery & Intake"]
        A["Architect Request"] --> B["SKILL.md (Intake Protocol)"]
        B --> C["Operational Diagnostic Interview"]
        C --> D[".agents/jira-context.md (Registry & Visas)"]
    end

    subgraph BLUEPRINT["2. 7-Layer Blueprinting Engine"]
        D --> E["references/jira-architecture-rubric.md"]
        E --> F["7-Layer Blueprint Compiler"]
        F --> G["docs/jira-architecture-blueprint.md"]
    end

    subgraph AUDIT["3. Static Verification Gate"]
        G --> H["scripts/audit_jira_blueprint.py"]
        H --> I{"Deterministic Gate"}
        I -->|"Violations / Forbidden Terms"| J["Remediate Architecture Spec"]
        J --> H
    end

    subgraph DELIVER["4. Deliverable Generation"]
        I -->|"Pass (Exit Code 0)"| K["scripts/generate_jira_deck.py"]
        I -->|"Pass (Exit Code 0)"| L["Audited Markdown Specification"]
        K --> M["Executive Presentation (deliverables/jira-cadrage.pptx)"]
    end
```

---

### ⚡ Harness Compatibility Matrix

🔑 **Zero External Dependencies** &middot; 🤖 **Universal Agent Load Contract**

```text
╭─ Harness Compatibility · jira-onboarding ────────────────────────────────────────────╮
│  ✓ Google Antigravity  loads     ~/.gemini/config/skills/jira-onboarding             │
│  ✓ Claude Code         loads     ~/.claude/skills/jira-onboarding                    │
│  ✓ Gemini CLI          loads     ~/.gemini/skills/jira-onboarding                    │
│  ✓ Cursor Workspace    loads     .cursor/skills/jira-onboarding                      │
│  ✓ Windsurf Workspace  loads     .windsurf/skills/jira-onboarding                    │
│  ✓ OpenAI Codex        loads     .agents/skills/jira-onboarding                      │
╰───────────────────────────────────────────────────────────── ✓ 6 of 6 harnesses load ─╯
```

---

## 🚀 Quickstart (30-Second Install)

Install `jira-onboarding` into your agent environment with a single command (requires only `git` and Python 3.9+; zero external runtime dependencies):

### Primary Agent Environments

```bash
# Google Antigravity
git clone --depth 1 https://github.com/agent-skills/jira-onboarding.git ~/.gemini/config/skills/jira-onboarding

# Claude Code
git clone --depth 1 https://github.com/agent-skills/jira-onboarding.git ~/.claude/skills/jira-onboarding

# Gemini CLI
git clone --depth 1 https://github.com/agent-skills/jira-onboarding.git ~/.gemini/skills/jira-onboarding
```

<details>
<summary><strong>Cursor, Windsurf & Codex Install (Click to expand)</strong></summary>

```bash
# Cursor (Project Workspace)
git clone --depth 1 https://github.com/agent-skills/jira-onboarding.git .cursor/skills/jira-onboarding

# Windsurf (Project Workspace)
git clone --depth 1 https://github.com/agent-skills/jira-onboarding.git .windsurf/skills/jira-onboarding

# OpenAI Codex CLI
git clone --depth 1 https://github.com/agent-skills/jira-onboarding.git .agents/skills/jira-onboarding
```

</details>

<details>
<summary><strong>Universal Multi-Harness Symlink Setup (Click to expand)</strong></summary>

For developers running multiple coding agents simultaneously:

```bash
git clone --depth 1 https://github.com/agent-skills/jira-onboarding.git ~/.agent-skills/jira-onboarding && \
  for d in ~/.gemini/config/skills ~/.claude/skills ~/.gemini/skills ~/.codex/skills; do \
    mkdir -p "$d" && ln -sfn ~/.agent-skills/jira-onboarding "$d/jira-onboarding"; \
  done
```

</details>

---

## 🎯 Trigger-to-Output Matrix

| When You Ask Your Agent... | Activated Skill | Deterministic Script / Check | Concrete Output Deliverable |
| :--- | :--- | :--- | :--- |
| *"Scope a new Jira space for banking homologation"* | `jira-onboarding` | Socratic intake diagnosis | `.agents/jira-context.md` with verified compliance gates |
| *"Draft 7-layer Jira architecture spec"* | `jira-onboarding` | Phase 2 structural blueprinting | 7-layer Markdown blueprint (`docs/jira-architecture-blueprint.md`) |
| *"Audit Jira blueprint for dead ends and forbidden terms"* | `jira-onboarding` | `scripts/audit_jira_blueprint.py` | Table report with exit codes (`0`/`1`), verified resolutions, and zero leaked terms |
| *"Generate executive Jira Cadrage presentation"* | `jira-onboarding` | `scripts/generate_jira_deck.py` | 10-slide 16:9 executive presentation (`deliverables/jira-cadrage.pptx`) |

---

## 🛠️ Standalone CLI Auditor & Deck Generator

`audit_jira_blueprint.py` is a standalone, zero-dependency tool that verifies Jira architecture specifications:

```bash
# 1. Audit blueprint for 7 layers, workflow soundness, and default forbidden terms
python3 scripts/audit_jira_blueprint.py docs/jira-architecture-blueprint.md --format table
# On Windows:
py scripts/audit_jira_blueprint.py docs/jira-architecture-blueprint.md --format table

# 2. Audit directory with custom client-specific forbidden terms
python3 scripts/audit_jira_blueprint.py deliverables/ --forbidden "Planview,Clarity,LegacyDept" --format table

# 3. Output structured JSON for CI/CD gates
python3 scripts/audit_jira_blueprint.py docs/jira-architecture-blueprint.md --format json

# 4. Compile 10-slide executive Cadrage PowerPoint presentation (.pptx)
python3 scripts/generate_jira_deck.py --blueprint docs/jira-architecture-blueprint.md --output deliverables/Cadrage_Jira.pptx
```

### Audit Rule Taxonomy

| Category | Rule ID | Description | Severity |
| :--- | :--- | :--- | :--- |
| **`TERMINOLOGY`** | `FORBIDDEN_TERM` | Confidential legacy tool names (Planview, Clarity) or department strings | `CRITICAL` |
| **`WORKFLOW`** | `WORKFLOW_SOUNDNESS` | Dead-end non-terminal statuses or terminal statuses missing Resolution post-function | `HIGH` |
| **`ARCHITECTURE`** | `ARCHITECTURE_LAYERS` | Missing one or more of the 7 foundational Jira architecture layers | `HIGH` |
| **`HYGIENE`** | `CUSTOM_FIELD_BLOAT` | Blueprints defining >10 custom fields without governance justification | `MEDIUM` |
| **`GOVERNANCE`** | `GOVERNANCE_VIOLATION` | Team-Managed project recommendations in regulated or audit-gated contexts | `CRITICAL` |

---

## 🧪 Validation & Quality Gates

`jira-onboarding` is continuously evaluated and verified using **NVIDIA SkillEvaluator**:

- **NVIDIA SkillEvaluator Score:** **100.0 / 100 (Grade A)**
- **Tier 1 Static Security & PII:** PASS
- **Self-Audit:** **CLEAN / 0 Findings**
- **Test Suite:** Automated verification via standard library `unittest`

To run verification locally:
```bash
# Deterministic skill verification
python3 scripts/verify_jira_skill.py

# Standalone blueprint audit
python3 scripts/audit_jira_blueprint.py references/jira-architecture-rubric.md --format table
```

---

## 📁 Repository Architecture

```text
jira-onboarding/
├── .github/
│   ├── workflows/ci.yml             # Automated GitHub Actions audit workflow
│   ├── ISSUE_TEMPLATE/              # Structured bug report & feature request forms
│   └── pull_request_template.md
├── SKILL.md                         # Core skill instructions (<500 lines, YAML frontmatter)
├── scripts/
│   ├── audit_jira_blueprint.py      # Zero-dependency Python 3 stdlib auditor
│   ├── generate_jira_deck.py        # Executive 10-slide Cadrage PowerPoint deck compiler
│   └── verify_jira_skill.py         # Deterministic stdlib verification script
├── tests/
│   └── test_audit_jira_blueprint.py # Standard library unit tests
├── references/
│   ├── jira-architecture-rubric.md  # 7-layer design criteria & state machine tables
│   └── deck-specification-guide.md  # 10-slide executive Cadrage layout guide
├── assets/
│   ├── demo.gif                     # Visual demonstration asset
│   └── demo.tape                    # Charm vhs recording script
├── .agents/
│   └── jira-context.md              # Engagement context & forbidden terms registry
├── CONTRIBUTING.md                  # Open Agent Skills Standard contribution guidelines
├── CODE_OF_CONDUCT.md               # Contributor Covenant Code of Conduct (v2.1)
├── SECURITY.md                      # Responsible vulnerability disclosure policy
├── SUPPORT.md                       # Support channels and issue reporting
├── LICENSE                          # Permissive MIT License
└── README.md                        # Enterprise documentation & quickstart
```

---

## 🤝 Community & Governance

We are committed to maintaining a welcoming, inclusive, and transparent open-source community:

- **[Contributing Guidelines](CONTRIBUTING.md):** The 5 Pillars of the Open Agent Skills Standard, zero-dependency rules, and PR checklist.
- **[Code of Conduct](CODE_OF_CONDUCT.md):** Contributor Covenant 2.1 standards and enforcement responsibilities.
- **[Security Policy](SECURITY.md):** Responsible vulnerability reporting, response SLAs, and threat model.
- **[Support & Help](SUPPORT.md):** Where to get help, report issues, or request new templates.
- **[License](LICENSE):** Permissive MIT License for open community adoption.
