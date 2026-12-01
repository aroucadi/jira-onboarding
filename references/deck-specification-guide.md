# Executive Cadrage Deck Specification & Styling Guide

This reference defines the exact 10-slide consulting structure, visual hierarchy, color palette, and Markdown parsing conventions used by `scripts/generate_jira_deck.py`.

---

## 1. Visual Identity & `python-pptx` Styling Rules

All generated decks target **16:9 Widescreen (`13.333 in x 7.5 in`)** with high executive scannability (McKinsey / BCG / Tier-1 banking Cadrage aesthetic).

### Corporate Color Palette

| Token | Hex | RGB | Usage |
| :--- | :--- | :--- | :--- |
| `NAVY_PRIMARY` | `#0F2537` | `(15, 37, 55)` | Title slide canvas, primary slide headers, table headers |
| `SLATE_DARK` | `#1E293B` | `(30, 41, 59)` | Primary body copy, card titles |
| `STEEL_MUTED` | `#64748B` | `(100, 116, 139)` | Subtitles, metadata labels, slide footers |
| `ACCENT_BLUE` | `#0284C7` | `(2, 132, 199)` | Key highlights, left accent bars, active badges, flow arrows |
| `SURFACE_BG` | `#FFFFFF` | `(255, 255, 255)` | Main content slide background |
| `CARD_FILL` | `#F8FAFC` | `(248, 250, 252)` | Elevated panel/card backgrounds |
| `BORDER_LIGHT` | `#CBD5E1` | `(203, 213, 225)` | Subtle 1pt card and table outlines |
| `BADGE_SUCCESS` | `#059669` | `(5, 150, 105)` | Done / Approved / Responsible (`R`) pill callouts |
| `BADGE_WARNING` | `#D97706` | `(217, 119, 6)` | UAT / Visa Gate / Accountable (`A`) pill callouts |
| `BADGE_ALERT` | `#B91C1C` | `(185, 28, 28)` | Governance Hard Blockers / Escalation callouts |

### Typography & Layout Discipline
- **Font Family:** `Calibri` (cross-platform universal safe fallback in PowerPoint, Keynote, and LibreOffice).
- **Hierarchy:**
  - Cover Title: `34pt Bold` (White on Navy)
  - Slide Action Title: `22pt Bold` (`NAVY_PRIMARY`) — always state the *takeaway*, not just a topic label.
  - Slide Subtitle / Kicker: `11pt Bold Uppercase` (`ACCENT_BLUE`) above the title.
  - Card Heading: `13pt Bold` (`NAVY_PRIMARY`)
  - Body / Bullet Copy: `11pt Regular` (`SLATE_DARK`), max 5 bullets per card, max 14 words per bullet.
  - Table Cells: `9.5pt -- 10pt`, generous padding, alternating soft row shading (`#FFFFFF` / `#F8FAFC`).
- **Margins & Whitespace:** Maintain minimum `0.6 in` left/right margins and a consistent `0.35 in` footer bar displaying `Entity | Procedure Ref | Confidentiality Notice` on the left and `Slide X / 10` on the right.

---

## 2. Mandatory 10-Slide Executive Cadrage Blueprint

| Slide # | Section Kicker | Slide Layout & Visual Components | Mandatory Content Elements |
| :---: | :--- | :--- | :--- |
| **1** | `CADRAGE EXECUTIF` | **Dark Navy Cover Slide** with left Accent Bar + 3 Metadata Pill Badges | Project Title, Subtitle, Entity Name, Target Procedure Ref (e.g., `NP_234.02`), Sponsor/Date metadata |
| **2** | `CONTEXTE & ENJEUX` | **2-Column Before/After Comparison Cards** (Left: Pain Points with Alert accent; Right: Target Jira Outcomes with Success accent) | Manual chaos replaced (Excel/email tracking, lost visas, opaque status) vs. 4 measurable Jira objectives |
| **3** | `ARCHITECTURE ESPACE` | **2-Panel Space Architecture** (Left 38%: Dark/Soft Company-Managed Space Key Identity Card; Right 62%: 3 Stacked Operational Pillar Cards) | Project Key, Company-Managed Topology, Scheme Governance + Pillar 1 (Intake & Hierarchy), Pillar 2 (Gated Workflows), Pillar 3 (360° Pilotage) |
| **4** | `WORKFLOW & GOUVERNANCE` | **Horizontal Chevron State Machine** (Top) + **Transition Control Summary Cards** (Bottom) | End-to-end MOA -> MOE -> QA/UAT -> Ops flow showing exact statuses, transition ownership, and zero dead-ends |
| **5** | `VISAS & HOMOLOGATION` | **Governance Gatekeeper Table** + **Separation-of-Duties Callout Banner** | Explicit Visa checkpoints (Cadrage, Security, Recette UAT, MEP), mandatory validators, Resolution post-functions, and audit immutability rule |
| **6** | `GOUVERNANCE & RACI` | **Color-Coded RACI Matrix Table** (MOA, MOE, QA/Recette, Pilotage/COPIL, Ops) | 7--8 key lifecycle activities with color-coded `R`, `A`, `C`, `I` badges and clear legend bar |
| **7** | `PILOTAGE 360°` | **Executive COPIL Board Wireframe Card** (Left) + **JQL & KPI Callout Panel** (Right) | Management 360° Board columns, Swimlanes by Sponsor Entity, Card Color RAG rules, and base JQL filter |
| **8** | `EXECUTION EQUIPE` | **Team Kanban Board Visual** (Left) + **WIP Limits & Custom Field Discipline Panel** (Right) | Team Execution Kanban columns with WIP limits, standard-field-first proof ($\le 10$ custom fields), and Create/Edit/View screen discipline |
| **9** | `FEUILLE DE ROUTE` | **4-Week Phased Rollout Chevron Timeline** (4 vertical milestone cards: W1 -> W2 -> W3 -> W4) | Week 1 Config -> Week 2 Coach Pilot -> Week 3 Training -> Week 4 GA & Hypercare with concrete deliverables per week |
| **10** | `PILOTAGE & PROCHAINES ETAPES` | **Pilot Governance Charter** (Left: Pilot Squad & Success KPIs; Right: Immediate Decisions Needed from COPIL) | Named Pilot Coach roles, adoption KPIs, Go/No-Go decision gates, and immediate next-step checklist |

---

## 3. Blueprint Markdown Contract for `generate_jira_deck.py`

`scripts/generate_jira_deck.py` extracts structured metadata from your 7-layer Markdown blueprint and `.agents/jira-context.md`. To maximize automatic extraction fidelity, include these clean markers in your blueprint:

- **Metadata Header / Context File:**
  - `- **Entity Name:** <Entity>`
  - `- **Procedure Reference:** <e.g., NP_234.02>`
  - `- **Project Key:** <e.g., FINOPS>`
  - `- **Project Type:** Company-Managed`
  - `- **Rollout Start Date:** <YYYY-MM-DD>`
- **Layer Headings:** Use `## Layer 1:` through `## Layer 7:` headings.
- **Workflow Transitions:** Include explicit `Status A -> Status B` lines or a Markdown transition table under `## Layer 3`.
- **JQL Blocks:** Enclose COPIL and Team Kanban queries inside ` ```jql ` fenced code blocks under `## Layer 5`.

If any optional subsection is omitted from the blueprint, `generate_jira_deck.py` falls back cleanly to enterprise-grade, sanitized defaults (zero forbidden legacy tool names) so the deck always compiles cleanly.
