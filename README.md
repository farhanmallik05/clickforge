# ClickForge

**Automated Harbor v0.25.x Coding Task Factory on `pallets/click` 8.5.1**

> **Innodata AI Hackathon — Track 1: Coding Task Factory**  
> **Team:** Algo Alchemist — **Farhan Mallik** (Team Leader) & **Ankit Maurya** (Member)

[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![Harbor v0.25.x](https://img.shields.io/badge/harbor-v0.25.x-0a7ea4.svg)](#five-automated-harbor-proof-gates)
[![Target: pallets/click 8.5.1](https://img.shields.io/badge/target-pallets%2Fclick%208.5.1-orange.svg)](#target-repository)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

ClickForge is a closed-loop Python task factory that turns `pallets/click` 8.5.1 into **five Harbor v0.25.x-verified feature engineering tasks** automatically. A diversity planner locks five disjoint, non-upstream feature axes; a spec writer produces behaviour-only `instruction.md` files first; isolated agents synthesize `gold.patch` and `pytest` suites; and Harbor NOP/Oracle runs, an AST mutation gate, and a regression guard prove every task—while real Docker `stderr` feeds a bounded auto-repair loop (max 3 retries).

📄 **Pitch Deck:** [InnodataAlgoAlchemistClickForgeFinal.pdf](docs/InnodataAlgoAlchemistClickForgeFinal.pdf)  
🏗️ **Architecture Spec:** [docs/architecture.md](docs/architecture.md)

---

## Key Capabilities

- **AST Repo Scanner:** Parses `pallets/click` 8.5.1 ASTs to map public classes, decorators, and baseline test IDs (`2,410` green baseline tests; 24 pager tests excluded) for `pass_to_pass.json`.
- **Orthogonal Diversity Planner:** Locks 5 disjoint feature axes across separate Click modules and verifies zero upstream duplication.
- **Spec-First Isolation & Zero-Leakage Audit:** Writes behaviour-only `instruction.md` first, synthesizes `gold.patch` and `pytest` suites in isolated contexts, and lints tests for hidden internal symbols.
- **Five-Gate Harbor Docker Proof:** Enforces NOP (`0.0`), Oracle (`1.0`), AST mutation killing (`80%` floor / `100%` target), regression guarding (`70%+` shared-line coverage), and 3x container determinism.
- **Bounded Self-Repair Loop:** Feeds real Docker `stderr` or surviving mutant diagnostics back into patch/test repair (strictly capped at 3 retries per task).
- **Host-Only Security Isolation:** Model API keys live strictly in host environment variables and are never mounted inside Harbor task containers.

---

## Process Flow: Plan → Write → Prove → Repair

```
[1. Clone + Scan] ─▶ [2. Plan Feature] ─▶ [3. Write Spec] ─▶ [4. Write Code] ─▶ [5. Prove (Gate)] ─▶ [6. Package]
   Pin click 8.5.1     Pick disjoint        instruction.md     gold.patch &         Harbor NOP, Oracle,   task.toml, solve.sh,
   parse AST,          module, verify       first, hidden-     pytest from          mutants & regression  logs & reward report
   catalog baseline    non-upstream         symbol audit       isolated contexts    (max 3 repair tries)
```

### Five Automated Harbor Proof Gates

| Gate | Name | Pass Condition |
| :--- | :--- | :--- |
| **G1** | `NOP 0.0` | All `fail_to_pass` tests fail; all `pass_to_pass` baseline tests pass |
| **G2** | `Oracle 1.0` | All `fail_to_pass` + `pass_to_pass` tests pass (`reward == 1.0`) |
| **G3** | `Mutants Die` | Injected AST faults killed (`80%` floor, `100%` target) |
| **G4** | `Regress Guard` | `70%+` shared-line coverage with no `pass_to_pass` regressions |
| **G5** | `Stable x3` | 3 identical Harbor container runs with 0 flaky tests |

**Harbor Reward Contract:** `P2P failure -> 0.0` | `All F2P + P2P pass -> 1.0` | `Partial F2P -> passed/total` | `Env crash -> null (blocked)`

---

## Five Orthogonal Task Archetypes (`pallets/click` 8.5.1)

| Task | Feature Archetype | Target Modules | Verified Behaviour |
| :--- | :--- | :--- | :--- |
| **Task 01** | Mutually exclusive option groups | `core.py`, `decorators.py` | CLI conflicts, env precedence, defaults |
| **Task 02** | JSON CLI schema introspection | `core.py`, `formatting.py` | Recursive subcommands, hidden-flag filter |
| **Task 03** | Composable `ParamType` pipelines | `types.py`, `core.py` | Chained converters, short-circuit errors |
| **Task 04** | Command aliases & deprecation | `core.py`, `decorators.py` | Alias dispatch, stderr hooks, collisions |
| **Task 05** | Layered config precedence loader | `core.py`, `decorators.py` | `CLI > env > TOML/JSON > default` |

---

## Target Repository

- **Upstream:** `pallets/click` `8.5.1`
- **Pinned Commit:** `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`
- **Container Base:** `python:3.12-slim` with editable `click` + `pytest`

---

## Repository Structure

```text
clickforge/
├── clickforge/                  # Python 3.12+ orchestrator package
│   ├── __init__.py
│   ├── cli.py                   # Single-command CLI (`clickforge`)
│   ├── config.py                # Host env-var configuration & constants
│   ├── ledger.py                # SQLite run ledger for prompts, retries & rewards
│   ├── planner.py               # Orthogonal task archetype definitions
│   ├── scanner.py               # AST public symbol scanner for Python modules
│   └── harbor.py                # Harbor v0.25.x task folder & manifest builder
├── docker/
│   └── Dockerfile.base          # Shared python:3.12-slim base layer for Harbor tasks
├── docs/
│   ├── architecture.md          # Detailed system architecture & contracts
│   └── InnodataAlgoAlchemistClickForgeFinal.pdf
├── tests/
│   └── test_scaffold.py         # Unit tests for scanner, planner, ledger & Harbor builder
├── .env.example                 # Host-only environment variable template
├── .gitignore
├── LICENSE
└── pyproject.toml
```

---

## Quickstart (Sprint 1 Starter)

> **Status:** Sprint 1 (*Golden Skeleton*, Dec 5–7). This repository currently contains the core ClickForge package scaffold, SQLite ledger, AST scanner, Harbor v0.25.x package builder, base Dockerfile, and documentation. Full LangGraph agent orchestration, Docker Harbor gate runner, and AST mutation injector are scheduled across Sprints 2–3.

### 1. Setup Environment

```bash
git clone https://github.com/farhanmallik05/clickforge.git
cd clickforge

python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1

pip install -e ".[dev]"
cp .env.example .env
```

### 2. Run CLI & Tests

```bash
# Inspect planned Click 8.5.1 orthogonal task archetypes
clickforge plan

# Initialize a Harbor v0.25.x task skeleton under ./out
clickforge init-task --task-id task_01_option_groups --out ./out

# Run unit tests
pytest
```

---

## Roadmap (Dec 5 – Dec 20 Finale)

- **Sprint 1 (Dec 5–7) — Golden Skeleton:** Pin `click` 8.5.1 (`cf19179e`) in Docker; verify first Harbor NOP `0.0` & Oracle `1.0`.
- **Sprint 2 (Dec 8–11) — Factory Core:** Build AST scanner, diversity planner, decoupled spec/patch/test generator & 3-retry repair loop.
- **Sprint 3 (Dec 12–15) — Mutation & Proof:** Add AST mutation gate, regression guard, 5-task batch generation & calibration.
- **Sprint 4 (Dec 16–19) — Polish & Demo:** Finalize technical docs, Inspector UI (FastAPI + Next.js), walkthrough video & live rehearsal.
