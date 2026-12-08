"""Stack, entrypoint, and command detectors for repository onboarding."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from repopilot.scanner import RepoSnapshot, read_text_safe

ENTRY_FILENAMES: frozenset[str] = frozenset({
    "__main__.py",
    "main.py",
    "cli.py",
    "app.py",
    "manage.py",
    "index.js",
    "index.ts",
    "server.js",
    "main.rs",
    "main.go",
    "index.html",
})

DIR_ROLES: dict[str, str] = {
    "src": "Source code",
    "lib": "Library modules",
    "tests": "Automated test suite",
    "test": "Automated test suite",
    "docs": "Documentation",
    "doc": "Documentation",
    "scripts": "Utility and automation scripts",
    "examples": "Usage examples",
    ".github": "GitHub workflows and templates",
    "rtl": "Hardware RTL / Verilog modules",
    "tb": "Hardware testbenches",
}


@dataclass(frozen=True)
class OnboardingReport:
    """Structured onboarding summary for a repository."""

    repo_name: str
    root_path: str
    total_files: int
    total_dirs: int
    stacks: tuple[str, ...]
    entrypoints: tuple[str, ...]
    install_commands: tuple[str, ...]
    test_commands: tuple[str, ...]
    directory_map: tuple[tuple[str, str], ...]


def _has_ext(files: Iterable[str], exts: tuple[str, ...]) -> bool:
    return any(f.lower().endswith(exts) for f in files)


def detect_stacks(snapshot: RepoSnapshot) -> tuple[str, ...]:
    """Identify primary languages, frameworks, and build systems."""
    files_set = set(snapshot.files)
    stacks: list[str] = []

    if (
        "pyproject.toml" in files_set
        or "setup.py" in files_set
        or "requirements.txt" in files_set
        or _has_ext(snapshot.files, (".py",))
    ):
        stacks.append("Python")

    if "package.json" in files_set or _has_ext(snapshot.files, (".ts", ".tsx", ".js", ".jsx")):
        stacks.append("Node.js / JavaScript")

    if "Cargo.toml" in files_set or _has_ext(snapshot.files, (".rs",)):
        stacks.append("Rust")

    if "go.mod" in files_set or _has_ext(snapshot.files, (".go",)):
        stacks.append("Go")

    if _has_ext(snapshot.files, (".v", ".sv", ".vh", ".svh")):
        stacks.append("Verilog / SystemVerilog")

    if "Dockerfile" in files_set or "docker-compose.yml" in files_set or "compose.yml" in files_set:
        stacks.append("Docker")

    if "Makefile" in files_set:
        stacks.append("Make")

    if not stacks and _has_ext(snapshot.files, (".html", ".css")):
        stacks.append("Static Web (HTML/CSS)")

    return tuple(stacks)


def suggest_commands(snapshot: RepoSnapshot, stacks: tuple[str, ...]) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Suggest safe install and test commands based on detected manifest files."""
    files_set = set(snapshot.files)
    install_cmds: list[str] = []
    test_cmds: list[str] = []

    if "Python" in stacks:
        if "pyproject.toml" in files_set or "setup.py" in files_set:
            install_cmds.append("pip install -e .")
        elif "requirements.txt" in files_set:
            install_cmds.append("pip install -r requirements.txt")

        has_tests = any(
            f.startswith("tests/") or f.startswith("test/") or Path(f).name.startswith("test_")
            for f in snapshot.files
        )
        if has_tests:
            pyproject_text = read_text_safe(snapshot.root, "pyproject.toml") if "pyproject.toml" in files_set else ""
            if "pytest" in pyproject_text.lower():
                test_cmds.append("pytest")
            else:
                test_cmds.append("python -m unittest discover")

    if "Node.js / JavaScript" in stacks and "package.json" in files_set:
        install_cmds.append("npm install")
        pkg_text = read_text_safe(snapshot.root, "package.json")
        if '"test"' in pkg_text:
            test_cmds.append("npm test")

    if "Rust" in stacks and "Cargo.toml" in files_set:
        install_cmds.append("cargo build")
        test_cmds.append("cargo test")

    if "Go" in stacks and "go.mod" in files_set:
        install_cmds.append("go mod download")
        test_cmds.append("go test ./...")

    if "Verilog / SystemVerilog" in stacks:
        test_cmds.append("iverilog / verilator (run simulation on testbench)")

    return tuple(install_cmds), tuple(test_cmds)


def detect_entrypoints(snapshot: RepoSnapshot) -> tuple[str, ...]:
    """Find likely entrypoint files in the repository."""
    found: list[str] = []
    for rel in snapshot.files:
        name = Path(rel).name
        if name in ENTRY_FILENAMES or name.endswith("_tb.v") or name.startswith("tb_"):
            found.append(rel)
    return tuple(found[:15])


def build_directory_map(snapshot: RepoSnapshot) -> tuple[tuple[str, str], ...]:
    """Summarize top-level directories and their inferred roles."""
    top_dirs = sorted({d.split("/")[0] for d in snapshot.dirs if "/" not in d})
    mapped: list[tuple[str, str]] = []
    for d in top_dirs:
        role = DIR_ROLES.get(d.lower(), "Project directory")
        mapped.append((d, role))
    return tuple(mapped)


def analyze_onboarding(snapshot: RepoSnapshot) -> OnboardingReport:
    """Produce a complete OnboardingReport from a RepoSnapshot."""
    stacks = detect_stacks(snapshot)
    install_cmds, test_cmds = suggest_commands(snapshot, stacks)
    entrypoints = detect_entrypoints(snapshot)
    dir_map = build_directory_map(snapshot)
    return OnboardingReport(
        repo_name=snapshot.root.name,
        root_path=str(snapshot.root),
        total_files=len(snapshot.files),
        total_dirs=len(snapshot.dirs),
        stacks=stacks,
        entrypoints=entrypoints,
        install_commands=install_cmds,
        test_commands=test_cmds,
        directory_map=dir_map,
    )
