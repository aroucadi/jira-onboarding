#!/usr/bin/env python3
"""
generate_jira_deck.py — Executive 16:9 Jira Cadrage Presentation Generator.

Builds a clean, corporate 10-slide PowerPoint deck (.pptx) from a 7-layer Jira
architecture Markdown blueprint and optional `.agents/jira-context.md` file.

Styling Standard:
  - 16:9 Widescreen (13.333" x 7.5")
  - Corporate Navy / Slate / Steel / Accent Blue palette
  - Elevated card containers, pill callouts, 2-panel architecture, workflow chevrons,
    color-coded RACI matrix, dual-board visual views, and 4-week rollout roadmap.

Dependency:
  - python-pptx (`pip install python-pptx`) — handled gracefully if missing.
"""

from __future__ import annotations

import argparse
import datetime
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

try:
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.util import Inches, Pt
except ImportError:
    print(
        "ERROR: Missing required dependency 'python-pptx'.\n"
        "Install it in your active Python environment with:\n\n"
        "    pip install python-pptx\n\n"
        "Then re-run generate_jira_deck.py.",
        file=sys.stderr,
    )
    sys.exit(2)


# ---------------------------------------------------------------------------
# Corporate Palette & Typography Constants
# ---------------------------------------------------------------------------

NAVY_PRIMARY = RGBColor(15, 37, 55)     # #0F2537
NAVY_MID = RGBColor(26, 54, 80)         # #1A3650
SLATE_DARK = RGBColor(30, 41, 59)       # #1E293B
STEEL_MUTED = RGBColor(100, 116, 139)   # #64748B
ACCENT_BLUE = RGBColor(2, 132, 199)     # #0284C7
ACCENT_SOFT = RGBColor(224, 242, 254)   # #E0F2FE
WHITE = RGBColor(255, 255, 255)
CARD_FILL = RGBColor(248, 250, 252)     # #F8FAFC
ROW_ALT = RGBColor(241, 245, 249)       # #F1F5F9
BORDER_LIGHT = RGBColor(203, 213, 225)  # #CBD5E1
BADGE_SUCCESS = RGBColor(5, 150, 105)   # #059669
SUCCESS_SOFT = RGBColor(209, 250, 229)  # #D1FAE5
BADGE_WARNING = RGBColor(217, 119, 6)   # #D97706
WARNING_SOFT = RGBColor(254, 243, 199)  # #FEF3C7
BADGE_ALERT = RGBColor(185, 28, 28)     # #B91C1C
ALERT_SOFT = RGBColor(254, 226, 226)    # #FEE2E2

FONT_FAMILY = "Calibri"
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
TOTAL_SLIDES = 10


# ---------------------------------------------------------------------------
# Blueprint & Context Markdown Parser
# ---------------------------------------------------------------------------


def extract_field(text: str, labels: Sequence[str], default: str) -> str:
    """Extract value from Markdown bullet/table lines matching `**Label:** Value`."""
    for label in labels:
        pattern = re.compile(
            rf"(?:\*\*{re.escape(label)}:?\*\*|{re.escape(label)}:)\s*`?([^`\n|]+)`?",
            re.IGNORECASE,
        )
        m = pattern.search(text)
        if m:
            val = m.group(1).strip().strip("*").strip()
            if val and not val.startswith("["):
                return val
    return default


def extract_workflow_states(text: str) -> List[str]:
    """Extract ordered workflow statuses from `[A] -> [B]` chains in blueprint."""
    states: List[str] = []
    seen: set[str] = set()
    for line in text.splitlines():
        if re.search(r"\b(initiative|week\s*\d|phase\s*\d)\b", line, re.IGNORECASE):
            continue
        if "[" in line and ("->" in line or "→" in line):
            parts = re.split(r"\s*(?:->|→)\s*", line)
            for p in parts:
                m = re.search(r"\[([^\[\]]{2,35})\]", p)
                if m:
                    s = m.group(1).strip()
                    key = s.lower()
                    if key not in seen and not key.startswith(("place", "status ")):
                        seen.add(key)
                        states.append(s)
        if len(states) >= 7:
            break
    if len(states) < 4:
        return [
            "Backlog",
            "Cadrage MOA",
            "Ready for Dev",
            "In Development",
            "Code Review",
            "Recette UAT",
            "Done",
        ]
    return states[:7]


def extract_jql_blocks(text: str) -> List[str]:
    """Extract fenced ```jql code blocks from the blueprint."""
    blocks = re.findall(r"```jql\s*\n(.*?)```", text, re.DOTALL | re.IGNORECASE)
    return [b.strip() for b in blocks if b.strip()]


def load_deck_model(
    blueprint_path: Optional[Path],
    context_path: Optional[Path],
    cli_title: str,
    cli_entity: str,
    cli_procedure: str,
) -> Dict[str, Any]:
    """Parse blueprint and context markdown into a structured presentation model."""
    bp_text = blueprint_path.read_text(encoding="utf-8", errors="replace") if blueprint_path else ""
    ctx_text = context_path.read_text(encoding="utf-8", errors="replace") if context_path else ""
    combined = f"{ctx_text}\n\n{bp_text}"

    entity = cli_entity or extract_field(
        combined, ("Entity Name", "Target Entity", "Organization", "Department"), "Enterprise Operations & IT"
    )
    procedure = cli_procedure or extract_field(
        combined, ("Procedure Reference", "Target Procedure", "Regulatory Procedure", "Governance Ref"), "NP_234.02"
    )
    project_key = extract_field(combined, ("Project Key", "Space Key", "Primary Key"), "GOVOPS")
    project_name = extract_field(combined, ("Project Name", "Space Name"), f"{entity} — Delivery & Governance")
    project_type = extract_field(combined, ("Project Type", "Topology"), "Company-Managed")
    sponsor = extract_field(combined, ("Sponsor", "Executive Sponsor", "Project Lead"), "Direction Pilotage & IT")
    rollout_start = extract_field(
        combined, ("Rollout Start Date", "Target Start", "Kickoff Date"), datetime.date.today().isoformat()
    )

    title = cli_title or f"Cadrage Jira Entreprise — {entity}"
    states = extract_workflow_states(bp_text)
    jql_blocks = extract_jql_blocks(bp_text)

    copil_jql = jql_blocks[0] if len(jql_blocks) >= 1 else (
        f'project = "{project_key}" AND issuetype in (Initiative, Epic, "Demande Metier") '
        "AND statusCategory != Done ORDER BY priority DESC, duedate ASC"
    )
    kanban_jql = jql_blocks[1] if len(jql_blocks) >= 2 else (
        f'project = "{project_key}" AND issuetype in (Story, Task, Bug, "Recette UAT") '
        "AND (statusCategory != Done OR resolved >= -14d) ORDER BY Rank ASC"
    )

    return {
        "title": title,
        "entity": entity,
        "procedure": procedure,
        "project_key": project_key,
        "project_name": project_name,
        "project_type": project_type,
        "sponsor": sponsor,
        "rollout_start": rollout_start,
        "date_str": datetime.date.today().strftime("%Y-%m-%d"),
        "workflow_states": states,
        "copil_jql": copil_jql,
        "kanban_jql": kanban_jql,
    }


# ---------------------------------------------------------------------------
# Reusable Slide Styling Primitives
# ---------------------------------------------------------------------------


def set_slide_bg(slide: Any, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor,
    border_color: Optional[RGBColor] = None,
    border_pt: float = 1.0,
    rounded: bool = False,
) -> Any:
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if border_color is not None:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(border_pt)
    else:
        shape.line.fill.background()
    if rounded and shape.adjustments:
        shape.adjustments[0] = 0.08
    return shape


def add_textbox(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    font_size: float = 11,
    bold: bool = False,
    color: RGBColor = SLATE_DARK,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
) -> Any:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = FONT_FAMILY
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb


def add_bullets(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    items: Sequence[Tuple[str, str]],
    font_size: float = 10.5,
    space_after: float = 7,
) -> Any:
    """Render bold-lead bullets cleanly inside a bounding box."""
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)

    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        r_dot = p.add_run()
        r_dot.text = "•  "
        r_dot.font.name = FONT_FAMILY
        r_dot.font.size = Pt(font_size)
        r_dot.font.bold = True
        r_dot.font.color.rgb = ACCENT_BLUE

        if lead:
            r_lead = p.add_run()
            r_lead.text = f"{lead}: "
            r_lead.font.name = FONT_FAMILY
            r_lead.font.size = Pt(font_size)
            r_lead.font.bold = True
            r_lead.font.color.rgb = NAVY_PRIMARY

        r_body = p.add_run()
        r_body.text = body
        r_body.font.name = FONT_FAMILY
        r_body.font.size = Pt(font_size)
        r_body.font.color.rgb = SLATE_DARK
    return tb


def add_badge(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    fill_color: RGBColor,
    text_color: RGBColor = WHITE,
    font_size: float = 9.5,
) -> Any:
    pill = add_rect(slide, left, top, width, height, fill_color, rounded=True)
    tf = pill.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = text
    run.font.name = FONT_FAMILY
    run.font.size = Pt(font_size)
    run.font.bold = True
    run.font.color.rgb = text_color
    return pill


def add_card(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    accent_color: RGBColor = ACCENT_BLUE,
    fill_color: RGBColor = CARD_FILL,
) -> None:
    add_rect(slide, left, top, width, height, fill_color, BORDER_LIGHT, border_pt=1.0, rounded=True)
    add_rect(slide, left, top, width, 0.08, accent_color)
    add_textbox(slide, left + 0.18, top + 0.16, width - 0.36, 0.36, title, font_size=13, bold=True, color=NAVY_PRIMARY)


def add_chrome(slide: Any, kicker: str, title: str, slide_num: int, model: Dict[str, Any]) -> None:
    """Apply consistent executive header and footer chrome to content slides (2-10)."""
    set_slide_bg(slide, WHITE)
    # Top accent hairline
    add_rect(slide, 0.0, 0.0, 13.333, 0.08, NAVY_PRIMARY)
    add_textbox(slide, 0.6, 0.22, 8.0, 0.26, kicker.upper(), font_size=10, bold=True, color=ACCENT_BLUE)
    add_textbox(slide, 0.6, 0.46, 11.8, 0.48, title, font_size=21, bold=True, color=NAVY_PRIMARY)
    add_rect(slide, 0.6, 0.98, 12.133, 0.02, BORDER_LIGHT)

    # Footer bar
    add_rect(slide, 0.6, 7.05, 12.133, 0.015, BORDER_LIGHT)
    footer_left = f"{model['entity']}  |  Procedure {model['procedure']}  |  Jira Onboarding Cadrage"
    add_textbox(slide, 0.6, 7.11, 9.5, 0.28, footer_left, font_size=8.5, color=STEEL_MUTED)
    add_textbox(
        slide,
        11.2,
        7.11,
        1.533,
        0.28,
        f"Slide {slide_num} / {TOTAL_SLIDES}",
        font_size=8.5,
        bold=True,
        color=STEEL_MUTED,
        align=PP_ALIGN.RIGHT,
    )


def style_table(
    table: Any,
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    col_widths: Sequence[float],
    font_size: float = 9.5,
    raci_mode: bool = False,
) -> None:
    """Apply crisp corporate styling to a python-pptx table."""
    for idx, w in enumerate(col_widths):
        table.columns[idx].width = Inches(w)

    # Header row
    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY_PRIMARY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if (raci_mode and c_idx > 0) else PP_ALIGN.LEFT
        run = p.add_run()
        run.text = h_text
        run.font.name = FONT_FAMILY
        run.font.size = Pt(font_size)
        run.font.bold = True
        run.font.color.rgb = WHITE

    # Data rows
    for r_idx, row_data in enumerate(rows, start=1):
        bg = WHITE if r_idx % 2 == 1 else ROW_ALT
        for c_idx, val in enumerate(row_data):
            cell = table.cell(r_idx, c_idx)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if (raci_mode and c_idx > 0) else PP_ALIGN.LEFT
            run = p.add_run()
            run.text = val
            run.font.name = FONT_FAMILY
            run.font.size = Pt(font_size)
            run.font.bold = c_idx == 0 or (raci_mode and val in {"R", "A", "R/A"})
            run.font.color.rgb = SLATE_DARK

            if raci_mode and c_idx > 0:
                code = val.strip().upper()
                if code == "R":
                    cell.fill.fore_color.rgb = SUCCESS_SOFT
                    run.font.color.rgb = BADGE_SUCCESS
                elif code in {"A", "R/A"}:
                    cell.fill.fore_color.rgb = WARNING_SOFT
                    run.font.color.rgb = BADGE_WARNING
                elif code == "C":
                    cell.fill.fore_color.rgb = ACCENT_SOFT
                    run.font.color.rgb = ACCENT_BLUE
                elif code == "I":
                    cell.fill.fore_color.rgb = ROW_ALT
                    run.font.color.rgb = STEEL_MUTED


# ---------------------------------------------------------------------------
# 10 Executive Cadrage Slide Builders
# ---------------------------------------------------------------------------


def build_slide_01_cover(prs: Presentation, m: Dict[str, Any]) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, NAVY_PRIMARY)
    add_rect(slide, 0.0, 0.0, 0.35, 7.5, ACCENT_BLUE)
    add_rect(slide, 0.85, 1.25, 2.6, 0.34, ACCENT_BLUE, rounded=True)
    add_textbox(
        slide, 0.85, 1.26, 2.6, 0.32, "EXECUTIVE CADRAGE", font_size=10, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
    )

    add_textbox(slide, 0.85, 1.85, 11.4, 1.4, m["title"], font_size=34, bold=True, color=WHITE)
    add_textbox(
        slide,
        0.85,
        3.25,
        10.8,
        0.8,
        "Enterprise Jira Architecture Blueprint, Visa Governance Model, Multi-Board Ecosystem & 4-Week Rollout Roadmap",
        font_size=15,
        color=ACCENT_SOFT,
    )

    add_rect(slide, 0.85, 4.35, 11.6, 0.02, NAVY_MID)

    # 4 Metadata Cards across bottom
    meta_cards = [
        ("ENTITY / SCOPE", m["entity"]),
        ("TARGET PROCEDURE", m["procedure"]),
        ("PROJECT TOPOLOGY", f"{m['project_key']} ({m['project_type']})"),
        ("SPONSOR & DATE", f"{m['sponsor']} | {m['date_str']}"),
    ]
    for idx, (lbl, val) in enumerate(meta_cards):
        x = 0.85 + idx * 2.95
        add_rect(slide, x, 4.75, 2.75, 1.25, NAVY_MID, ACCENT_BLUE, border_pt=0.75, rounded=True)
        add_textbox(slide, x + 0.16, 4.90, 2.43, 0.28, lbl, font_size=8.5, bold=True, color=ACCENT_SOFT)
        add_textbox(slide, x + 0.16, 5.22, 2.43, 0.65, val, font_size=11.5, bold=True, color=WHITE)


def build_slide_02_challenge(prs: Presentation, m: Dict[str, Any]) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(
        slide,
        "01 — Context & Strategic Objectives",
        "Replacing fragmented manual tracking with an auditable, single-source Jira operating model",
        2,
        m,
    )

    # Left Card: Current Chaos
    add_card(slide, 0.6, 1.25, 5.85, 5.45, "Current Operational Friction (Manual Status Quo)", BADGE_ALERT)
    add_bullets(
        slide,
        0.82,
        1.88,
        5.4,
        4.5,
        [
            ("Scattered Trackers", "Excel sheets, email chains, and chat threads create conflicting delivery dates."),
            ("Opaque Handoffs", "Unclear ownership transitions between Business (MOA), Engineering (MOE), and QA/UAT."),
            ("Fragile Audit Trails", f"Regulatory visas ({m['procedure']}) buried in email attachments risk audit findings."),
            ("Delayed COPIL Reporting", "Weekly manual slide assembly consumes PMO hours and shows stale status."),
            ("Uncontrolled Scope", "Missing intake validators allow incomplete demands to enter engineering."),
        ],
        font_size=11,
        space_after=11,
    )

    # Right Card: Target Outcomes
    add_card(slide, 6.88, 1.25, 5.85, 5.45, "Target Jira Operating Objectives (Governed State)", BADGE_SUCCESS)
    add_bullets(
        slide,
        7.10,
        1.88,
        5.4,
        4.5,
        [
            ("Single Source of Truth", f"Centralized Company-Managed space ({m['project_key']}) for all demands and changes."),
            ("Enforced Visa Gates", "Mandatory workflow validators and Separation of Duties before UAT and MEP."),
            ("Real-Time COPIL 360°", "Live portfolio board and Jira Timeline eliminating manual status consolidation."),
            ("Frictionless Execution", "Lean Create screens (<= 10 custom fields) paired with WIP-limited team Kanban."),
            ("Rapid 4-Week Adoption", "Phased pilot with Key Coaches ensuring zero operational disruption at cutover."),
        ],
        font_size=11,
        space_after=11,
    )


def build_slide_03_space_architecture(prs: Presentation, m: Dict[str, Any]) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(
        slide,
        "02 — Space Architecture (Layers 1 & 2)",
        f"2-Panel Architecture: Governed Company-Managed space '{m['project_key']}' powering three pillars",
        3,
        m,
    )

    # Left Panel (38%): Company-Managed Identity Card
    add_rect(slide, 0.6, 1.25, 4.55, 5.45, NAVY_PRIMARY, rounded=True)
    add_badge(slide, 0.85, 1.50, 2.35, 0.34, m["project_type"].upper(), ACCENT_BLUE)
    add_textbox(slide, 0.85, 2.02, 4.05, 0.65, m["project_key"], font_size=32, bold=True, color=WHITE)
    add_textbox(slide, 0.85, 2.68, 4.05, 0.55, m["project_name"], font_size=13, bold=True, color=ACCENT_SOFT)
    add_rect(slide, 0.85, 3.35, 4.05, 0.02, NAVY_MID)

    specs = [
        ("Governance Model", "Shared Schemes + Centralized Admin"),
        ("Compliance Scope", f"Procedure {m['procedure']} Audit Ready"),
        ("Issue Hierarchy", "Initiative -> Epic -> Story/Task/Bug"),
        ("Domain Gates", "Demande Metier, Visa Securite, Recette UAT"),
        ("Partitioning", "Native Components + FixVersions"),
    ]
    y_pos = 3.55
    for k, v in specs:
        add_textbox(slide, 0.85, y_pos, 4.05, 0.22, k.upper(), font_size=8.5, bold=True, color=ACCENT_SOFT)
        add_textbox(slide, 0.85, y_pos + 0.19, 4.05, 0.28, v, font_size=10.5, color=WHITE)
        y_pos += 0.58

    # Right Panel (62%): 3 Operational Pillars
    pillars = [
        (
            "Pillar 1 — Structured Intake & Minimal Data Model (Layers 2 & 4)",
            ACCENT_BLUE,
            "Standardized Demande Metier intake via lean Create Screens. Standard fields (Components, Priority, FixVersions) prioritized first; strictly <= 10 custom fields.",
        ),
        (
            "Pillar 2 — Gated State Machines & RBAC Compliance (Layers 3 & 6)",
            BADGE_WARNING,
            "Explicit MOA -> MOE -> QA/Recette UAT -> Ops transitions enforced by role Conditions, Visa Validators, Resolution Post-Functions, and disabled Delete permissions.",
        ),
        (
            "Pillar 3 — Dual-Horizon Boards & Live Roadmaps (Layer 5)",
            BADGE_SUCCESS,
            "Two synchronized views over the same data: Management COPIL 360° Portfolio Board + Advanced Roadmaps Timeline for leadership, and WIP-limited Kanban for teams.",
        ),
    ]
    for idx, (ptitle, pcolor, pbody) in enumerate(pillars):
        top = 1.25 + idx * 1.88
        add_card(slide, 5.45, top, 7.28, 1.68, ptitle, pcolor)
        add_textbox(slide, 5.65, top + 0.62, 6.88, 0.92, pbody, font_size=11, color=SLATE_DARK)


def build_slide_04_workflow(prs: Presentation, m: Dict[str, Any]) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(
        slide,
        "03 — End-to-End Workflow State Machine (Layer 3)",
        "Clear actor handoffs with zero dead-end statuses and automated resolution integrity",
        4,
        m,
    )

    states = m["workflow_states"]
    n = len(states)
    total_w = 12.133
    gap = 0.12
    box_w = (total_w - gap * (n - 1)) / n

    # Chevron Progression Strip
    for idx, st in enumerate(states):
        x = 0.6 + idx * (box_w + gap)
        if idx == n - 1:
            fill = BADGE_SUCCESS
        elif "uat" in st.lower() or "review" in st.lower() or "visa" in st.lower():
            fill = BADGE_WARNING
        elif idx <= 1:
            fill = NAVY_PRIMARY
        else:
            fill = ACCENT_BLUE

        chev = slide.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(x), Inches(1.45), Inches(box_w), Inches(0.95))
        chev.fill.solid()
        chev.fill.fore_color.rgb = fill
        chev.line.fill.background()
        tf = chev.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = st
        run.font.name = FONT_FAMILY
        run.font.size = Pt(10.5)
        run.font.bold = True
        run.font.color.rgb = WHITE

    # 3 Operational Control Cards beneath chevron
    cards = [
        (
            "1. Upstream Intake (MOA)",
            NAVY_PRIMARY,
            [
                ("Entry Gate", "Mandatory Summary, Business Value, Sponsor Entity & Procedure Ref."),
                ("Rejection Path", "Invalid demands transition cleanly to Rejected (Resolution = Won't Do)."),
                ("No Unshaped Work", "Only MOA + MOE co-validated items enter Ready for Dev."),
            ],
        ),
        (
            "2. Build & Peer Review (MOE)",
            ACCENT_BLUE,
            [
                ("Auto-Assignment", "Post-functions route tickets automatically to squad queues."),
                ("Peer Independence", "Code Review condition blocks Assignee from self-approving."),
                ("Rework Loop", "Failed reviews or UAT defects return cleanly to In Development."),
            ],
        ),
        (
            "3. UAT & Closure (QA / Ops)",
            BADGE_SUCCESS,
            [
                ("UAT Gatekeeper", "Recette UAT requires explicit PV/Homologation Visa validator."),
                ("Terminal Hygiene", "Every Done/Rejected path sets Resolution via Post-Function."),
                ("Immutable Audit", "Zero Delete permissions; reopen transitions clear Resolution."),
            ],
        ),
    ]
    for idx, (ctitle, ccolor, citems) in enumerate(cards):
        x = 0.6 + idx * 4.13
        add_card(slide, x, 2.75, 3.88, 3.95, ctitle, ccolor)
        add_bullets(slide, x + 0.16, 3.38, 3.56, 3.15, citems, font_size=10, space_after=9)


def build_slide_05_visa_governance(prs: Presentation, m: Dict[str, Any]) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(
        slide,
        "04 — Visa Governance & Separation of Duties (Layers 3 & 6)",
        f"Compliance controls enforcing {m['procedure']} validators and tamper-proof audit trails",
        5,
        m,
    )

    headers = ["Governance Gate", "Transition", "Authorized Role (Condition)", "Mandatory Validator", "Post-Function"]
    rows = [
        ["Cadrage Sign-Off", "Cadrage MOA -> Ready for Dev", "MOA Lead + MOE Tech Lead", "Acceptance Criteria & Scope filled", "Route to MOE Queue"],
        ["Security Visa", "Under Review -> Approved", "Compliance / Security (not Reporter)", "Risk Level & Security Assessment", "Stamp Visa Date & Resolution"],
        ["Peer Code Review", "Code Review -> Recette UAT", "Peer Developer (not Assignee)", "PR Link & Automated Test Proof", "Assign to QA / Recette"],
        ["UAT Homologation", "Recette UAT -> Ready for MEP", "QA Lead + MOA Business Validator", "UAT PV Attached; 0 Critical Bugs", "Stamp UAT Sign-off Date"],
        ["Production Closure", "Ready for MEP -> Done", "Release Manager / Ops", "Deployment / Change ID populated", "Set Resolution = Done"],
    ]

    tbl_shape = slide.shapes.add_table(len(rows) + 1, 5, Inches(0.6), Inches(1.28), Inches(12.133), Inches(3.85))
    style_table(tbl_shape.table, headers, rows, [1.85, 2.55, 2.65, 2.85, 2.233], font_size=9.5)

    # Bottom Separation-of-Duties Banner
    add_rect(slide, 0.6, 5.40, 12.133, 1.32, ALERT_SOFT, BADGE_ALERT, border_pt=1.0, rounded=True)
    add_badge(slide, 0.82, 5.60, 2.45, 0.34, "REGULATORY GUARDRAIL", BADGE_ALERT)
    add_textbox(
        slide,
        3.45,
        5.55,
        9.05,
        1.05,
        f"Separation of Duties ({m['procedure']}): Reporters (MOA) cannot approve Security/Compliance Visas; "
        "Developers (MOE) cannot self-approve Code Review or UAT Homologation; Delete Issues is disabled for all "
        "operational roles to preserve immutable audit history.",
        font_size=11,
        bold=True,
        color=NAVY_PRIMARY,
    )


def build_slide_06_raci(prs: Presentation, m: Dict[str, Any]) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(
        slide,
        "05 — Cross-Functional RACI Matrix (Layer 6)",
        "Unambiguous accountability across MOA, MOE, QA/Recette, Pilotage, and Operations",
        6,
        m,
    )

    headers = ["Lifecycle Activity / Governance Deliverable", "MOA (Business)", "MOE (Eng)", "QA / Recette", "Pilotage / COPIL", "Ops / Release"]
    rows = [
        ["1. Demand Intake & Business Value Framing", "R", "C", "I", "A", "I"],
        ["2. Technical Sizing & Architectural Feasibility", "C", "R/A", "C", "I", "C"],
        ["3. Development, Unit Tests & Peer Code Review", "I", "R/A", "I", "I", "I"],
        ["4. Security & Regulatory Visa Assessment", "C", "C", "C", "A", "I"],
        ["5. Recette UAT Execution & Defect Triage", "C", "C", "R", "I", "I"],
        ["6. Formal UAT Homologation Go/No-Go Sign-Off", "A", "I", "R", "I", "C"],
        ["7. Production MEP Deployment & Final Closure", "I", "C", "I", "I", "R/A"],
        ["8. COPIL 360° Portfolio Review & Escalation", "C", "C", "I", "R/A", "I"],
    ]

    tbl_shape = slide.shapes.add_table(len(rows) + 1, 6, Inches(0.6), Inches(1.25), Inches(12.133), Inches(4.75))
    style_table(tbl_shape.table, headers, rows, [4.633, 1.5, 1.5, 1.5, 1.5, 1.5], font_size=10, raci_mode=True)

    # Legend Strip
    legend = [
        ("R = Responsible (Executes)", SUCCESS_SOFT, BADGE_SUCCESS),
        ("A = Accountable (Final Sign-Off)", WARNING_SOFT, BADGE_WARNING),
        ("C = Consulted (Input Required)", ACCENT_SOFT, ACCENT_BLUE),
        ("I = Informed (Read-Only Visibility)", ROW_ALT, STEEL_MUTED),
    ]
    for idx, (text, bg, fg) in enumerate(legend):
        x = 0.6 + idx * 3.08
        add_badge(slide, x, 6.28, 2.90, 0.40, text, bg, text_color=fg, font_size=9.5)


def build_slide_07_copil_board(prs: Presentation, m: Dict[str, Any]) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(
        slide,
        "06 — Multi-Board Ecosystem: Management 360° (Layer 5)",
        "COPIL 360° Board gives executives live portfolio health, RAG alerts, and timeline rollups",
        7,
        m,
    )

    # Left: Board Mockup Visual
    add_card(slide, 0.6, 1.25, 7.65, 5.45, f"COPIL 360° Board — Space {m['project_key']} (Swimlanes: Sponsor Entity)", NAVY_PRIMARY)
    cols = [
        ("Cadrage MOA", NAVY_PRIMARY, ["EPIC-104 Regulatory Update", "EPIC-109 KYC Workflow"]),
        ("In Delivery", ACCENT_BLUE, ["EPIC-098 Payment Rail v2", "EPIC-101 Audit Export"]),
        ("Recette UAT", BADGE_WARNING, ["EPIC-092 Visa Portal"]),
        ("Ready MEP", BADGE_SUCCESS, ["EPIC-087 Core Reporting"]),
    ]
    for idx, (cname, ccol, tickets) in enumerate(cols):
        cx = 0.80 + idx * 1.83
        add_rect(slide, cx, 1.88, 1.72, 4.55, WHITE, BORDER_LIGHT, border_pt=0.75, rounded=True)
        add_rect(slide, cx, 1.88, 1.72, 0.36, ccol)
        add_textbox(slide, cx + 0.06, 1.92, 1.60, 0.28, cname, font_size=9.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        for t_idx, tk in enumerate(tickets):
            ty = 2.40 + t_idx * 1.15
            add_rect(slide, cx + 0.10, ty, 1.52, 0.95, CARD_FILL, BORDER_LIGHT, border_pt=0.75, rounded=True)
            add_rect(slide, cx + 0.10, ty, 0.08, 0.95, ccol)
            add_textbox(slide, cx + 0.24, ty + 0.12, 1.32, 0.72, tk, font_size=9, bold=True, color=SLATE_DARK)

    # Right: JQL & Governance Rules
    add_card(slide, 8.50, 1.25, 4.23, 2.55, "Base Portfolio JQL Filter", ACCENT_BLUE)
    add_rect(slide, 8.70, 1.85, 3.83, 1.70, NAVY_PRIMARY, rounded=True)
    add_textbox(slide, 8.84, 1.98, 3.55, 1.48, m["copil_jql"], font_size=9.5, color=ACCENT_SOFT)

    add_card(slide, 8.50, 4.02, 4.23, 2.68, "Visual RAG Rules & Roadmaps", BADGE_WARNING)
    add_bullets(
        slide,
        8.68,
        4.60,
        3.88,
        1.95,
        [
            ("Red Card", "Status = Blocked or Due Date breached."),
            ("Amber Card", "Stuck in Recette UAT > 5 business days."),
            ("Timeline Sync", "Advanced Roadmaps links Initiative -> Epic dates."),
        ],
        font_size=9.8,
        space_after=7,
    )


def build_slide_08_team_kanban(prs: Presentation, m: Dict[str, Any]) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(
        slide,
        "07 — Multi-Board Ecosystem: Team Execution (Layers 4 & 5)",
        "WIP-limited Team Kanban paired with strict Screen Scheme and custom-field discipline",
        8,
        m,
    )

    # Left: Kanban Flow & WIP Limits
    add_card(slide, 0.6, 1.25, 7.25, 5.45, "Team Execution Kanban — Swimlanes by Parent Epic", ACCENT_BLUE)
    k_cols = [
        ("Ready", "No Limit", STEEL_MUTED),
        ("In Dev", "WIP <= 2x Dev", ACCENT_BLUE),
        ("Review", "WIP <= 4", NAVY_PRIMARY),
        ("UAT", "WIP <= 6", BADGE_WARNING),
        ("Done", "14d Window", BADGE_SUCCESS),
    ]
    for idx, (title, wip, col) in enumerate(k_cols):
        kx = 0.80 + idx * 1.38
        add_rect(slide, kx, 1.88, 1.28, 3.05, WHITE, BORDER_LIGHT, border_pt=0.75, rounded=True)
        add_rect(slide, kx, 1.88, 1.28, 0.34, col)
        add_textbox(slide, kx + 0.04, 1.91, 1.20, 0.28, title, font_size=9.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_badge(slide, kx + 0.08, 2.32, 1.12, 0.28, wip, ROW_ALT, text_color=SLATE_DARK, font_size=8)
        add_rect(slide, kx + 0.10, 2.74, 1.08, 0.85, CARD_FILL, BORDER_LIGHT, border_pt=0.5, rounded=True)
        add_rect(slide, kx + 0.10, 3.72, 1.08, 0.85, CARD_FILL, BORDER_LIGHT, border_pt=0.5, rounded=True)

    add_rect(slide, 0.80, 5.12, 6.85, 1.35, NAVY_PRIMARY, rounded=True)
    add_textbox(slide, 0.96, 5.20, 6.53, 0.24, "TEAM KANBAN BASE JQL", font_size=8.5, bold=True, color=ACCENT_SOFT)
    add_textbox(slide, 0.96, 5.46, 6.53, 0.88, m["kanban_jql"], font_size=9.5, color=WHITE)

    # Right: Screen Schemes & Custom Field Discipline
    add_card(slide, 8.12, 1.25, 4.61, 5.45, "Layer 4 — Screen & Field Discipline", BADGE_SUCCESS)
    add_bullets(
        slide,
        8.30,
        1.88,
        4.25,
        4.55,
        [
            ("Create Screen (Lean)", "Max 7 fields (Summary, Description, Components, Priority, Procedure Ref) to eliminate intake friction."),
            ("Transition Screens", "Governance Visas and UAT PV captured exclusively at workflow gates — never editable ad-hoc."),
            ("View Screen (360°)", "Displays full audit trail, Resolution, linked Visa tickets, and SLA timestamps."),
            ("Standard Fields First", "Reuse Components, Labels, FixVersions & Priority before adding custom fields."),
            ("Hard Field Cap", "Strictly <= 10 custom fields per project enforced by audit_jira_blueprint.py."),
        ],
        font_size=10,
        space_after=10,
    )


def build_slide_09_roadmap(prs: Presentation, m: Dict[str, Any]) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(
        slide,
        "08 — Phased Adoption Plan (Layer 7)",
        f"4-Week Rollout Roadmap starting {m['rollout_start']}: de-risked transition from config to GA",
        9,
        m,
    )

    weeks = [
        (
            "WEEK 1",
            "Configuration & Build",
            NAVY_PRIMARY,
            [
                ("Provision Space", f"Create Company-Managed {m['project_key']} + schemes."),
                ("Wire Workflows", "Configure Conditions, Validators & Post-Functions."),
                ("Audit Gate", "Pass audit_jira_blueprint.py (exit 0)."),
            ],
            "Gate: Staging Dry-Run OK",
        ),
        (
            "WEEK 2",
            "Key Coach Pilot",
            ACCENT_BLUE,
            [
                ("Pilot Cohort", "MOA Lead + MOE Lead + QA Lead run 8 real items."),
                ("Stress-Test Visas", "Verify Separation of Duties & UAT loop."),
                ("Tune Screens", "Remove unnecessary fields surfaced in pilot."),
            ],
            "Gate: Pilot Sign-Off",
        ),
        (
            "WEEK 3",
            "Team Enablement",
            BADGE_WARNING,
            [
                ("Role Workshops", "3x 60-min hands-on sessions (MOA / MOE / QA)."),
                ("Quick Cards", "Publish 1-page workflow & JQL cheat sheets."),
                ("COPIL Preview", "Validate live 360° board with leadership."),
            ],
            "Gate: >= 85% Trained",
        ),
        (
            "WEEK 4",
            "GA & Hypercare",
            BADGE_SUCCESS,
            [
                ("Prod Cutover", "100% new demands logged in Jira; freeze Excel."),
                ("Daily Clinic", "15-min Hypercare triage for transition blockers."),
                ("First COPIL", "Run executive review directly from live Jira."),
            ],
            "Gate: BAU Handover",
        ),
    ]

    for idx, (wk, wtitle, color, bullets, gate) in enumerate(weeks):
        x = 0.6 + idx * 3.09
        add_badge(slide, x, 1.30, 1.25, 0.34, wk, color, font_size=9.5)
        add_card(slide, x, 1.75, 2.88, 4.95, wtitle, color)
        add_bullets(slide, x + 0.14, 2.38, 2.60, 3.45, bullets, font_size=9.8, space_after=9)
        add_badge(slide, x + 0.18, 6.12, 2.52, 0.38, gate, ROW_ALT, text_color=NAVY_PRIMARY, font_size=9)


def build_slide_10_pilot_governance(prs: Presentation, m: Dict[str, Any]) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(
        slide,
        "09 — Pilot Governance & Immediate Decisions",
        "Clear Key Coach ownership, measurable adoption KPIs, and immediate COPIL sign-offs",
        10,
        m,
    )

    # Left Card: Pilot Squad & Adoption KPIs
    add_card(slide, 0.6, 1.25, 5.95, 5.45, "Pilot Governance & Adoption KPIs (30-Day Horizon)", ACCENT_BLUE)
    add_bullets(
        slide,
        0.82,
        1.88,
        5.50,
        2.35,
        [
            ("Jira Governance Lead", "Owns shared schemes, RBAC hygiene, and quarterly field audits."),
            ("MOA Key Coach", "Champions clean intake quality and leads business UAT sign-offs."),
            ("MOE / QA Key Coaches", "Enforce Kanban WIP limits, peer reviews, and zero-defect UAT loops."),
        ],
        font_size=10.5,
        space_after=8,
    )
    add_rect(slide, 0.82, 4.30, 5.50, 0.02, BORDER_LIGHT)
    add_textbox(slide, 0.82, 4.44, 5.50, 0.30, "TARGET ADOPTION METRICS (DAY 30)", font_size=9.5, bold=True, color=ACCENT_BLUE)
    kpis = [
        ("100%", "New Demands\nin Jira"),
        ("0", "Unresolved\nClosed Tickets"),
        ("< 5d", "Median UAT\nTurnaround"),
    ]
    for idx, (num, desc) in enumerate(kpis):
        kx = 0.82 + idx * 1.88
        add_rect(slide, kx, 4.84, 1.72, 1.55, WHITE, BORDER_LIGHT, border_pt=1.0, rounded=True)
        add_textbox(slide, kx + 0.08, 4.98, 1.56, 0.55, num, font_size=24, bold=True, color=NAVY_PRIMARY, align=PP_ALIGN.CENTER)
        add_textbox(slide, kx + 0.08, 5.58, 1.56, 0.65, desc, font_size=9.5, color=STEEL_MUTED, align=PP_ALIGN.CENTER)

    # Right Card: COPIL Decisions Needed Today
    add_card(slide, 6.85, 1.25, 5.88, 5.45, "Immediate Decisions Requested from COPIL", BADGE_WARNING)
    add_bullets(
        slide,
        7.08,
        1.92,
        5.42,
        4.45,
        [
            ("Decision 1 — Space Approval", f"Validate Company-Managed Project Key '{m['project_key']}' and named Project Admin."),
            ("Decision 2 — Workflow & Visa Lock", f"Approve mandatory {m['procedure']} validators and zero-delete RBAC policy."),
            ("Decision 3 — Nominate Key Coaches", "Confirm 1 MOA, 1 MOE, and 1 QA representative for Week 2 Pilot."),
            ("Decision 4 — Legacy Sunset Date", "Approve Week 4 freeze of parallel Excel status sheets after first live COPIL."),
        ],
        font_size=11,
        space_after=14,
    )
    add_badge(slide, 7.08, 5.95, 5.42, 0.48, "NEXT STEP: PROVISION SANDBOX SPACE IN WEEK 1", NAVY_PRIMARY, WHITE, font_size=10)


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------


def parse_args(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="generate_jira_deck.py",
        description="Generate an executive 10-slide 16:9 Jira Cadrage PowerPoint deck (.pptx) from a blueprint.",
    )
    parser.add_argument(
        "--blueprint",
        default="",
        help="Path to the 7-layer Jira architecture Markdown blueprint.",
    )
    parser.add_argument(
        "--context",
        default="",
        help="Optional path to .agents/jira-context.md.",
    )
    parser.add_argument(
        "--output",
        default="jira-cadrage-executive.pptx",
        help="Output .pptx file path (default: jira-cadrage-executive.pptx).",
    )
    parser.add_argument("--title", default="", help="Override Cover Slide title.")
    parser.add_argument("--entity", default="", help="Override Entity / Department name.")
    parser.add_argument("--procedure", default="", help="Override Target Procedure reference (e.g., NP_234.02).")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    try:
        args = parse_args(argv if argv is not None else sys.argv[1:])

        bp_path: Optional[Path] = None
        if args.blueprint:
            bp_path = Path(args.blueprint).resolve()
            if not bp_path.is_file():
                print(f"ERROR: Blueprint file not found: {args.blueprint}", file=sys.stderr)
                return 2

        ctx_path: Optional[Path] = None
        if args.context:
            ctx_path = Path(args.context).resolve()
            if not ctx_path.is_file():
                print(f"ERROR: Context file not found: {args.context}", file=sys.stderr)
                return 2

        model = load_deck_model(
            blueprint_path=bp_path,
            context_path=ctx_path,
            cli_title=args.title,
            cli_entity=args.entity,
            cli_procedure=args.procedure,
        )

        prs = Presentation()
        prs.slide_width = SLIDE_W
        prs.slide_height = SLIDE_H

        build_slide_01_cover(prs, model)
        build_slide_02_challenge(prs, model)
        build_slide_03_space_architecture(prs, model)
        build_slide_04_workflow(prs, model)
        build_slide_05_visa_governance(prs, model)
        build_slide_06_raci(prs, model)
        build_slide_07_copil_board(prs, model)
        build_slide_08_team_kanban(prs, model)
        build_slide_09_roadmap(prs, model)
        build_slide_10_pilot_governance(prs, model)

        out_path = Path(args.output).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        prs.save(str(out_path))

        print(f"SUCCESS: Generated 10-slide executive Jira Cadrage deck -> {out_path}")
        print(f"  Entity    : {model['entity']}")
        print(f"  Procedure : {model['procedure']}")
        print(f"  Space Key : {model['project_key']} ({model['project_type']})")
        return 0

    except KeyboardInterrupt:
        print("ERROR: Deck generation interrupted by user.", file=sys.stderr)
        return 2
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: Failed to generate Jira deck: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
