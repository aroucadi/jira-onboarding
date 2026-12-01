# Security Policy

`jira-onboarding` takes the security, reliability, and data privacy of enterprise IT and regulated architectures seriously. Because this skill processes confidential banking procedures, operational RACI charts, and enterprise migration notes, ensuring zero leakage of proprietary systems, credentials, or internal identifiers is paramount.

---

## Supported Versions

Security updates are actively maintained for the following versions:

| Version | Supported | Notes |
| :--- | :--- | :--- |
| `1.0.x` (main) | :white_check_mark: | Active release branch |
| `< 1.0` | :x: | Unsupported prototype snapshots |

---

## Reporting a Vulnerability

If you discover a security vulnerability, data leakage vector, or prompt injection vulnerability within `jira-onboarding`:

**Please DO NOT open a public GitHub issue.** Public issues disclose vulnerabilities before a patch can be deployed.

Instead, please report security concerns via:
1. **GitHub Private Vulnerability Reporting:** Navigate to the **Security** tab of the repository and select **Report a vulnerability**.
2. **Security Contact:** Email security concerns directly to `security@agent-skills.org`.

### What to Include in Your Report

To help us triage and resolve the issue quickly, please provide:
- Description of the vulnerability or security flaw.
- Step-by-step instructions or minimal reproducible test case (e.g. malformed blueprint or scanner bypass).
- Potential impact (e.g., unintended data disclosure, unscrubbed terminology, arbitrary script execution).
- Affected environment, Python version, OS, and agent harness.
- Proposed fix or mitigation, if available.

### Response Timelines & SLA

- **Initial Acknowledgment:** Within 48 hours of report submission.
- **Triage & Severity Assessment:** Within 5 business days.
- **Patch & Advisory Release:** Coordinated with the reporter before public disclosure.

---

## Security Architecture & Threat Model

`jira-onboarding` operates under strict security boundaries:
1. **Zero External Audit Dependencies:** `audit_jira_blueprint.py` relies exclusively on the Python standard library, eliminating third-party supply chain risks and malicious dependencies.
2. **Deterministic Offline Inspection:** Audits analyze files locally using AST and regex parsing without network transmissions.
3. **Automated Forbidden Terminology Scrubbing:** Scanners actively flag legacy tool identifiers, unapproved sync names, and confidential project codenames before blueprints are released.
4. **Zero Secrets Logging:** Scanners detect credential patterns, private keys, and `.env*` files before commits.
