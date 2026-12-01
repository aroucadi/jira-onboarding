#!/usr/bin/env python3
"""
audit_jira_blueprint.py — Standalone Enterprise Jira Blueprint & Terminology Auditor.

Zero-dependency Python 3 standard library script for the `jira-onboarding` skill.
Audits Jira architecture Markdown blueprints, context files, and deck generator scripts for:
  1. FORBIDDEN_TERM       — Internal legacy tool names (e.g., Planview, Clarity), confidential
                            vendor/country sync strings, or client-forbidden terms from CLI
                            (`--forbidden`) and `.agents/jira-context.md`.
  2. WORKFLOW_SOUNDNESS   — Dead-end non-terminal statuses (no outgoing transitions), orphaned
                            unreachable statuses, and terminal statuses lacking an explicit
                            Resolution post-function.
  3. ARCHITECTURE_LAYERS  — Verification that all 7 foundational Jira architecture layers
                            (Topology, Hierarchy, Workflows, Screens/Fields, Boards/JQL,
                            Permissions/RBAC, Rollout Roadmap) are present in the blueprint.
  4. CUSTOM_FIELD_BLOAT   — Flags blueprints defining >10 custom fields per project without
                            explicit governance justification, or duplicating native fields.
  5. GOVERNANCE_VIOLATION — Flags Team-Managed project recommendations inside regulated,
                            audit, visa, or banking procedure contexts, or unsafe Delete perms.

Exit Codes:
  0 — Clean audit (zero findings)
  1 — One or more governance, terminology, or workflow smells detected
  2 — CLI argument, file I/O, or unexpected execution error
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Pattern, Sequence, Set, Tuple

DEFAULT_EXCLUDES: Set[str] = {
    ".git",
    ".hg",
    ".svn",
    "node_modules",
    "__pycache__",
    ".venv",
    "venv",
    "dist",
    "build",
    "audit_jira_blueprint.py",
}

SCAN_EXTENSIONS: Set[str] = {".md", ".markdown", ".txt", ".py", ".json", ".yaml", ".yml"}

# Default enterprise legacy/confidential terms to flag unless overridden
DEFAULT_FORBIDDEN_TERMS: List[str] = [
    "Planview",
    "Clarity",
    "HP ALM",
    "Quality Center",
    "ServiceNow Legacy Sync",
]

SEVERITY_ORDER: Dict[str, int] = {
    "CRITICAL": 3,
    "HIGH": 2,
    "MEDIUM": 1,
}

# The 7 foundational Jira layers required in every architecture blueprint
REQUIRED_LAYERS: List[Tuple[int, str, Pattern[str]]] = [
    (
        1,
        "Layer 1: Project Topology & Spaces",
        re.compile(r"\b(layer\s*1|project\s+topology|project\s+key|company[\s-]managed)\b", re.IGNORECASE),
    ),
    (
        2,
        "Layer 2: Issue Type Hierarchy",
        re.compile(r"\b(layer\s*2|issue\s+type\s+hierarchy|issue\s+types?|initiative\s*(?:->|→)\s*epic)\b", re.IGNORECASE),
    ),
    (
        3,
        "Layer 3: Workflow State Machines",
        re.compile(r"\b(layer\s*3|workflow\s+state\s+machine|state\s+machine|transitions?\s+and\s+validators?)\b", re.IGNORECASE),
    ),
    (
        4,
        "Layer 4: Custom Fields & Screen Schemes",
        re.compile(r"\b(layer\s*4|screen\s+schemes?|create\s+screen|custom\s+fields?\s*&\s*screen)\b", re.IGNORECASE),
    ),
    (
        5,
        "Layer 5: Boards, Filters & Timelines",
        re.compile(r"\b(layer\s*5|boards?,?\s+filters?|jql|advanced\s+roadmaps?|copil\s+360)\b", re.IGNORECASE),
    ),
    (
        6,
        "Layer 6: Permission & Security Schemes",
        re.compile(r"\b(layer\s*6|permission\s+(?:&|and)\s+security|rbac|separation\s+of\s+duties)\b", re.IGNORECASE),
    ),
    (
        7,
        "Layer 7: Rollout & Enablement Roadmap",
        re.compile(r"\b(layer\s*7|rollout\s+(?:&|and)\s+enablement|adoption\s+roadmap|4[\s-]week\s+rollout|pilot)\b", re.IGNORECASE),
    ),
]

TERMINAL_STATUS_KEYWORDS: Tuple[str, ...] = (
    "done",
    "closed",
    "resolved",
    "approved",
    "rejected",
    "cancelled",
    "canceled",
    "won't do",
    "archived",
    "completed",
    "valide",
    "validé",
    "rejete",
    "rejeté",
    "annule",
    "annulé",
    "cloture",
    "clôturé",
    "termine",
    "terminé",
)

INITIAL_STATUS_KEYWORDS: Tuple[str, ...] = (
    "backlog",
    "draft",
    "new",
    "open",
    "to do",
    "todo",
    "intake",
    "nouveau",
    "brouillon",
    "a faire",
    "à faire",
    "demande",
)

REGULATED_CONTEXT_RE: Pattern[str] = re.compile(
    r"\b(bank(?:ing)?|regulated|regulatory|visa|homologation|compliance|audit\s+trail|"
    r"separation\s+of\s+duties|sox|gdpr|pci|np_\d+|moa|moe|copil|recette\s+uat)\b",
    re.IGNORECASE,
)

TEAM_MANAGED_RECOMMEND_RE: Pattern[str] = re.compile(
    r"\b(recommend(?:ed)?|use|select(?:ed)?|project\s+type\s*[:|]\s*\*{0,2})\s*"
    r"(?:a\s+)?team[\s-]managed\b",
    re.IGNORECASE,
)

NATIVE_FIELD_DUPLICATES: List[Tuple[str, str, Pattern[str]]] = [
    ("Application / Squad / Module", "Components", re.compile(r"\b(app(?:lication)?\s+name|squad\s+field|module\s+custom\s+field)\b", re.IGNORECASE)),
    ("Target Release Text", "FixVersions", re.compile(r"\b(target\s+release\s+text|release\s+version\s+custom\s+field)\b", re.IGNORECASE)),
    ("Urgency Dropdown", "Priority", re.compile(r"\b(urgency\s+dropdown|custom\s+priority\s+field)\b", re.IGNORECASE)),
    ("Expected Delivery Date", "Due Date", re.compile(r"\b(expected\s+delivery\s+date|custom\s+due\s+date)\b", re.IGNORECASE)),
]

# Workflow parsing patterns:
# Matches chains like `[Backlog] -> [In Dev] -> [Done]` or `Backlog -> In Dev`
BRACKET_CHAIN_RE: Pattern[str] = re.compile(r"\[([^\[\]\n]{2,45})\]\s*(?:->|→)\s*\[([^\[\]\n]{2,45})\]")
INLINE_ARROW_RE: Pattern[str] = re.compile(
    r"`([A-Za-z0-9][A-Za-z0-9 _/éèêàç-]{1,40})\s*(?:->|→)\s*([A-Za-z0-9][A-Za-z0-9 _/éèêàç-]{1,40})`"
)
RESOLUTION_MENTION_RE: Pattern[str] = re.compile(
    r"\b(resolution\s*=|set(?:ting)?\s+`?resolution`?|post[\s-]function[^\n]*resolution|"
    r"resolution\s+field|clear\s+`?resolution`?)\b",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def make_finding(
    category: str,
    rule_id: str,
    severity: str,
    title: str,
    file_path: str,
    line_number: int,
    snippet: str,
    remediation: str,
) -> Dict[str, Any]:
    """Build a normalized finding dictionary."""
    clean_snippet = " ".join(snippet.strip().split())
    if len(clean_snippet) > 120:
        clean_snippet = clean_snippet[:117] + "..."
    return {
        "category": category,
        "rule_id": rule_id,
        "severity": severity,
        "title": title,
        "file": file_path,
        "line": line_number,
        "snippet": clean_snippet,
        "remediation": remediation,
    }


def is_binary_file(path: Path) -> bool:
    """Detect binary files via null-byte probe."""
    try:
        with path.open("rb") as fh:
            return b"\x00" in fh.read(2048)
    except OSError:
        return True


def relative_str(path: Path, base: Path) -> str:
    try:
        return str(path.relative_to(base))
    except ValueError:
        return str(path)


def collect_files(target: Path, excludes: Set[str]) -> List[Path]:
    """Collect scannable Markdown, text, Python, and config files."""
    if target.is_file():
        return [target]

    collected: List[Path] = []
    for root, dirnames, filenames in os.walk(target):
        dirnames[:] = sorted(d for d in dirnames if d not in excludes)
        for fname in sorted(filenames):
            if fname in excludes:
                continue
            fpath = Path(root) / fname
            if fpath.suffix.lower() in SCAN_EXTENSIONS and not is_binary_file(fpath):
                collected.append(fpath)
    return collected


def load_forbidden_terms_from_context(context_path: Optional[Path]) -> List[str]:
    """Extract client-specific forbidden terms from `.agents/jira-context.md` if present."""
    if context_path is None or not context_path.is_file():
        return []
    try:
        text = context_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []

    terms: List[str] = []
    in_forbidden_section = False
    for line in text.splitlines():
        if re.match(r"^#{1,4}\s+.*forbidden\s+terms", line, re.IGNORECASE):
            in_forbidden_section = True
            continue
        if in_forbidden_section and re.match(r"^#{1,4}\s+", line):
            in_forbidden_section = False
            continue
        if in_forbidden_section:
            # Match table rows `| Term | Replacement |` or bullet items `- Term`
            table_m = re.match(r"^\|\s*`?([^|`\n]+?)`?\s*\|", line)
            if table_m:
                cand = table_m.group(1).strip()
                if (
                    cand
                    and not cand.startswith(("---", ":---", "[", "Forbidden"))
                    and cand.lower() not in {"term", "forbidden term", "legacy term"}
                ):
                    terms.append(cand)
                continue
            bullet_m = re.match(r"^\s*[-*]\s+`?([^`\n(]+)`?", line)
            if bullet_m:
                cand = bullet_m.group(1).strip().strip('"').strip("'")
                if cand and not cand.startswith("[") and len(cand) >= 2:
                    terms.append(cand)
    return terms


def is_terminal_status(status: str) -> bool:
    low = status.strip().lower()
    return any(k in low for k in TERMINAL_STATUS_KEYWORDS)


def is_initial_status(status: str) -> bool:
    low = status.strip().lower()
    return any(k in low for k in INITIAL_STATUS_KEYWORDS)


# ---------------------------------------------------------------------------
# Audit Checks
# ---------------------------------------------------------------------------


def audit_forbidden_terms(
    lines: Sequence[str],
    rel_path: str,
    forbidden_terms: Sequence[str],
) -> List[Dict[str, Any]]:
    """Scan lines for any forbidden legacy/confidential terms."""
    findings: List[Dict[str, Any]] = []
    if not forbidden_terms:
        return findings

    # Skip scanning jira-context.md's own Forbidden Terms registry table
    is_context_file = Path(rel_path).name.lower() == "jira-context.md"
    in_context_forbidden_block = False

    compiled: List[Tuple[str, Pattern[str]]] = [
        (term, re.compile(rf"(?<!\w){re.escape(term)}(?!\w)", re.IGNORECASE))
        for term in forbidden_terms
        if term.strip()
    ]

    hit_counts: Dict[str, int] = {}
    for idx, line in enumerate(lines, start=1):
        if is_context_file:
            if re.match(r"^#{1,4}\s+.*forbidden\s+terms", line, re.IGNORECASE):
                in_context_forbidden_block = True
                continue
            if in_context_forbidden_block and re.match(r"^#{1,4}\s+", line):
                in_context_forbidden_block = False
            if in_context_forbidden_block:
                continue

        # Ignore lines explicitly documenting the ban rule itself in docs
        if re.search(r"\b(forbidden\s+terms?|never\s+mention|purge|blacklist|scrub)\b", line, re.IGNORECASE):
            continue

        for term, pat in compiled:
            if hit_counts.get(term.lower(), 0) >= 3:
                continue
            if pat.search(line):
                hit_counts[term.lower()] = hit_counts.get(term.lower(), 0) + 1
                findings.append(
                    make_finding(
                        category="FORBIDDEN_TERM",
                        rule_id="FT-001",
                        severity="CRITICAL",
                        title=f"Forbidden / Confidential Term Detected: '{term}'",
                        file_path=rel_path,
                        line_number=idx,
                        snippet=line,
                        remediation=(
                            f"Scrub '{term}' from the deliverable and replace with approved "
                            "client-safe terminology defined in .agents/jira-context.md."
                        ),
                    )
                )
    return findings


def extract_workflow_edges(lines: Sequence[str]) -> Tuple[List[Tuple[str, str, int]], Dict[str, int]]:
    """
    Parse workflow transitions from bracket chains (`[A] -> [B] -> [C]`) and
    inline backtick arrows (`` `A -> B` ``).
    Returns (list of (src, dst, line_no), map of status -> first_seen_line).
    """
    edges: List[Tuple[str, str, int]] = []
    status_lines: Dict[str, int] = {}

    for idx, line in enumerate(lines, start=1):
        # Ignore Layer 2 hierarchy lines like Initiative -> Epic -> Story
        if re.search(r"\b(initiative|sub-?task|epic\s*(?:->|→)\s*story)\b", line, re.IGNORECASE):
            continue
        # Ignore Rollout timeline lines like Week 1 -> Week 2
        if re.search(r"\b(week\s*\d|phase\s*\d|configuration\s*(?:->|→)\s*pilot)\b", line, re.IGNORECASE):
            continue

        # Multi-hop bracket chains: [A] -> [B] -> [C]
        if "[" in line and ("->" in line or "→" in line):
            parts = re.split(r"\s*(?:->|→)\s*", line)
            bracketed: List[str] = []
            for p in parts:
                m = re.search(r"\[([^\[\]]{2,45})\]", p)
                if m:
                    name = m.group(1).strip()
                    if not re.match(r"^(place|destination|status\s*[ab]|optional|e\.g\.)", name, re.IGNORECASE):
                        bracketed.append(name)
            for i in range(len(bracketed) - 1):
                src, dst = bracketed[i], bracketed[i + 1]
                edges.append((src, dst, idx))
                status_lines.setdefault(src, idx)
                status_lines.setdefault(dst, idx)

        # Inline backtick transitions: `Draft -> Submitted`
        for m in INLINE_ARROW_RE.finditer(line):
            src = m.group(1).strip()
            dst = m.group(2).strip()
            if src.lower() in {"source", "status a"} or dst.lower() in {"target", "status b"}:
                continue
            edges.append((src, dst, idx))
            status_lines.setdefault(src, idx)
            status_lines.setdefault(dst, idx)

    return edges, status_lines


def audit_workflow_soundness(
    content: str, lines: Sequence[str], rel_path: str
) -> List[Dict[str, Any]]:
    """Validate workflow graph integrity: dead ends, orphaned states, terminal resolutions."""
    findings: List[Dict[str, Any]] = []
    edges, status_lines = extract_workflow_edges(lines)

    if not edges:
        findings.append(
            make_finding(
                category="WORKFLOW_SOUNDNESS",
                rule_id="WF-001",
                severity="HIGH",
                title="No Explicit Workflow State Transitions Detected",
                file_path=rel_path,
                line_number=1,
                snippet="Missing explicit '[Status A] -> [Status B]' state-machine transitions in Layer 3.",
                remediation=(
                    "Define explicit workflow transitions using '[Status A] -> [Status B]' notation "
                    "with Conditions, Validators, and Post-Functions."
                ),
            )
        )
        return findings

    outgoing: Dict[str, Set[str]] = {s: set() for s in status_lines}
    incoming: Dict[str, Set[str]] = {s: set() for s in status_lines}
    for src, dst, _ in edges:
        outgoing.setdefault(src, set()).add(dst)
        incoming.setdefault(dst, set()).add(src)

    # 1. Dead-end non-terminal statuses (zero outgoing transitions)
    terminal_found: List[str] = []
    for status, line_no in status_lines.items():
        if is_terminal_status(status):
            terminal_found.append(status)
            continue
        if not outgoing.get(status):
            findings.append(
                make_finding(
                    category="WORKFLOW_SOUNDNESS",
                    rule_id="WF-002",
                    severity="CRITICAL",
                    title=f"Dead-End Workflow Status (No Outgoing Transition): '{status}'",
                    file_path=rel_path,
                    line_number=line_no,
                    snippet=f"Status '{status}' has incoming transition(s) but no exit transition.",
                    remediation=(
                        f"Add an outgoing transition from '{status}' to the next workflow state "
                        "or mark it as a terminal Done status with an explicit Resolution."
                    ),
                )
            )

    # 2. Orphaned / unreachable non-initial statuses (zero incoming transitions)
    non_initial_roots = [
        (s, status_lines[s])
        for s in status_lines
        if not incoming.get(s) and not is_initial_status(s) and not is_terminal_status(s)
    ]
    # If there is more than one root and none are clearly initial, flag non-initial roots
    if len(non_initial_roots) > 0 and any(is_initial_status(s) for s in status_lines):
        for status, line_no in non_initial_roots[:3]:
            findings.append(
                make_finding(
                    category="WORKFLOW_SOUNDNESS",
                    rule_id="WF-003",
                    severity="HIGH",
                    title=f"Potentially Orphaned Workflow Status (No Incoming Transition): '{status}'",
                    file_path=rel_path,
                    line_number=line_no,
                    snippet=f"Status '{status}' has outgoing transition(s) but is never entered.",
                    remediation=(
                        f"Connect an upstream state to '{status}' or confirm it is the designated "
                        "initial workflow entry status."
                    ),
                )
            )

    # 3. Missing terminal status or missing Resolution post-function
    if not terminal_found:
        findings.append(
            make_finding(
                category="WORKFLOW_SOUNDNESS",
                rule_id="WF-004",
                severity="CRITICAL",
                title="Workflow Missing Terminal Status (Done / Approved / Closed)",
                file_path=rel_path,
                line_number=1,
                snippet="No terminal Done/Approved/Closed/Rejected status detected in transitions.",
                remediation="Add an explicit terminal status with a Post-Function setting Resolution.",
            )
        )
    elif not RESOLUTION_MENTION_RE.search(content):
        findings.append(
            make_finding(
                category="WORKFLOW_SOUNDNESS",
                rule_id="WF-005",
                severity="HIGH",
                title="Terminal Statuses Lack Explicit Resolution Post-Function",
                file_path=rel_path,
                line_number=status_lines[terminal_found[0]],
                snippet=f"Terminal status(es) {', '.join(terminal_found[:3])} found without Resolution setting.",
                remediation=(
                    "Specify a Post-Function setting 'Resolution = Done / Approved / Won't Do' "
                    "on every terminal transition and clearing Resolution on reopen."
                ),
            )
        )

    return findings


def audit_custom_fields(
    content: str, lines: Sequence[str], rel_path: str
) -> List[Dict[str, Any]]:
    """Detect custom field bloat (>10 custom fields) and standard-field duplication."""
    findings: List[Dict[str, Any]] = []

    custom_field_lines: List[Tuple[int, str]] = []
    for idx, line in enumerate(lines, start=1):
        # Count rows in Markdown tables explicitly tagged as Custom fields
        if re.match(r"^\|\s*[^|]+\|\s*`?Custom\b", line, re.IGNORECASE):
            custom_field_lines.append((idx, line))
        elif re.match(r"^\s*[-*]\s+\*\*Custom Field\b", line, re.IGNORECASE):
            custom_field_lines.append((idx, line))

    if len(custom_field_lines) > 10:
        has_justification = bool(
            re.search(r"\b(governance\s+board\s+approved|regulatory\s+exemption|justified\s+exception)\b", content, re.IGNORECASE)
        )
        if not has_justification:
            findings.append(
                make_finding(
                    category="CUSTOM_FIELD_BLOAT",
                    rule_id="CF-001",
                    severity="HIGH",
                    title=f"Custom Field Bloat Detected ({len(custom_field_lines)} Custom Fields > 10 Cap)",
                    file_path=rel_path,
                    line_number=custom_field_lines[0][0],
                    snippet=f"{len(custom_field_lines)} custom fields declared without explicit governance exemption.",
                    remediation=(
                        "Consolidate into native Jira fields (Components, Labels, FixVersions, "
                        "Priority, Due Date) to stay at or below 10 custom fields per project."
                    ),
                )
            )

    # Check for native Jira field duplication
    for idx, line in enumerate(lines, start=1):
        if re.search(r"\b(avoid|never|instead|don'?t|~~)\b", line, re.IGNORECASE):
            continue
        for label, native_field, pat in NATIVE_FIELD_DUPLICATES:
            if pat.search(line):
                findings.append(
                    make_finding(
                        category="CUSTOM_FIELD_BLOAT",
                        rule_id="CF-002",
                        severity="MEDIUM",
                        title=f"Custom Field Duplicates Native Jira Field '{native_field}'",
                        file_path=rel_path,
                        line_number=idx,
                        snippet=line,
                        remediation=f"Replace custom '{label}' with native Jira '{native_field}' field.",
                    )
                )

    return findings


def audit_blueprint_structure(
    content: str, lines: Sequence[str], rel_path: str
) -> List[Dict[str, Any]]:
    """Audit a Jira Architecture Blueprint Markdown document across all 7 layers & governance."""
    findings: List[Dict[str, Any]] = []

    # 1. Verify all 7 required Jira layers
    for layer_num, layer_title, pattern in REQUIRED_LAYERS:
        if not pattern.search(content):
            findings.append(
                make_finding(
                    category="ARCHITECTURE_LAYERS",
                    rule_id=f"AL-00{layer_num}",
                    severity="CRITICAL" if layer_num in {1, 3, 6} else "HIGH",
                    title=f"Missing Required Architecture Layer: {layer_title}",
                    file_path=rel_path,
                    line_number=1,
                    snippet=f"Blueprint does not cover {layer_title}.",
                    remediation=f"Add a dedicated section for {layer_title} per jira-architecture-rubric.md.",
                )
            )

    # 2. Verify Create / Edit / View screen separation in Layer 4
    missing_screens = [
        s for s in ("Create Screen", "Edit Screen", "View Screen")
        if not re.search(rf"\b{re.escape(s)}\b", content, re.IGNORECASE)
    ]
    if missing_screens:
        findings.append(
            make_finding(
                category="ARCHITECTURE_LAYERS",
                rule_id="AL-008",
                severity="MEDIUM",
                title=f"Incomplete 3-Context Screen Scheme ({', '.join(missing_screens)} Missing)",
                file_path=rel_path,
                line_number=1,
                snippet=f"Missing screen contexts: {', '.join(missing_screens)}.",
                remediation="Map fields explicitly across Create Screen, Edit Screen, and View Screen.",
            )
        )

    # 3. Governance guardrail: Never recommend Team-Managed for regulated/enterprise workflows
    if REGULATED_CONTEXT_RE.search(content):
        for idx, line in enumerate(lines, start=1):
            if re.search(r"\b(never|avoid|not\s+recommended|forbidden|flag)\b", line, re.IGNORECASE):
                continue
            if TEAM_MANAGED_RECOMMEND_RE.search(line):
                findings.append(
                    make_finding(
                        category="GOVERNANCE_VIOLATION",
                        rule_id="GV-001",
                        severity="CRITICAL",
                        title="Team-Managed Project Recommended for Regulated/Enterprise Workflow",
                        file_path=rel_path,
                        line_number=idx,
                        snippet=line,
                        remediation=(
                            "Switch to a Company-Managed project to support shared schemes, "
                            "workflow validators, cross-project JQL, and regulatory audit trails."
                        ),
                    )
                )
                break

    # 4. Workflow soundness & Custom field discipline
    findings.extend(audit_workflow_soundness(content, lines, rel_path))
    findings.extend(audit_custom_fields(content, lines, rel_path))

    return findings


def is_blueprint_markdown(fpath: Path, content: str, explicit_file: bool) -> bool:
    """Determine if a Markdown file is a Jira architecture blueprint vs. generic note/context."""
    if fpath.suffix.lower() not in {".md", ".markdown", ".txt"}:
        return False
    fname = fpath.name.lower()
    if fname in {"jira-context.md", "skill.md", "jira-architecture-rubric.md", "deck-specification-guide.md"}:
        return False
    if explicit_file:
        return True
    if any(k in fname for k in ("blueprint", "architecture", "jira-spec", "cadrage", "onboarding")):
        return True
    return bool(re.search(r"\b(layer\s*1|jira\s+architecture|workflow\s+state\s+machine)\b", content, re.IGNORECASE))


# ---------------------------------------------------------------------------
# Report Assembly & Rendering
# ---------------------------------------------------------------------------


def build_report(
    target: str,
    files_scanned: int,
    blueprints_audited: int,
    forbidden_terms: Sequence[str],
    findings: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Assemble deterministic JSON-serializable audit report."""
    by_category: Dict[str, int] = {
        "FORBIDDEN_TERM": 0,
        "WORKFLOW_SOUNDNESS": 0,
        "ARCHITECTURE_LAYERS": 0,
        "CUSTOM_FIELD_BLOAT": 0,
        "GOVERNANCE_VIOLATION": 0,
    }
    by_severity: Dict[str, int] = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0}

    for item in findings:
        by_category[item["category"]] = by_category.get(item["category"], 0) + 1
        by_severity[item["severity"]] = by_severity.get(item["severity"], 0) + 1

    sorted_findings = sorted(
        findings,
        key=lambda f: (
            -SEVERITY_ORDER.get(f["severity"], 0),
            f["category"],
            f["file"],
            f["line"],
        ),
    )

    return {
        "status": "CLEAN" if not sorted_findings else "SMELLS_FOUND",
        "target": target,
        "files_scanned": files_scanned,
        "blueprints_audited": blueprints_audited,
        "forbidden_terms_checked": list(forbidden_terms),
        "total_findings": len(sorted_findings),
        "by_severity": by_severity,
        "by_category": by_category,
        "findings": sorted_findings,
    }


def render_table(report: Dict[str, Any]) -> str:
    """Render clean ASCII table audit output."""
    lines: List[str] = []
    lines.append("=" * 104)
    lines.append("JIRA ONBOARDING — ARCHITECTURE, WORKFLOW & TERMINOLOGY AUDIT")
    lines.append("=" * 104)
    lines.append(
        f"Target: {report['target']} | Files: {report['files_scanned']} | "
        f"Blueprints: {report['blueprints_audited']} | Status: {report['status']} | "
        f"Findings: {report['total_findings']}"
    )
    sev = report["by_severity"]
    cat = report["by_category"]
    lines.append(
        f"Severity   -> CRITICAL: {sev['CRITICAL']}  HIGH: {sev['HIGH']}  MEDIUM: {sev['MEDIUM']}"
    )
    lines.append(
        f"Categories -> FORBIDDEN_TERM: {cat['FORBIDDEN_TERM']}  "
        f"WORKFLOW: {cat['WORKFLOW_SOUNDNESS']}  "
        f"LAYERS: {cat['ARCHITECTURE_LAYERS']}  "
        f"FIELDS: {cat['CUSTOM_FIELD_BLOAT']}  "
        f"GOVERNANCE: {cat['GOVERNANCE_VIOLATION']}"
    )
    lines.append("-" * 104)

    if not report["findings"]:
        lines.append("PASS: Blueprint passes all 7-layer, workflow soundness, custom field, and terminology gates.")
        lines.append("=" * 104)
        return "\n".join(lines)

    headers = ["SEV", "RULE", "CATEGORY", "LOCATION", "FINDING"]
    rows: List[List[str]] = []
    for f in report["findings"]:
        loc = f"{f['file']}:{f['line']}"
        if len(loc) > 30:
            loc = "..." + loc[-27:]
        title = f["title"]
        if len(title) > 42:
            title = title[:39] + "..."
        rows.append([f["severity"], f["rule_id"], f["category"], loc, title])

    widths = [
        max(len(headers[i]), max((len(r[i]) for r in rows), default=0))
        for i in range(len(headers))
    ]

    def fmt_row(cols: Sequence[str]) -> str:
        return " | ".join(col.ljust(widths[i]) for i, col in enumerate(cols))

    lines.append(fmt_row(headers))
    lines.append("-+-".join("-" * w for w in widths))
    for row in rows:
        lines.append(fmt_row(row))

    lines.append("-" * 104)
    lines.append("REMEDIATION DETAILS:")
    for idx, f in enumerate(report["findings"], start=1):
        lines.append(
            f"  [{idx}] ({f['severity']} / {f['rule_id']}) {f['file']}:{f['line']} -- {f['title']}"
        )
        lines.append(f"      Evidence : {f['snippet']}")
        lines.append(f"      Jira Fix : {f['remediation']}")
    lines.append("=" * 104)
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------


def parse_args(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="audit_jira_blueprint.py",
        description=(
            "Audit Jira onboarding Markdown blueprints and Python deck scripts for "
            "forbidden terms, workflow dead-ends, missing resolutions, 7-layer completeness, "
            "custom field bloat, and regulated governance compliance."
        ),
    )
    parser.add_argument(
        "target",
        nargs="?",
        default=".",
        help="Path to a Jira blueprint Markdown file, Python script, or deliverable directory.",
    )
    parser.add_argument(
        "--forbidden",
        default="",
        help="Comma-separated list of additional forbidden terms to scrub (e.g. 'Planview,Clarity,LegacyOrg').",
    )
    parser.add_argument(
        "--no-default-forbidden",
        action="store_true",
        help="Disable built-in default legacy tool blacklist (use only --forbidden and context terms).",
    )
    parser.add_argument(
        "--context",
        default="",
        help="Optional path to .agents/jira-context.md to auto-load client-specific forbidden terms.",
    )
    parser.add_argument(
        "--format",
        choices=["table", "json"],
        default="table",
        help="Output format (default: table).",
    )
    parser.add_argument(
        "--exclude",
        action="append",
        default=[],
        help="Additional file or directory name to exclude (may be repeated).",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    try:
        args = parse_args(argv if argv is not None else sys.argv[1:])
        target_path = Path(args.target).resolve()

        if not target_path.exists():
            print(f"ERROR: Target path does not exist: {args.target}", file=sys.stderr)
            return 2

        # Resolve context file for automatic forbidden-term loading
        context_path: Optional[Path] = None
        if args.context:
            context_path = Path(args.context).resolve()
            if not context_path.is_file():
                print(f"ERROR: Context file does not exist: {args.context}", file=sys.stderr)
                return 2
        else:
            search_root = target_path if target_path.is_dir() else target_path.parent
            for cand in (search_root / ".agents" / "jira-context.md", search_root.parent / ".agents" / "jira-context.md"):
                if cand.is_file():
                    context_path = cand
                    break

        # Build deduplicated forbidden terms list
        raw_terms: List[str] = []
        if not args.no_default_forbidden:
            raw_terms.extend(DEFAULT_FORBIDDEN_TERMS)
        raw_terms.extend(load_forbidden_terms_from_context(context_path))
        if args.forbidden:
            raw_terms.extend(t.strip() for t in args.forbidden.split(",") if t.strip())

        seen_lower: Set[str] = set()
        forbidden_terms: List[str] = []
        for term in raw_terms:
            key = term.lower()
            if key not in seen_lower:
                seen_lower.add(key)
                forbidden_terms.append(term)

        excludes = set(DEFAULT_EXCLUDES) | set(args.exclude)
        explicit_file = target_path.is_file()
        files = collect_files(target_path, excludes)
        base_dir = target_path if target_path.is_dir() else target_path.parent

        all_findings: List[Dict[str, Any]] = []
        blueprints_audited = 0

        for fpath in files:
            try:
                content = fpath.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue

            rel_path = relative_str(fpath, base_dir)
            lines = content.splitlines()

            # Forbidden terminology check applies to ALL scanned docs and Python deck scripts
            all_findings.extend(audit_forbidden_terms(lines, rel_path, forbidden_terms))

            # Full 7-layer, workflow, field & governance audit applies to blueprint docs
            if is_blueprint_markdown(fpath, content, explicit_file):
                blueprints_audited += 1
                all_findings.extend(audit_blueprint_structure(content, lines, rel_path))

        report = build_report(
            target=str(target_path),
            files_scanned=len(files),
            blueprints_audited=blueprints_audited,
            forbidden_terms=forbidden_terms,
            findings=all_findings,
        )

        if args.format == "json":
            print(json.dumps(report, indent=2))
        else:
            print(render_table(report))

        return 1 if report["total_findings"] > 0 else 0

    except KeyboardInterrupt:
        print("ERROR: Audit interrupted by user.", file=sys.stderr)
        return 2
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: Unexpected failure during audit: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
