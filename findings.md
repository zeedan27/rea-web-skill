# Findings & Architectural Decisions (`rea-web-skill` v2)

## 1. Functional Discovery Summary (Subphase 1A)
- **North Star Goal**: Upgrade `reverse-engineer-web` (`rea-web-skill`) from v1 to v2 by incorporating high-value Tier 1 + Tier 2 web reverse-engineering, clean-room, design-token capture, static API extraction, and multi-signal verification patterns from `storytold/craft-anything@v0.6.1` while keeping `morluto/rea@dbfab4a` as the primary MCP/CLI engine and enforcing strict token budgets and zero citation/schema drift.
- **Surface Classification**: Headless skill & script package (Markdown skill files, one read-only browser ES2022 helper script, and Python stdlib validation/tests). No web application UI -> **Subphase 1B skipped**.
- **Scope Included (Tier 1 + Tier 2 Enhancements)**:
  1. Bundle read-only `reverse-engineer-web/scripts/extract-web-blueprint.js` (scroll-reveal, theme-pinning note, frequency-ranked design tokens with `rgb/rgba` + `oklch` canvas normalization and pill clamping, `:root` CSS vars, `@media` breakpoints, per-width block geometry, `signInPage`, `a11y` floor counts, stripped URLs, zero secret/value/storage reads).
  2. Two-tier Clean-Room Gate (`Visitor Clean-Room` vs. `Deep Mode`) plus two-agent role separation (`research` spec-writer vs. isolated builder).
  3. 5-Signal Verification Rubric across 3 viewports (`1440px`, `768px`, `390px`), 3-frame dynamic noise masking, interactive UI state sweeps (desktop + mobile), and non-refinable failure stop rule.
  4. `CLONE_SPEC.md` Section 8 (`Non-Portable Features & Asset Ledger`) + saved-profile authentication caveat.
  5. GraphQL & tRPC static discovery patterns + `requestBody` HAR keying note for GraphQL replay disambiguation.
  6. 4-tier epistemics (`observed` / `derived` / `inferred` / `unknown` + `observed (browser-script)`) and Predict-Then-Verify `HANDOFF.md` template.
  7. Windows/macOS case-insensitive module collision guardrails (`<stem>.<sha8>.<ext>`) and safe AST unminification cautions.
  8. Deterministic Python validation suite (`tools/validate_skill.py` + `tests/`) promoted from ad-hoc `scratch/` scripts.
- **Behavioral "Do Not" Rules**:
  - Never modify `../rea-readonly`.
  - Never exceed token ceilings (`SKILL.md <= 3000` est. tokens; authored references `<= 6000` est. tokens).
  - Never invent REA tool names, parameters, or `rea-readonly` line numbers.
  - Never treat `extract-web-blueprint.js` output as cryptographic REA `ev_<64hex>` Evidence.
  - Never copy `storytold/craft-anything` brand assets (`docs/brand/`), proprietary target assets, or GPL/LGPL/AGPL code.

## 2. Tier & Stack Options Evaluated
| Option | Summary | Tradeoff | Decision |
|---|---|---|---|
| **T0 Docs-Only** | Edit Markdown only without bundled JS helper or automated test suite | Zero code maintenance, but violates token budget (`BLUEPRINT_JS` inline) and lacks automated regression checks | Rejected |
| **T1 Production (Selected)** | Enhance `SKILL.md` + references, bundle `scripts/extract-web-blueprint.js`, promote validator to `tools/validate_skill.py` + `tests/` | Keeps `SKILL.md <= 3000` tokens, gives deterministic JS/Python checks (`node --check`, `unittest`), zero runtime npm/pip deps | **Selected** |
| **Dual-Engine Companion** | Build separate `craft-anything-web` skill alongside `reverse-engineer-web` | Doubles skill count and maintenance while `craft-anything-cli` is not yet installed locally | Deferred (Revisit Trigger: user installs `craft-anything-cli` locally) |

## 3. 12-Layer Decision Table
| Layer | Status | Selected Tech | Rationale | Revisit Trigger |
|---|---|---|---|---|
| 1 Frontend | Lite | Browser ES2022 (`scripts/extract-web-blueprint.js`) | No app UI; read-only script runs inside user-approved browser/CDP/Playwright context | Revisit if building a standalone web viewer UI |
| 2 APIs & Backend | Deferred | N/A (local skill & CLI scripts only) | Skill documents REA & GraphQL/tRPC/HAR contracts; no server endpoints hosted here | Revisit if exposing a local HTTP daemon or MCP wrapper |
| 3 Database & Storage | Lite | Local Markdown & JSON artifacts (`CLONE_SPEC.md`, `HANDOFF.md`, `architecture/`) | Project state and skill specs live in Git-tracked files | Revisit if persisting multi-run telemetry DB |
| 4 Auth & Permissions | Lite | Skill authorization gate (`Visitor Clean-Room` vs. `Deep Mode`) | Gates active probing/secrets in skill rules; no user login system | Revisit if adding authenticated remote tooling |
| 5 Hosting & Deployment | Lite | Git repo + local Antigravity global skill sync (`~/.gemini/config/skills/`) | Distributed via Git and local copy | Revisit if publishing to npm or Agent Marketplace |
| 6 Cloud & Compute | Deferred | Local Windows/Linux/macOS execution | Runs entirely on developer workstation | Revisit if adding remote sandbox runners |
| 7 CI/CD & Version Control | Required | Git + Python `unittest` (`tools/validate_skill.py`, `tests/`) + `node --check` | Prevents token-budget, citation, link, and schema-truth regressions | N/A (Active) |
| 8 Security & RLS | Required | Secret hygiene (`.gitignore`, `.env.example`), read-only script boundaries, prompt-injection data-not-instructions gate | Protects HAR/cookie/auth tokens and prevents target script injection | N/A (Active) |
| 9 Rate Limiting | Deferred | N/A (no public API or network service) | Validation runs locally; no network endpoints | Revisit if exposing HTTP API or automated crawler |
| 10 Caching & CDN | Deferred | N/A (static local files only) | No web hosting or CDN layer | Revisit if hosting docs or WASM viewer |
| 11 Load Balancing & Scaling | Deferred | N/A (single-user local CLI & skill files) | Single workstation workload | Revisit if running multi-tenant hosted service |
| 12 Error Tracking & Logs | Lite | Structured CLI validator output + `progress.md` | Deterministic exit codes and file:line failure messages | Revisit if deploying remote telemetry |

## 4. Active Skills & MCP Inventory
- **Core & Lifecycle Skills (6)**: `scope`, `verification-before-completion`, `systematic-debugging`, `test-driven-development`, `requesting-code-review`, `agy-customizations`.
- **Target Skill (1)**: `reverse-engineer-web` (7 skills total — within `<= 10` core / `<= 14` total budget).
- **MCP Servers**: `rea` (when connected for live/static target inspection; not required for skill file authoring/validation).

## 5. Vetting Checklist Record (`storytold/craft-anything@v0.6.1`)
1. **Provenance**: Open-source repository `github.com/storytold/craft-anything` (v0.6.1, active maintenance, ~43.9k stars).
2. **Code Audit**: Inspected `crates/engine/src/tools/website_tools.rs`, `crates/engine/src/clean_room.rs`, `crates/js/src/recover.rs`, `crates/js/src/facts/api.rs`, `crates/ai/src/rebuild/kinds/website.rs`, `crates/ai/src/rebuild/kinds/carry_over.rs`, `crates/ai/src/rebuild/kinds/a11y_floor.rs`, `crates/ai/src/rebuild/self_check.rs`, `crates/setup/src/skill.md`. Safe, pure-Rust, no arbitrary telemetry or exfiltration; `BLUEPRINT_JS`/`LAYOUT_JS`/`REVEAL_JS` are strictly read-only.
3. **Execution Purity**: No runtime remote instruction fetching; our adapted JS helper is bundled locally and statically syntax-checked.
4. **Pinning**: Upstream reference pinned to `storytold/craft-anything@v0.6.1` (`Cargo.toml` version `0.6.1`) and `morluto/rea@dbfab4a` (`v6.8.0`).
5. **License & Size**: Dual-licensed `MIT OR Apache-2.0`; compatible with `rea-web-skill`'s `MIT` license. `docs/brand/` trademarks explicitly excluded per `docs/brand/LICENSE-brand.txt`.
6. **Package Reality Check**: Verified live repository tree, `Cargo.toml`, `NOTICE`, and source files via GitHub API/raw fetch.
7. **Documentation**: Recorded in `architecture/decisions.md` (`ADR-001` through `ADR-003`) and `NOTICE.md`.
8. **User Consent**: User explicitly requested `/scope proceed with the recommended options`.

## 6. Threat Model (T1)
| Threat | Vector | Mitigation |
|---|---|---|
| **Prompt Injection via Target** | Malicious instructions in HTML comments, JS strings, HAR bodies, or WebMCP tool descriptions | `SKILL.md` rule treats all target content as untrusted data; `extract-web-blueprint.js` extracts bounded structural fields only and never `eval`s target strings |
| **Credential / PII Leakage** | Capturing form input values, cookies, `localStorage`, or auth query params (`?token=...`) | `extract-web-blueprint.js` never reads `.value`, `document.cookie`, or Web Storage, and strips `?`/`#` from all URLs; `.gitignore` excludes `*.har`, `*.saz`, `cookies.json`, `.env*` |
| **Clean-Room Contamination** | Copying proprietary HTML/CSS/JS/assets into clean-room rebuild | Two-tier gate (`Visitor Clean-Room` forbids reading markup/CSS/JS; two-agent observer vs. builder separation; `Placeholder Asset Ledger`) |
| **Windows NTFS Module Overwrite** | Case-insensitive path collisions when unpacking bundles (`Button.js` vs `button.js`) | Documented `<stem>.<sha8>.<ext>` deduplication and directory-vs-file prefix collision guard |
| **Skill Drift & Budget Truncation** | `SKILL.md > 3000` tokens or stale REA tool/line citations | Automated `tools/validate_skill.py` enforcing token ceilings, internal links, REA citations, and schema truth |
