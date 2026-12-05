"""AST symbol scanner and hidden-symbol leakage auditor."""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ModuleSymbols:
    """Public top-level classes and functions discovered via AST."""

    module_path: str
    classes: tuple[str, ...]
    functions: tuple[str, ...]


def scan_python_file(path: Path, root: Path | None = None) -> ModuleSymbols:
    """Parse a Python source file and return its public top-level symbols."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    classes: list[str] = []
    functions: list[str] = []

    for node in tree.body:
        if isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
            classes.append(node.name)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
            functions.append(node.name)

    rel_path = str(path.relative_to(root)) if root else str(path)
    return ModuleSymbols(
        module_path=rel_path.replace("\\", "/"),
        classes=tuple(sorted(classes)),
        functions=tuple(sorted(functions)),
    )


def find_hidden_symbol_references(test_source: str) -> list[str]:
    """Detect references to private attributes or functions (leading single underscore)."""
    tree = ast.parse(test_source)
    flagged: set[str] = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and _is_private_name(node.attr):
            flagged.add(node.attr)
        elif isinstance(node, ast.Name) and _is_private_name(node.id):
            flagged.add(node.id)

    return sorted(flagged)


def _is_private_name(name: str) -> bool:
    return name.startswith("_") and not name.startswith("__")
