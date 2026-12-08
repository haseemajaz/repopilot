"""Command-line interface for RepoPilot."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from repopilot import __version__
from repopilot.auditor import run_audit
from repopilot.detectors import analyze_onboarding
from repopilot.formatter import format_audit, format_onboarding
from repopilot.scanner import scan_repository


def build_parser() -> argparse.ArgumentParser:
    """Build the top-level CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="repopilot",
        description="Deterministic repository onboarding, OSS readiness, and CI hygiene CLI.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    subparsers = parser.add_subparsers(dest="command", required=True)

    onboard_cmd = subparsers.add_parser("onboard", help="Generate a developer onboarding summary.")
    onboard_cmd.add_argument("path", nargs="?", default=".", help="Path to the repository (default: .)")
    onboard_cmd.add_argument(
        "--format",
        choices=("text", "markdown", "json"),
        default="text",
        help="Output format (default: text)",
    )

    audit_cmd = subparsers.add_parser("audit", help="Audit OSS readiness and CI/security hygiene.")
    audit_cmd.add_argument("path", nargs="?", default=".", help="Path to the repository (default: .)")
    audit_cmd.add_argument(
        "--format",
        choices=("text", "markdown", "json"),
        default="text",
        help="Output format (default: text)",
    )
    audit_cmd.add_argument(
        "--fail-under",
        type=int,
        default=0,
        help="Exit with code 1 if audit score is below this threshold (0-100).",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint."""
    parser = build_parser()
    args = parser.parse_args(argv)
    target = Path(args.path)

    try:
        snapshot = scan_repository(target)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.command == "onboard":
        report = analyze_onboarding(snapshot)
        print(format_onboarding(report, args.format))
        return 0

    if args.command == "audit":
        report = run_audit(snapshot)
        print(format_audit(report, args.format))
        if report.score < args.fail_under:
            return 1
        return 0

    return 2
