"""Public headers for the doc coverage gate (CPP-DOC-001, CPPD-BUG-02).

Standard library only, so check-script-cases.py runs these cases without
libclang. The default folders are include/ and each modules/*/include/, the
folders of lint-units.sh dirs.
"""

from __future__ import annotations

import os
from pathlib import Path

PUBLIC_SUFFIXES = {".h", ".hh", ".hpp", ".hxx"}
DEFAULT_INCLUDE_GLOBS = ("include", "modules/*/include")


def include_roots(root: Path, includes: list[str] | None) -> list[Path]:
    """Return the public include folders, each once, in a stable order."""
    if includes:
        candidates = [root / name for name in includes]
    else:
        candidates = []
        for pattern in DEFAULT_INCLUDE_GLOBS:
            candidates.extend(sorted(root.glob(pattern)))
    roots: list[Path] = []
    for candidate in candidates:
        resolved = candidate.resolve()
        if resolved.is_dir() and resolved not in roots:
            roots.append(resolved)
    return roots


def public_headers(include: Path) -> list[Path]:
    """Return the public headers under one include folder."""
    headers: list[Path] = []
    # rglob does not follow directory links. Module layouts keep include/ as links.
    for dirpath, dirnames, filenames in os.walk(include, followlinks=True):
        parts = Path(dirpath).parts
        if "detail" in parts:
            dirnames.clear()
            continue
        for name in filenames:
            path = Path(dirpath) / name
            if path.suffix not in PUBLIC_SUFFIXES or "detail" in path.parts:
                continue
            headers.append(path)
    return sorted(headers)


def all_public_headers(roots: list[Path]) -> list[Path]:
    """Return the headers of every root; a file two roots reach is listed once."""
    headers: list[Path] = []
    files: set[Path] = set()
    for include in roots:
        for path in public_headers(include):
            resolved = path.resolve()
            if resolved not in files:
                files.add(resolved)
                headers.append(path)
    return headers


def header_relative(filename: str, include: Path) -> Path | None:
    """Return the header path below one include folder, or None."""
    path = Path(filename)
    # Keep the path Clang opened. Resolving first follows include/ directory
    # symlinks into modules/ and then the header is no longer under include/.
    for candidate, root in ((path, include), (path.resolve(), include.resolve())):
        try:
            return candidate.relative_to(root)
        except ValueError:
            continue
    return None


def public_header(filename: str | None, roots: list[Path]) -> Path | None:
    """Return the header below the first root that holds it, or None when it is private."""
    if not filename or Path(filename).suffix not in PUBLIC_SUFFIXES:
        return None
    for include in roots:
        relative = header_relative(filename, include)
        if relative is not None:
            return None if "detail" in relative.parts else include / relative
    return None
