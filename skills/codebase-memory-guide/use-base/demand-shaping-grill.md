# Built-In Demand-Shaping Protocol (`use-base`)

> **Provenance & License**: Adapted (condensed and rewritten into a read-only form) from the `grilling`, `grill-me`, and `grill-with-docs` skills of the `mattpocock-skills` collection.
> Copyright (c) 2026 Matt Pocock. Licensed under the MIT License; the full notice is in `LICENSE-mattpocock-skills` (same directory) and applies to the adapted portions.
> Stored under `use-base/` (separate from native `references/`) to mark third-party origin.

## When It Runs

This is the only interview mechanism of `codebase-memory-guide`. It is always used directly; no external grill skill is detected, offered, or handed off to.

- **Phase 0 Step 2**: a natural-language prompt fails the 4-dimension quality triage.
- **Actions A1 / A6**: settling target architecture or module boundaries with the user before any edits.

## Contract (Read-Only)

- **Never write files**: do not create or edit `GLOSSARY.md`, `docs/adr/*.md`, or any repository file. Durable glossary/ADR capture is deferred to `Next Steps`.
- **Facts first, decisions to the user**: never ask about facts provable with read-only tools (tech stack, directory layout, `GLOSSARY.md` / `docs/adr/` presence, MCP/index status). Ask only unresolved target, metric, scope, or design decisions.
- **Zero silent assumptions**: do not run `index_repository`, `scan_*.py`, subagents, or print `example/inspection-plan.md` until every failed dimension is settled.
- **Terminology**: when a user term is overloaded or conflicts with an existing `GLOSSARY.md` entry, name the conflict and ask which meaning applies.

## Interview Loop

1. **Diagnose inline** (one short block, no separate packet): the facts already probed (root, stack signals, glossary/ADR presence, MCP/index status) and the 4-dimension result:

   | Dimension | Status | Gap |
   |---|---|---|
   | Target Clarity | PASS / FAIL | `<missing entity or ambiguity>` |
   | Dimension & Coverage | PASS / FAIL | `<missing metrics or defect classes>` |
   | Scenario Determinacy | PASS / FAIL | `<competing interpretations>` |
   | Scope Boundability | PASS / FAIL | `<unbounded or conflicting subtree>` |

2. **Ask the ready frontier**: only questions whose prerequisites are settled, each numbered with concrete options and a recommended answer worded so that replying `y` accepts it:

   ```markdown
   ❓ **Q1** - **<decision title>**: <options covering the missing target, metrics, or scope>

   ➡️ **Recommended**: <choice>
   ```

3. **Recompute the frontier** after each answer; an answer may unlock follow-up questions. Stop when all four dimensions pass.
4. **Re-enter**: summarize the locked target, scenario(s), metrics, and `--scope`, then continue at `SKILL.md` Phase 0 Step 3 (mapping), Step 4 (`validate_scope.py` / `check_preflight.py`), Step 5 (index readiness), and Step 6 (`example/inspection-plan.md` STOP gate). For A1 / A6, continue with the confirmed design in the downstream chain.
