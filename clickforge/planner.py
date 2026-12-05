"""Orthogonal feature task archetypes for pallets/click 8.5.1."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TaskArchetype:
    """Definition of one disjoint Click feature task axis."""

    task_id: str
    title: str
    target_modules: tuple[str, ...]
    verified_behaviour: str


ORTHOGONAL_ARCHETYPES: tuple[TaskArchetype, ...] = (
    TaskArchetype(
        task_id="task_01_option_groups",
        title="Mutually exclusive option groups",
        target_modules=("src/click/core.py", "src/click/decorators.py"),
        verified_behaviour="CLI conflicts, env precedence, defaults",
    ),
    TaskArchetype(
        task_id="task_02_schema_export",
        title="JSON CLI schema introspection",
        target_modules=("src/click/core.py", "src/click/formatting.py"),
        verified_behaviour="Recursive subcommands, hidden-flag filter",
    ),
    TaskArchetype(
        task_id="task_03_param_pipeline",
        title="Composable ParamType pipelines",
        target_modules=("src/click/types.py", "src/click/core.py"),
        verified_behaviour="Chained converters, short-circuit errors",
    ),
    TaskArchetype(
        task_id="task_04_cmd_aliases",
        title="Command aliases & deprecation",
        target_modules=("src/click/core.py", "src/click/decorators.py"),
        verified_behaviour="Alias dispatch, stderr hooks, collisions",
    ),
    TaskArchetype(
        task_id="task_05_config_layers",
        title="Layered config precedence loader",
        target_modules=("src/click/core.py", "src/click/decorators.py"),
        verified_behaviour="CLI > env > TOML/JSON > default",
    ),
)


def get_archetype(task_id: str) -> TaskArchetype:
    """Return an orthogonal task archetype by ID or raise KeyError."""
    for archetype in ORTHOGONAL_ARCHETYPES:
        if archetype.task_id == task_id:
            return archetype
    raise KeyError(f"Unknown task archetype: {task_id}")
