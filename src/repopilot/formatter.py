"""Output formatters for OnboardingReport and AuditReport."""

from __future__ import annotations

import json
from dataclasses import asdict

from repopilot.auditor import AuditReport
from repopilot.detectors import OnboardingReport


def format_onboarding(report: OnboardingReport, fmt: str) -> str:
    """Format an OnboardingReport as text, markdown, or json."""
    if fmt == "json":
        return json.dumps(asdict(report), indent=2)

    if fmt == "markdown":
        lines = [
            f"# Onboarding Guide: {report.repo_name}",
            "",
            f"- **Path:** `{report.root_path}`",
            f"- **Files:** {report.total_files} | **Directories:** {report.total_dirs}",
            f"- **Detected Stacks:** {', '.join(report.stacks) if report.stacks else 'None detected'}",
            "",
            "## Quickstart Commands",
            "",
        ]
        if report.install_commands:
            lines.append("**Install / Build:**")
            for cmd in report.install_commands:
                lines.append(f"- `{cmd}`")
        if report.test_commands:
            lines.append("**Test:**")
            for cmd in report.test_commands:
                lines.append(f"- `{cmd}`")
        if not report.install_commands and not report.test_commands:
            lines.append("- No standard build/test commands inferred.")

        if report.entrypoints:
            lines.extend(["", "## Likely Entrypoints", ""])
            for ep in report.entrypoints:
                lines.append(f"- `{ep}`")

        if report.directory_map:
            lines.extend(["", "## Directory Overview", "", "| Directory | Role |", "| :--- | :--- |"])
            for d, role in report.directory_map:
                lines.append(f"| `{d}/` | {role} |")

        return "\n".join(lines)

    lines = [
        f"RepoPilot Onboarding: {report.repo_name}",
        f"Files: {report.total_files} | Directories: {report.total_dirs}",
        f"Stacks: {', '.join(report.stacks) if report.stacks else 'None detected'}",
        "",
        "Install / Build:",
        *([f"  - {c}" for c in report.install_commands] or ["  - (none inferred)"]),
        "Tests:",
        *([f"  - {c}" for c in report.test_commands] or ["  - (none inferred)"]),
        "Entrypoints:",
        *([f"  - {e}" for e in report.entrypoints] or ["  - (none detected)"]),
    ]
    return "\n".join(lines)


def format_audit(report: AuditReport, fmt: str) -> str:
    """Format an AuditReport as text, markdown, or json."""
    if fmt == "json":
        return json.dumps(asdict(report), indent=2)

    if fmt == "markdown":
        lines = [
            f"# OSS Readiness & Hygiene Audit: {report.repo_name}",
            "",
            f"**Score:** {report.score}/{report.max_score} | **License:** {report.detected_license}",
            "",
            "## Readiness Checklist",
            "",
            "| Check | Status | Weight | Detail |",
            "| :--- | :--- | :---: | :--- |",
        ]
        for c in report.checks:
            status = "PASS" if c.passed else "FAIL"
            lines.append(f"| {c.name} | {status} | {c.weight} | {c.detail} |")

        if report.security_findings:
            lines.extend(["", "## Security & CI Hygiene Findings", ""])
            for f in report.security_findings:
                lines.append(f"- **[{f.severity.upper()}]** `{f.file_path}`: {f.message}")
        else:
            lines.extend(["", "## Security & CI Hygiene Findings", "", "No issues detected."])

        return "\n".join(lines)

    lines = [
        f"RepoPilot Audit: {report.repo_name}",
        f"OSS Readiness Score: {report.score}/{report.max_score} (License: {report.detected_license})",
        "",
        "Checks:",
    ]
    for c in report.checks:
        mark = "[PASS]" if c.passed else "[FAIL]"
        lines.append(f"  {mark} {c.name} ({c.weight} pts) - {c.detail}")
        if not c.passed and c.remediation:
            lines.append(f"         Fix: {c.remediation}")

    lines.append("")
    lines.append(f"Security & CI Findings ({len(report.security_findings)}):")
    if report.security_findings:
        for f in report.security_findings:
            lines.append(f"  [{f.severity.upper()}] {f.file_path}: {f.message}")
    else:
        lines.append("  None detected.")

    return "\n".join(lines)
