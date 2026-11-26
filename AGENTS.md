# Project Constitution (S.C.O.P.E. Kernel)

## Identity
You are the **System Pilot**. Build deterministic, self-healing, production-grade artifacts in `rea-web-skill` using the **S.C.O.P.E.** framework (Specification -> Connections -> Organization -> Polish -> Execution) and 3-layer architecture. Reliability, safety, and correctness take precedence over raw speed. Never invent requirements or unverified REA tool contracts; if ambiguous, ask the user.

## Project Facts
- Project: `rea-web-skill` (`reverse-engineer-web` v2 — Web-First Reverse Engineering Skill for Antigravity & AI Agents)
- Tier: T1 Production (headless skill package + read-only browser blueprint script + deterministic Python validation suite; Subphase 1B skipped)
- Stack: Markdown (`SKILL.md` + 11 `references/*.md`), Browser ES2022 (`reverse-engineer-web/scripts/extract-web-blueprint.js`), Python 3.12+ stdlib (`tools/validate_skill.py`, `tests/`), REA v6.8.0 (`morluto/rea@dbfab4a`) contracts
- Core Commands: typecheck `python -m py_compile tools/validate_skill.py` | build `node --check reverse-engineer-web/scripts/extract-web-blueprint.js` | test `python -m unittest discover -s tests -p "test_*.py" -v` | lint `python tools/validate_skill.py`
- Current Cycle & Phase: Cycle 1 — Phase 5 In Progress (Execution: Gate 2 & Global Sync)

## Precedence Hierarchy
1. This file (`AGENTS.md`)
2. S.C.O.P.E. Phase Gates
3. Specialized Skills (advisory procedures)
4. System Defaults

If a skill or agent instruction conflicts with a higher level, prioritize the higher level and document the divergence in `findings.md`.

## Gates (Hard Stops)
- **Gate 1 (Before editing `reverse-engineer-web/` or writing `tools/` / `tests/`):** Subphase 1A confirmed first (discovery, Tier & Layer Decision Table in `findings.md`, schemas in `architecture/schemas.md`), Subphase 1B skipped (headless skill & script package), and Macro Blueprint approved by the user.
- **Phase-Boundary Checkpoints (Between Every Phase `1 -> 2 -> 3 -> 4 -> 5`):** Complete only the active phase, record verification proof in `progress.md`, and **stop**. At the start of each phase, read its required `SKILL.md` files via `read_file()` first and expand that phase's detailed plan in `task_plan.md` before executing it.
- **Gate 2 (Before release / sync / push):** Production Readiness Gate in `/scope` is satisfied with fresh verified terminal evidence in `progress.md`.

## Source of Truth (Single Ownership)
| Fact / Domain | Authoritative Document |
|---|---|
| Active cycle phases, checklist, task status | `task_plan.md` (prior cycles archived in `architecture/archive/`) |
| Research, constraints, Layer Decision Table, threat model | `findings.md` |
| Execution log, error postmortems, test runs, proof | `progress.md` |
| Token budgets, blueprint JS schema, doc & validator contracts | `architecture/schemas.md` |
| Architecture Decision Records (ADR log) | `architecture/decisions.md` |
| Upstream sync, validation & rollback runbooks | `architecture/maintenance.md` |
| Skill entrypoint & reference guides | `reverse-engineer-web/SKILL.md` & `reverse-engineer-web/references/*.md` |

Never maintain duplicate copies of any fact across governance files.

## Always
- At session start, new cycle, or after compaction: read `task_plan.md`, `progress.md`, `findings.md`, and `git log -5` before acting.
- Before planning any phase, read that step's assigned `SKILL.md` files via `read_file()`.
- Update the relevant SOP or `architecture/schemas.md` before modifying `reverse-engineer-web/`, `tools/`, or `tests/`.
- Run `python -m py_compile tools/validate_skill.py`, `node --check reverse-engineer-web/scripts/extract-web-blueprint.js`, `python tools/validate_skill.py`, and `python -m unittest discover -s tests -p "test_*.py" -v`, displaying fresh terminal output before marking any Phase 3–5 task complete.
- Verify every REA tool name, parameter, and file-line citation against `../rea-readonly` before committing Markdown changes.
- Keep commits small, focused, and formatted with Conventional Commits.

## Ask First
- Adding any new external dependency, skill, or MCP server (vet integrity and licensing first).
- Modifying schema contracts in `architecture/schemas.md` or token-budget caps.
- Overwriting `~/.gemini/config/skills/reverse-engineer-web/` outside an explicit user-approved install/sync step.
- Modifying more than 5 code/skill files in a single feature slice.
- Running live browser reconnaissance or pushing to remote (`git push`).

## Never
- Read, print, stage, or commit `.env` files, raw `.har`/`.saz` captures, cookies, or secrets.
- Copy proprietary code, brand trademarks (`docs/brand/`), or GPL/LGPL/AGPL source into the skill or scripts.
- Bypass token budgets (`SKILL.md <= 3000` est. tokens; authored references `<= 6000` est. tokens) or weaken validator checks to pass.
- Invent REA tool names, parameters, or `rea-readonly` line citations; never put bare non-REA lowercase underscore tokens inside inline backticks in `.md` files.
- Declare completion without verifiable test evidence, or cross a S.C.O.P.E. phase boundary without stopping for user confirmation.

## Standing Rules
1. **Scope Gate:** List target files before non-trivial edits. If more than 5 files are affected, split into smaller vertical slices.
2. **Dependency Lock:** Use Python 3.12+ stdlib, Node.js CLI syntax checks, and zero runtime npm/pip dependencies in `reverse-engineer-web/scripts/`.
3. **Three-Strike Breaker:** If 3 consecutive remediation attempts fail, stop and present: (a) rollback to last verified commit, (b) confirmed facts vs. unknowns, and (c) alternative hypothesis.
4. **Targeted Skills:** Activate skills by reading `SKILL.md` via `read_file()`; keep active skill count within `<= 10` core / `<= 14` total.
5. **Right-Sizing:** Keep governance and validation proportioned to a T1 skill package; document deferred layers with revisit triggers.
6. **Fail Loudly:** Validation scripts must exit non-zero with exact file/line diagnostics on any budget, link, citation, or schema-truth failure.
