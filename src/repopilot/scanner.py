"""Safe, offline repository file scanner."""

from __future__ import annotations

from dataclasses import dataclass
from fnmatch import fnmatch
from pathlib import Path

DEFAULT_IGNORE_DIRS: frozenset[str] = frozenset({
    ".git",
    ".hg",
    ".svn",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "node_modules",
    ".venv",
    "venv",
    "env",
    "dist",
    "build",
    "target",
    ".tox",
    ".eggs",
})

MAX_TEXT_READ_BYTES = 256 * 1024  # 256 KiB cap per file to keep scans fast and safe


@dataclass(frozen=True)
class RepoSnapshot:
    """Immutable snapshot of a scanned repository's relative paths."""

    root: Path
    files: tuple[str, ...]
    dirs: tuple[str, ...]


def _load_gitignore_patterns(root: Path) -> list[str]:
    """Load simple non-comment patterns from .gitignore if present."""
    gitignore = root / ".gitignore"
    if not gitignore.is_file():
        return []
    patterns: list[str] = []
    try:
        for raw_line in gitignore.read_text(encoding="utf-8", errors="replace").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or line.startswith("!"):
                continue
            patterns.append(line.rstrip("/"))
    except OSError:
        return []
    return patterns


def _is_ignored(rel_posix: str, name: str, patterns: list[str]) -> bool:
    """Return True if a relative POSIX path matches any gitignore pattern."""
    for pat in patterns:
        if fnmatch(name, pat) or fnmatch(rel_posix, pat):
            return True
    return False


def scan_repository(root: Path, respect_gitignore: bool = True) -> RepoSnapshot:
    """Walk `root` safely without following symlinks or executing any repo files."""
    resolved_root = root.resolve()
    if not resolved_root.is_dir():
        raise FileNotFoundError(f"Repository path does not exist or is not a directory: {root}")

    patterns = _load_gitignore_patterns(resolved_root) if respect_gitignore else []
    files: list[str] = []
    dirs: list[str] = []

    stack: list[Path] = [resolved_root]
    while stack:
        current = stack.pop()
        try:
            entries = sorted(current.iterdir(), key=lambda p: p.name.lower())
        except OSError:
            continue

        for entry in entries:
            if entry.is_symlink():
                continue
            rel = entry.relative_to(resolved_root).as_posix()
            if entry.is_dir():
                if entry.name in DEFAULT_IGNORE_DIRS or _is_ignored(rel, entry.name, patterns):
                    continue
                dirs.append(rel)
                stack.append(entry)
            elif entry.is_file():
                if _is_ignored(rel, entry.name, patterns):
                    continue
                files.append(rel)

    files.sort()
    dirs.sort()
    return RepoSnapshot(root=resolved_root, files=tuple(files), dirs=tuple(dirs))


def read_text_safe(root: Path, rel_path: str, max_bytes: int = MAX_TEXT_READ_BYTES) -> str:
    """Read up to `max_bytes` of UTF-8 text from `root / rel_path` safely."""
    target = root / rel_path
    try:
        with target.open("rb") as handle:
            raw = handle.read(max_bytes)
        if b"\x00" in raw:
            return ""
        return raw.decode("utf-8", errors="replace")
    except OSError:
        return ""
