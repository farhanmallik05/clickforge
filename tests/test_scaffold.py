"""Unit tests for the ClickForge Sprint 1 starter scaffold."""

from __future__ import annotations

import json
from pathlib import Path

from clickforge.cli import main
from clickforge.harbor import build_harbor_skeleton
from clickforge.ledger import RunLedger, TaskRunRecord
from clickforge.planner import ORTHOGONAL_ARCHETYPES, get_archetype
from clickforge.scanner import find_hidden_symbol_references, scan_python_file


def test_five_orthogonal_archetypes_present() -> None:
    assert len(ORTHOGONAL_ARCHETYPES) == 5
    task_ids = {item.task_id for item in ORTHOGONAL_ARCHETYPES}
    assert len(task_ids) == 5
    assert get_archetype("task_01_option_groups").title == "Mutually exclusive option groups"


def test_ast_scanner_ignores_private_symbols(tmp_path: Path) -> None:
    sample = tmp_path / "sample.py"
    sample.write_text(
        "class PublicCmd:\n    pass\n\n"
        "class _PrivateHelper:\n    pass\n\n"
        "def public_fn():\n    return 1\n\n"
        "def _private_fn():\n    return 2\n",
        encoding="utf-8",
    )
    symbols = scan_python_file(sample, root=tmp_path)
    assert symbols.module_path == "sample.py"
    assert symbols.classes == ("PublicCmd",)
    assert symbols.functions == ("public_fn",)


def test_hidden_symbol_auditor_flags_private_refs() -> None:
    test_code = "def test_case(cmd):\n    assert cmd._internal_state == 1\n    assert __name__\n"
    assert find_hidden_symbol_references(test_code) == ["_internal_state"]


def test_ledger_records_and_filters_runs(tmp_path: Path) -> None:
    ledger = RunLedger(tmp_path / "ledger.db")
    ledger.record(TaskRunRecord("task_01_option_groups", 1, "nop", 0.0, "passed"))
    ledger.record(TaskRunRecord("task_02_schema_export", 1, "oracle", 1.0, "passed"))

    runs = ledger.list_runs("task_01_option_groups")
    assert len(runs) == 1
    assert runs[0].gate == "nop"
    assert runs[0].reward == 0.0


def test_harbor_skeleton_creates_required_files(tmp_path: Path) -> None:
    archetype = get_archetype("task_01_option_groups")
    task_dir = build_harbor_skeleton(archetype, tmp_path)

    for rel in (
        "task.toml",
        "instruction.md",
        "environment/Dockerfile",
        "solution/solve.sh",
        "tests/test.sh",
        "validation/reward_summary.json",
    ):
        assert (task_dir / rel).is_file()

    summary = json.loads((task_dir / "validation" / "reward_summary.json").read_text(encoding="utf-8"))
    assert summary["task_id"] == "task_01_option_groups"
    assert "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1" in summary["target_commit"]


def test_cli_plan_and_init_task(tmp_path: Path) -> None:
    assert main(["plan"]) == 0
    assert main(["init-task", "--task-id", "task_03_param_pipeline", "--out", str(tmp_path)]) == 0
    assert (tmp_path / "task_03_param_pipeline" / "task.toml").is_file()
