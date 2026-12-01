"""
test_audit_jira_blueprint.py — Unit test suite for audit_jira_blueprint.py.

Uses Python standard library unittest only (zero external dependencies).
"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
AUDIT_SCRIPT = REPO_ROOT / "scripts" / "audit_jira_blueprint.py"
RUBRIC_FILE = REPO_ROOT / "references" / "jira-architecture-rubric.md"


class TestAuditJiraBlueprint(unittest.TestCase):
    def test_audit_reference_rubric_passes(self):
        """Test that the reference architecture rubric passes audit with exit code 0."""
        result = subprocess.run(
            [sys.executable, str(AUDIT_SCRIPT), str(RUBRIC_FILE), "--format", "table"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, f"Expected exit code 0, got {result.returncode}\n{result.stdout}")
        self.assertIn("CLEAN", result.stdout)

    def test_forbidden_term_detected(self):
        """Test that forbidden terms like 'Planview' trigger exit code 1."""
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as tmp:
            tmp.write("# Blueprint with Planview legacy migration")
            tmp_path = tmp.name

        try:
            result = subprocess.run(
                [sys.executable, str(AUDIT_SCRIPT), tmp_path, "--format", "table"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 1, "Expected exit code 1 for forbidden term")
            self.assertIn("FORBIDDEN_TERM", result.stdout)
        finally:
            Path(tmp_path).unlink(missing_ok=True)

    def test_cli_help_flag(self):
        """Test that --help displays usage and exits with code 0."""
        result = subprocess.run(
            [sys.executable, str(AUDIT_SCRIPT), "--help"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("audit_jira_blueprint.py", result.stdout)


if __name__ == "__main__":
    unittest.main()
