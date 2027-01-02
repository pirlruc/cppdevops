#!/usr/bin/env python3
"""Public API documentation coverage from the Clang AST (CPP-DOC-001).

Counts public declarations in public headers. A declaration counts as
documented when its comment starts with ``/**``, ``/*!``, or ``///``.
Unknown libclang cursor kinds are skipped; their children are still walked.

The public headers are those under ``include/`` and under each
``modules/*/include/`` (the folders of ``lint-units.sh dirs``), or under the
``--include`` folders when given. Every header is parsed in one translation
unit, and each entity (Clang USR) is counted once: it is documented when any
of its declarations is, so a forward declaration or a reopened namespace
without a comment does not hide the documented definition. libclang already
returns the comment of any redeclaration; the combined flag keeps the result
independent of the order of the cursors. An entity with no documented
declaration counts as undocumented and is listed.
"""

from __future__ import annotations

import argparse
import glob
import os
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from clang import cindex
from doc_coverage_headers import (
    DEFAULT_INCLUDE_GLOBS,
    all_public_headers,
    include_roots,
    public_header,
)

DOCUMENTED_PREFIXES = ("/**", "/*!", "///")
COUNTED_KINDS = {
    "NAMESPACE",
    "CLASS_DECL",
    "STRUCT_DECL",
    "CLASS_TEMPLATE",
    "FUNCTION_DECL",
    "FUNCTION_TEMPLATE",
    "CXX_METHOD",
    "CONSTRUCTOR",
    "ENUM_DECL",
    "TYPE_ALIAS_DECL",
    "TYPE_ALIAS_TEMPLATE_DECL",
    "CONCEPT_DECL",
}
MAX_PARENT_DEPTH = 32


@dataclass
class Entry:
    """One counted entity: whether it is documented, and where it is reported."""

    documented: bool
    name: str
    header: Path
    line: int


def library_file() -> str:
    """Return the libclang shared library of the image."""
    matches = sorted(glob.glob("/usr/lib/llvm*/lib/libclang.so*"))
    if not matches:
        print("error: libclang not found under /usr/lib/llvm*/lib", file=sys.stderr)
        sys.exit(1)
    unsuffixed = [path for path in matches if path.endswith("/libclang.so")]
    return unsuffixed[0] if unsuffixed else matches[0]


def documented(node: cindex.Cursor) -> bool:
    """Return whether the cursor has a Doxygen comment."""
    comment = node.raw_comment or ""
    return comment.lstrip().startswith(DOCUMENTED_PREFIXES)


def parents(node: cindex.Cursor) -> list[cindex.Cursor]:
    """Return the semantic parents of a cursor, nearest first."""
    found: list[cindex.Cursor] = []
    parent = node.semantic_parent
    while parent is not None and len(found) < MAX_PARENT_DEPTH:
        try:
            if parent.kind == cindex.CursorKind.TRANSLATION_UNIT:
                break
        except ValueError:
            break
        found.append(parent)
        parent = parent.semantic_parent
    return found


def in_detail_namespace(node: cindex.Cursor) -> bool:
    """Return whether a namespace named detail encloses the cursor."""
    return any(
        parent.kind == cindex.CursorKind.NAMESPACE and parent.spelling == "detail"
        for parent in parents(node)
    )


def qualified_name(node: cindex.Cursor) -> str:
    """Return the name with its enclosing scopes, such as fx::Widget::size."""
    names = [parent.spelling for parent in reversed(parents(node))]
    return "::".join([*names, node.spelling])


def counted(node: cindex.Cursor, kind_name: str, roots: list[Path]) -> Path | None:
    """Return the header of a counted public declaration, or None."""
    if kind_name not in COUNTED_KINDS or not node.spelling:
        return None
    header = public_header(node.location.file.name if node.location.file else None, roots)
    if header is None:
        return None
    hidden = node.access_specifier in (
        cindex.AccessSpecifier.PRIVATE,
        cindex.AccessSpecifier.PROTECTED,
    )
    if hidden or in_detail_namespace(node):
        return None
    return header


def record(node: cindex.Cursor, kind_name: str, header: Path, seen: dict[str, Entry]) -> None:
    """Count one declaration of an entity; a definition names where it is reported."""
    key = node.get_usr() or f"{kind_name}:{node.spelling}:{node.location}"
    entry = seen.get(key)
    if entry is None:
        seen[key] = Entry(documented(node), qualified_name(node), header, node.location.line)
        return
    entry.documented = entry.documented or documented(node)
    if node.is_definition():
        entry.header, entry.line = header, node.location.line


def walk(node: cindex.Cursor, roots: list[Path], seen: dict[str, Entry]) -> None:
    """Count the public declarations under a cursor."""
    try:
        kind = node.kind
    except ValueError:
        kind = None
    if kind is not None:
        header = counted(node, kind.name, roots)
        if header is not None:
            record(node, kind.name, header, seen)
    for child in node.get_children():
        walk(child, roots, seen)


def parse_tu(index: cindex.Index, source: str, args: list[str]) -> cindex.TranslationUnit:
    """Parse the translation unit and fail on any Clang error."""
    tu = index.parse(source, args=args)
    if tu is None:
        print(f"error: clang failed to parse {source}", file=sys.stderr)
        sys.exit(1)
    errors = [diag for diag in tu.diagnostics if diag.severity >= cindex.Diagnostic.Error]
    for diag in errors:
        print(diag, file=sys.stderr)
    if errors:
        sys.exit(1)
    return tu


def collect(roots: list[Path], headers: list[Path], extra_args: list[str]) -> dict[str, Entry]:
    """Parse every header in one translation unit and count its declarations."""
    cindex.Config.set_library_file(library_file())
    index = cindex.Index.create()
    clang_args = ["-std=c++20", "-stdlib=libc++"]
    for include in roots:
        clang_args += ["-I", str(include)]
    clang_args += ["-xc++", *extra_args]
    # Absolute paths: two roots may hold the same relative name.
    lines = ['#include "' + path.as_posix() + '"' for path in headers]
    source = ""
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".cpp", delete=False) as handle:
            handle.write("\n".join(lines) + "\n")
            source = handle.name
        tu = parse_tu(index, source, clang_args)
        seen: dict[str, Entry] = {}
        walk(tu.cursor, roots, seen)
    finally:
        if source:
            os.unlink(source)
    return seen


def main() -> None:
    """Measure the coverage and exit 1 under the threshold."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--threshold", required=True, type=float)
    parser.add_argument(
        "--include",
        action="append",
        help="A public include folder below the root. Repeat for several. "
        "Default: include and modules/*/include.",
    )
    parser.add_argument("clang_args", nargs="*")
    args = parser.parse_args()

    root = args.root.resolve()
    roots = include_roots(root, args.include)
    headers = all_public_headers(roots)
    if not headers:
        where = ", ".join(args.include or DEFAULT_INCLUDE_GLOBS)
        print(f"error: no public headers under {root} ({where})", file=sys.stderr)
        sys.exit(1)

    seen = collect(roots, headers, args.clang_args)
    total = len(seen)
    if total == 0:
        print("error: the AST contained no public declarations", file=sys.stderr)
        sys.exit(1)
    missing = sorted(
        f"{entry.name} ({Path(os.path.relpath(entry.header, root)).as_posix()}:{entry.line})"
        for entry in seen.values()
        if not entry.documented
    )
    for label in missing:
        print(f"undocumented: {label}")
    covered = total - len(missing)
    ratio = 100.0 * covered / total
    print(f"doc_coverage: {covered}/{total} = {ratio:.1f}% (threshold {args.threshold})")
    if ratio + 1e-9 < args.threshold:
        sys.exit(1)


if __name__ == "__main__":
    main()
