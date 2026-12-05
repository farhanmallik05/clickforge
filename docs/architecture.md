# ClickForge Architecture

## 1. Overview

ClickForge is a three-layer automated Harbor v0.25.x task factory built for the Innodata AI Hackathon (Track 1: Coding Task Factory), targeting `pallets/click` `8.5.1` (`cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`).

```
+-------------------------------------------------------------------+
| 1. Host Orchestrator (Python 3.12+ & LangGraph)                   |
|    - Git & AST Scanner    - Harbor Package Builder                |
|    - SQLite Run Ledger    - Optional FastAPI + Next.js Inspector  |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
| 2. LLM Agent Layer (Host Env-Var Keys Only)                       |
|    - Feature Planner      - Spec Writer (zero-leakage)            |
|    - Isolated Patch/Test  - Auto-Repair Agent (max 3 retries)     |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
| 3. Harbor Docker Gate (Harbor v0.25.x Sandbox)                    |
|    - python:3.12-slim + editable Click                            |
|    - G1 NOP 0.0 | G2 Oracle 1.0 | G3 Mutants | G4 Regress | G5 x3 |
+-------------------------------------------------------------------+
```

## 2. Security & Isolation Guarantees

1. **Host-Only Secrets:** LLM API keys (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, etc.) remain strictly in host environment variables and are never mounted or baked into Harbor Docker containers.
2. **Spec-First Decoupling:** `instruction.md` is authored from AST public signatures and behaviour requirements before any solution diff exists. An automated hidden-symbol auditor rejects test references to private helpers (`_...`) not defined in the public spec.
3. **Bounded Execution:** Each task has a hard cap of `3` repair iterations driven solely by real Harbor Docker `stderr` or surviving AST mutant reports.

## 3. Harbor v0.25.x Output Layout

Each generated task produces a self-contained Harbor task folder:

```text
out/task_01_option_groups/
├── task.toml
├── instruction.md
├── environment/
│   └── Dockerfile
├── solution/
│   ├── solve.sh
│   └── gold.patch
├── tests/
│   ├── test.sh
│   └── test_outputs.py
└── validation/
    ├── pass_to_pass.json
    ├── fail_to_pass.json
    ├── harbor_nop.log
    ├── harbor_oracle.log
    ├── mutation_report.json
    └── reward_summary.json
```

## 4. Verification Gates

- **G1 · NOP 0.0:** Untouched `click` 8.5.1 passes all `pass_to_pass` tests and fails `fail_to_pass` tests (`reward = 0.0`).
- **G2 · Oracle 1.0:** Applying `solution/solve.sh` passes 100% of `fail_to_pass` and `pass_to_pass` tests (`reward = 1.0`).
- **G3 · Mutants Die:** AST mutations injected into the patched code must be caught by the generated test suite (`80%` floor, `100%` target).
- **G4 · Regress Guard:** Generated tests achieve `70%+` shared-line coverage on changed hunks without regressing the `2,410` baseline tests.
- **G5 · Stable x3:** Three consecutive identical container runs complete with `0` flaky tests.
