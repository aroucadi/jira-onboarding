#!/usr/bin/env python3
"""
verify_jira_skill.py — Deterministic verification script for jira-onboarding.

Zero-dependency Python 3 standard library verification script.
Validates:
  1. SKILL.md structure, frontmatter, and line count (<500 lines).
  2. Execution of audit_jira_blueprint.py against reference architecture rubric.
  3. Execution of unit tests in tests/.

Exit Codes:
  0 — All verification checks passed cleanly.
  1 — One or more verification checks failed.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    skill_file = repo_root / "SKILL.md"
    audit_script = repo_root / "scripts" / "audit_jira_blueprint.py"
    rubric_file = repo_root / "references" / "jira-architecture-rubric.md"

    print("[1/3] Verifying SKILL.md structure and line bounds...")
    if not skill_file.is_file():
        print(f"FAIL: Missing SKILL.md at {skill_file}")
        return 1

    lines = skill_file.read_text(encoding="utf-8").splitlines()
    line_count = len(lines)
    print(f"  SKILL.md line count: {line_count} (limit: 500)")
    if line_count >= 500:
        print(f"FAIL: SKILL.md exceeds 500 lines ({line_count})")
        return 1

    if not lines[0].startswith("---"):
        print("FAIL: SKILL.md missing frontmatter opening '---'")
        return 1

    print("[2/3] Executing audit_jira_blueprint.py on reference architecture rubric...")
    if not audit_script.is_file():
        print(f"FAIL: Missing audit_jira_blueprint.py at {audit_script}")
        return 1

    result = subprocess.run(
        [sys.executable, str(audit_script), str(rubric_file), "--format", "table"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"FAIL: audit_jira_blueprint.py exited with code {result.returncode}")
        print(result.stdout)
        print(result.stderr)
        return 1
    print("  audit_jira_blueprint.py self-audit: PASS (exit code 0)")

    print("[3/3] Running Python standard library test suite...")
    test_result = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(repo_root / "tests"), "-p", "test_*.py"],
        capture_output=True,
        text=True,
    )
    if test_result.returncode != 0:
        print(f"FAIL: Unit tests failed with exit code {test_result.returncode}")
        print(test_result.stdout)
        print(test_result.stderr)
        return 1
    print("  Test suite execution: PASS (all tests passed)")

    print("\n✓ jira-onboarding skill verification complete: PASS (exit code 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
