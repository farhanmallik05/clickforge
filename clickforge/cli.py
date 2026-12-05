"""Single-command CLI entrypoint for ClickForge."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from clickforge import __version__
from clickforge.config import ClickForgeConfig
from clickforge.harbor import build_harbor_skeleton
from clickforge.planner import ORTHOGONAL_ARCHETYPES, get_archetype
from clickforge.scanner import scan_python_file


def build_parser() -> argparse.ArgumentParser:
    """Create the ClickForge CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="clickforge",
        description="Automated Harbor v0.25.x Task Factory on pallets/click 8.5.1",
    )
    parser.add_argument("--version", action="version", version=f"clickforge {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("plan", help="List the five orthogonal Click 8.5.1 task archetypes")

    scan_parser = subparsers.add_parser("scan", help="Scan a Python file for public AST symbols")
    scan_parser.add_argument("path", type=Path, help="Path to Python source file")

    init_parser = subparsers.add_parser(
        "init-task",
        help="Generate a Harbor v0.25.x task folder skeleton for an archetype",
    )
    init_parser.add_argument(
        "--task-id",
        required=True,
        choices=[a.task_id for a in ORTHOGONAL_ARCHETYPES],
        help="Orthogonal task archetype identifier",
    )
    init_parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Output directory (defaults to CLICKFORGE_OUTPUT_DIR or ./out)",
    )

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the ClickForge CLI."""
    parser = build_parser()
    args = parser.parse_args(argv)
    config = ClickForgeConfig.from_env()

    if args.command == "plan":
        for item in ORTHOGONAL_ARCHETYPES:
            modules = ", ".join(item.target_modules)
            print(f"{item.task_id}: {item.title} [{modules}] -> {item.verified_behaviour}")
        return 0

    if args.command == "scan":
        symbols = scan_python_file(args.path)
        print(f"Module: {symbols.module_path}")
        print(f"Classes: {', '.join(symbols.classes) or '(none)'}")
        print(f"Functions: {', '.join(symbols.functions) or '(none)'}")
        return 0

    if args.command == "init-task":
        archetype = get_archetype(args.task_id)
        out_dir = args.out or config.output_dir
        task_dir = build_harbor_skeleton(
            archetype=archetype,
            output_dir=out_dir,
            target_commit=config.target_commit,
        )
        print(f"Initialized Harbor v0.25.x skeleton at {task_dir}")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
