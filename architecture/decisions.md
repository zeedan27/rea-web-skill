# Architecture Decision Records (`rea-web-skill`)

## ADR-001: Keep REA v6.8.0 as Primary Engine and Adapt `craft-anything` Web Methodology
- **Date**: 2026-11-26
- **Status**: Accepted
- **Context**: `storytold/craft-anything@v0.6.1` (`MIT OR Apache-2.0`) solves several web-first reverse-engineering blind spots (design token extraction, 3-width responsive checks, noise masking, interactive state sweeps, GraphQL/tRPC static discovery, Visitor Clean-Room gating, and 4-tier epistemics), while `morluto/rea@dbfab4a` (`v6.8.0`, `MIT`) provides deep semantic JS data-flow (`trace_javascript_semantics`), `compare_static_and_observed_endpoints`, Electron IPC pairing, and `AgentEnv` write-plan synthesis.
- **Decision**: Enhance `reverse-engineer-web` (REA-backed) with Tier 1 + Tier 2 methodologies and a bundled read-only browser blueprint script, rather than replacing REA or mixing unverified dual-engine MCP tool schemas into `SKILL.md`. Keep `craft-anything-cli` noted only as an optional external complement on Windows if the user installs it separately.
- **Consequences**:
  - Preserves 100% compatibility with existing REA MCP/CLI installations and automated citation/schema-truth verification against `rea-readonly`.
  - Respects `storytold/craft-anything` trademarks (`docs/brand/` excluded) and dual-license attribution (`NOTICE.md`).

## ADR-002: Bundle Zero-Dependency Read-Only `scripts/extract-web-blueprint.js` with `camelCase` Schema
- **Date**: 2026-11-26
- **Status**: Accepted
- **Context**: REA's `inspect_web_page` passes `computedStyleWhitelist: []`, omitting CSS variables, computed tokens, breakpoints, and per-width block geometry. Embedding a full JS snippet inside `references/web-reverse-engineering.md` would breach its `<= 6,000` est. token ceiling. Meanwhile, `scratch/check_param_truth.py` flags any bare lowercase underscore token in `.md` files that is absent from `rea-readonly` TypeScript schemas.
- **Decision**: Ship a standalone, zero-dependency ES2022 script at `reverse-engineer-web/scripts/extract-web-blueprint.js` using `camelCase` options and JSON output keys, tagged explicitly with `provenance: "observed (browser-script, non-REA)"`.
- **Consequences**:
  - Zero token-budget penalty in `SKILL.md` and `references/*.md`.
  - Prevents agents from confusing browser-script measurements with cryptographic REA `ev_<64hex>` Evidence.
  - Passes `node --check` syntax validation and `check_param_truth.py` cleanly.

## ADR-003: Two-Tier Clean-Room Gate (`Visitor Clean-Room` vs. `Deep Mode`) and 5-Signal Verification Rubric
- **Date**: 2026-11-26
- **Status**: Accepted
- **Context**: Third-party competitive/reference sites require stricter isolation than owned or open-source software, and single-viewport pixel diffs miss horizontal mobile overflow, broken dynamic menus, missing copy, console/asset errors, and accessibility regressions.
- **Decision**: Codify two explicit operating modes (`Visitor Clean-Room` default for third-party reference targets vs. `Deep Mode` for owned/open-source/written-consent targets) plus subagent isolation (`research` observer/spec-writer never writes app code; builder never fetches/reads original files in Visitor mode), and adopt a 5-signal verification rubric across `1440px`, `768px`, and `390px` with an explicit stop-retrying rule for non-code-refinable failures.
- **Consequences**:
  - Clear legal/ethical posture aligned with both S.C.O.P.E. Reconnaissance (`references/recon.md`) and `craft-anything` clean-room hygiene.
  - Higher parity fidelity without infinite agent retry loops.
