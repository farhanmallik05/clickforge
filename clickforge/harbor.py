"""Harbor v0.25.x task folder and manifest builder."""

from __future__ import annotations

import json
from pathlib import Path

from clickforge.config import DEFAULT_TARGET_COMMIT
from clickforge.planner import TaskArchetype


def build_harbor_skeleton(
    archetype: TaskArchetype,
    output_dir: Path,
    target_commit: str = DEFAULT_TARGET_COMMIT,
) -> Path:
    """Create a Harbor v0.25.x task skeleton directory for a given archetype."""
    task_dir = output_dir / archetype.task_id
    env_dir = task_dir / "environment"
    sol_dir = task_dir / "solution"
    tests_dir = task_dir / "tests"
    val_dir = task_dir / "validation"

    for directory in (env_dir, sol_dir, tests_dir, val_dir):
        directory.mkdir(parents=True, exist_ok=True)

    (task_dir / "task.toml").write_text(
        _render_task_toml(archetype, target_commit),
        encoding="utf-8",
    )
    (task_dir / "instruction.md").write_text(
        _render_instruction_md(archetype),
        encoding="utf-8",
    )
    (env_dir / "Dockerfile").write_text(
        _render_dockerfile(target_commit),
        encoding="utf-8",
    )
    (sol_dir / "solve.sh").write_text(
        "#!/usr/bin/env bash\nset -euo pipefail\ngit apply /solution/gold.patch\n",
        encoding="utf-8",
    )
    (tests_dir / "test.sh").write_text(
        "#!/usr/bin/env bash\nset -euo pipefail\npytest /tests/test_outputs.py\n",
        encoding="utf-8",
    )
    (val_dir / "reward_summary.json").write_text(
        json.dumps(
            {
                "task_id": archetype.task_id,
                "target_commit": target_commit,
                "gates": {
                    "nop": None,
                    "oracle": None,
                    "mutation_kill_rate": None,
                    "regression_pass": None,
                    "stable_x3": None,
                },
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    return task_dir


def _render_task_toml(archetype: TaskArchetype, target_commit: str) -> str:
    modules = ", ".join(f'"{m}"' for m in archetype.target_modules)
    return (
        f'version = "0.25"\n\n'
        f"[task]\n"
        f'id = "{archetype.task_id}"\n'
        f'title = "{archetype.title}"\n'
        f'target_repo = "pallets/click"\n'
        f'target_ref = "8.5.1"\n'
        f'target_commit = "{target_commit}"\n'
        f"target_modules = [{modules}]\n\n"
        f"[verifier]\n"
        f"timeout_sec = 300\n"
    )


def _render_instruction_md(archetype: TaskArchetype) -> str:
    modules = "\n".join(f"- `{m}`" for m in archetype.target_modules)
    return (
        f"# {archetype.title}\n\n"
        f"Implement `{archetype.title}` in `pallets/click` 8.5.1.\n\n"
        f"## Target Modules\n{modules}\n\n"
        f"## Required Behaviour\n"
        f"- {archetype.verified_behaviour}\n"
    )


def _render_dockerfile(target_commit: str) -> str:
    return (
        "FROM python:3.12-slim\n\n"
        "RUN apt-get update && apt-get install -y --no-install-recommends git "
        "&& rm -rf /var/lib/apt/lists/*\n\n"
        "WORKDIR /workspace\n"
        f"RUN git clone https://github.com/pallets/click.git /workspace/click \\\n"
        f"    && cd /workspace/click \\\n"
        f"    && git checkout {target_commit} \\\n"
        '    && pip install --no-cache-dir -e ".[dev]" pytest\n\n'
        "WORKDIR /workspace/click\n"
    )
