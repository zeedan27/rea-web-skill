# Task Plan — `rea-web-skill` v2 (Cycle 1)

## Phase 0: Initialization
- [x] Inspect `rea-web-skill` repo state (`git status`, `git log -5`) and baseline `scratch/` validators.
- [x] Create S.C.O.P.E. governance files (`AGENTS.md`, `findings.md`, `task_plan.md`, `progress.md`) and `architecture/` law docs (`schemas.md`, `decisions.md`, `maintenance.md`).
- [x] Update `.gitignore` (exclude `.env*`, `.tmp/`, `.worktrees/`, `*.har`, `*.saz`, `cookies.json`, caches) and add `.env.example`.

## Phase 1: Specification
### Subphase 1A: Functional, Stack & Data Specification
- [x] Complete functional discovery and 7-item v2 enhancement scope in `findings.md`.
- [x] Select T1 Production tier, fill 12-Layer Decision Table, vet `storytold/craft-anything@v0.6.1`, and document T1 threat model in `findings.md`.
- [x] Define deterministic contracts in `architecture/schemas.md` (token budgets, `extract-web-blueprint.js` `camelCase` input/output contract, 4-tier epistemics, `CLONE_SPEC.md` v2, `PARITY_CHECKLIST.md` v2, `HANDOFF.md`, `validate_skill.py` output contract).
- [x] Record `ADR-001`, `ADR-002`, and `ADR-003` in `architecture/decisions.md`.
- [x] **Phase 1A Checkpoint**: Verify zero baseline regressions (`check_all_citations.py` and `check_param_truth.py`).

### Subphase 1B: Design & UI Specification
- [x] **Skipped** — `rea-web-skill` is a headless skill and script package with no web app UI.

## Gate 1 Approval (Macro Blueprint — Hard Stop)
- [x] **User confirmation received** (2026-11-27) to lock Subphase 1A contracts (`findings.md`, `architecture/schemas.md`, `architecture/decisions.md`) and proceed to Phase 2.

---

## Phase 2: Connections (Connectivity, Tooling & Secret Hygiene Handshakes)
- [x] Verify Python 3.12+ runtime and stdlib test/compile modules (`unittest`, `python -m py_compile`, `json`, `re`, `pathlib`).
- [x] Verify Node.js runtime (`node --version`, `node --check` capability) and note REA runtime admission compatibility.
- [x] Verify `../rea-readonly` checkout at commit `dbfab4a65db9bba84b5cde652048401fb19c153d` and readable `src/contracts/` tree, plus `../rea-run` compiled runtime & Windows native addon readiness.
- [x] Verify Git repository remote/status, secret hygiene (no `.env`, `.har`, `.saz`, or `cookies.json` tracked or present), and `.agents/` rule frontmatter posture (none required for headless skill repo).
- [x] Verify all required S.C.O.P.E. core skills and global Antigravity `reverse-engineer-web` skill directory exist on disk (including SHA-256 parity check between repo and installed `SKILL.md`), and confirm `rea` MCP server is loaded.
- [x] Record Phase 2 handshake proof in `progress.md`, verify `check_all_citations.py` and `check_param_truth.py` pass with 0 failures, and stop at **Phase 2 Checkpoint**.
- [x] **Phase 2 Checkpoint — User confirmation** (approved 2026-11-27) to advance to Phase 3 (Organization — 3-Layer Build).

---

## Phase 3: Organization (3-Layer Build)
- [x] **Slice 1 — Deterministic Skill Validator (`tools/validate_skill.py` + `tests/test_validate_skill.py`)**: Write failing tests first (token budgets, markdown relative links, REA citations, REA schema truth, hygiene/secrets, JSON CLI contract), verify RED, implement `tools/validate_skill.py`, fix `README.md` license badge link if flagged, verify GREEN.
- [x] **Slice 2 — Read-Only Browser Blueprint Script (`reverse-engineer-web/scripts/extract-web-blueprint.js` + `tests/test_blueprint_script.py`)**: Write failing tests first (Node syntax, security invariants, Visitor Clean-Room default, Deep mode, `rgb`/`rgba` + `oklch` hex normalization, `9999px` pill clamp, `scrollReveal`), verify RED, implement `extract-web-blueprint.js`, verify GREEN.
- [x] **Slice 3 — Core Skill & Clean-Room / Verification References (`SKILL.md`, `authorization-and-clean-room.md`, `reconstruction-and-verification.md`)**: Upgrade `SKILL.md` (`<= 3000.0` est. tokens), add Two-Tier Clean-Room Gate & role separation, 4-tier epistemics, `CLONE_SPEC.md` v2 Section 8, `PARITY_CHECKLIST.md` v2 5-signal/3-viewport rubric, and `HANDOFF.md` template; verify via `tools/validate_skill.py`.
- [x] **Slice 4 — Web, Runtime & Evidence References (`web-reverse-engineering.md`, `runtime-observation.md`, `evidence-workflows.md`)**: Add Windows/macOS module collision guardrails, safe AST cautions, `extract-web-blueprint.js` usage, GraphQL/tRPC & `requestBody` HAR keying, theme pinning, multi-viewport capture, and `HANDOFF.md` checkpoints while keeping `web-reverse-engineering.md <= 6000.0` est. tokens; verify via `tools/validate_skill.py`.
- [x] **Slice 5 — Repo Docs & Attribution (`NOTICE.md`, `reverse-engineer-web/NOTICE.md`, `CHANGES.md`, `README.md`)**: Add `storytold/craft-anything@v0.6.1` dual-license attribution (excluding `docs/brand/`), document v2 upgrade inventory & measured token counts, update `README.md` tree/validation/attribution.
- [x] **Code Review & Phase 3 Verification**: Dispatch read-only code reviewer (`requesting-code-review`), resolve Critical/Important issues, run full fresh verification (`python -m py_compile`, `node --check`, `tools/validate_skill.py`, `unittest`, legacy `scratch/` checks), log proof in `progress.md`, and stop at **Phase 3 Checkpoint**.
- [x] **Phase 3 Checkpoint — User confirmation** (approved 2026-11-27) to advance to Phase 4 (Polish).

---

## Phase 4: Polish
- [x] **Polish Slice 1 — Harden `extract-web-blueprint.js` Edge Cases & Heuristics (`tests/test_blueprint_script.py`, `reverse-engineer-web/scripts/extract-web-blueprint.js`)**: Write failing tests first (`aria-labelledby`, `<label for>`, child `<img alt>`, `<select>`/`<textarea>` `.value` traps, ARIA landmark roles vs `role="button"`, nested `@layer`/`@supports` `@media` rules, multi-corner pill radius clamping, invalid CSS colors), verify RED, implement helpers (`getAccessibleName`, `LANDMARK_ROLES`, `collectMediaRules`), verify GREEN.
- [x] **Polish Slice 2 — Harden `tools/validate_skill.py` & Package Layout Tests (`tests/test_validate_skill.py`, `tools/validate_skill.py`)**: Write failing tests first (`~~~` fences, inline code spans, live `architecture/schemas.md` package layout + `NOTICE.md` parity + `SKILL.md` v2 frontmatter), verify RED, update Markdown link scanner, verify GREEN.
- [x] **Polish Slice 3 — Documentation & Clean-Room Wording Polish (`reverse-engineer-web/references/runtime-observation.md`, `CHANGES.md`)**: Fix trailing sentence fragment in `runtime-observation.md`, label Section 4 in `CHANGES.md` as historical v1 baseline without stale non-`rea-readonly` `:line` numbers, and refresh v2 file sizes.
- [x] **Code Review & Phase 4 Verification**: Dispatch read-only Senior Code Reviewer (`requesting-code-review`), fix Critical/Important issues, run full fresh verification (`python -m py_compile`, `node --check`, `tools/validate_skill.py`, `unittest`, legacy `scratch/` checks, untouched boundary checks), log proof in `progress.md`, and stop at **Phase 4 Checkpoint**.
- [x] **Phase 4 Checkpoint — User confirmation** (approved 2026-11-27) to advance to Phase 5 (Execution — Gate 2 & Sync).

---

## Phase 5: Execution (Gate 2, Commit & Global Skill Sync)
### Production Readiness Gate (Gate 2 — Right-Sized for T1 Headless Skill Package)
- [x] **Local Build, Syntax & Tests**: `python -m py_compile tools/validate_skill.py`, `node --check reverse-engineer-web/scripts/extract-web-blueprint.js`, `python tools/validate_skill.py --json`, `python -m unittest discover -s tests -p "test_*.py" -v`, and legacy `scratch/check_all_citations.py` + `scratch/check_param_truth.py` pass with `0` failures.
- [x] **Secret Hygiene & Ignore Rules**: `.gitignore` excludes `.env*`, `*.har`, `*.saz`, `cookies.json`, `.tmp/`, `.worktrees/`, `*.bak`; `.env.example` committed; `0` secrets or sensitive artifacts in working tree or staged diff.
- [x] **Zero-Dependency & License Integrity**: `extract-web-blueprint.js` and `tools/validate_skill.py` carry zero runtime external dependencies; `NOTICE.md` parity verified; `docs/brand/` excluded.
- [x] **Final Code Review Completed**: Phase 3 (`2bfd5728`) and Phase 4 (`452516de`) read-only reviews passed with `0` Critical and `0` Important open issues.
- [x] **Deploy Rule & Rollback Verified**: Local Conventional Commit (`59c1ca9`) created on clean staged set (no `git push` without approval); backup `.bak` created and `architecture/maintenance.md` finalized with rollback and Deferred-layer revisit triggers.
- [x] **Deferred Layers (N/A per `findings.md`)**: `APIs & Backend`, `Cloud & Compute` (DB migrations/RLS/health probes/cost caps), `Rate Limiting`, `Caching & CDN`, `Load Balancing & Scaling`, and live browser staging smoke test remain Deferred with documented revisit triggers in `architecture/maintenance.md`.

### Execution Steps
- [x] Finalize `architecture/maintenance.md` with Gate 2 validation, 15-file SHA-256 parity check, rollback procedure, and Deferred-layer revisit triggers.
- [x] Run Gate 2 validation suite and secret hygiene audit; confirm `0` failures.
- [x] Commit v2 deliverables locally using Conventional Commits (`59c1ca9`, without `git push`).
- [x] Back up `~/.gemini/config/skills/reverse-engineer-web` to `.bak`, sync `reverse-engineer-web/`, and verify 15-file SHA-256 parity.
- [x] Log Gate 2 proof in `progress.md`, mark Phase 5 complete, re-verify clean repo state, and present final handoff.
