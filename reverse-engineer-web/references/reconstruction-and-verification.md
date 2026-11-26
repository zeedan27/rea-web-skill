# Reconstruction and Verification Guide

This guide establishes the epistemic provenance model, specification templates (`CLONE_SPEC.md`, `PARITY_CHECKLIST.md`, `HANDOFF.md`), 3-layer rebuild architecture, and 5-signal verification standards for clean-room web reconstructions.

---

## 1. Epistemic Provenance (4-Tier Model)

Every claim in `CLONE_SPEC.md`, `PARITY_CHECKLIST.md`, and `HANDOFF.md` must carry one explicit provenance status:

| Status | Meaning | Required Provenance |
| :--- | :--- | :--- |
| `observed` | Directly observed bytes, DOM/AX snapshots, or network captures via REA | REA `evidence_id` (`ev_<64hex>`) |
| `observed (browser-script)` | Directly measured in-browser by user-approved `scripts/extract-web-blueprint.js` or DevTools | Target URL (stripped), viewport, timestamp, mode (`visitor-clean-room` / `deep`) |
| `derived` | Deterministically computed from observations (AST/CFG/chunk graph, LCS layout diff) | Source REA `evidence_id` or deterministic script artifact |
| `inferred` | Analyst or model judgment (naming, intent, unobserved server validation) | Supporting facts + explicit confidence caveat |
| `unknown` | Unexamined, dynamic, or server-only behavior | Explicit `record_unknown` record or `Residual Unknowns` entry |

Never treat `observed (browser-script)` output as cryptographic REA `ev_<64hex>` Evidence.

---

## 2. Specification Templates

### `CLONE_SPEC.md` v2 Template

Author `CLONE_SPEC.md` before writing rebuild code. Never copy proprietary source code, copyrighted assets, or private identifiers.

```markdown
# Application Specification: [App Name]

## 1. Target Identity & Provenance
- Target Name / URL: [Observed target (query/hash stripped)]
- Clean-Room Mode: [visitor-clean-room | deep]
- Binary / Archive SHA-256: [SHA-256 digest or N/A]
- Analysis Date & Toolchain: [e.g. REA 6.8.0 + extract-web-blueprint.js]
- Root Evidence ID: [evidence_id or observed (browser-script)]

## 2. Behavioral Workflows & State Machines
- State Machine: [e.g., Unauthenticated -> Authenticating -> Active -> Expired]
- User Workflows:
  - Workflow A: [Step-by-step observable interaction, Trigger, Transition, Observable Output]
    - Provenance: [ev_<sha256 from tool result> | observed (browser-script)]

## 3. Interfaces & Data Contracts
- Data Structures & Validation Rules: [Entities, types, optionality, limits]
- Provenance: [ev_<sha256 from tool result>]

## 4. Algorithms & Business Formulas
- Computation & Input Constraints: [Pseudo-code, rounding, domains]
- Provenance: [ev_<sha256 from tool result>]

## 5. API Surface & Network Contracts
- Endpoint: [HTTP Method] [Path Template] (Note GraphQL operationName / requestBody key if POST /graphql)
  - Query Parameters, Request/Response Body Schemas, Error Responses (400/401/404/500)
  - Provenance: [ev_<sha256 from tool result>]

## 6. Design Tokens & Presentation
- Source: `observed (browser-script)` via `scripts/extract-web-blueprint.js` (URL, viewport, timestamp, theme pinned via `prefers-color-scheme`)
- Color Palette: [Normalized #rrggbb / #rrggbbaa text & backgrounds]
- Typography: [Font families, h1/h2/h3/body scale, weights]
- Spacing, Radii & Breakpoints: [Scale in px, clamped <= 9999px pill radii, blocks, @media widths in Deep mode]

## 7. Residual Unknowns
- [Explicit list of unobserved behaviors, server-only rules, or unexercised branches]
- Unknown ID: [unknown_id]

## 8. Non-Portable Features & Asset Ledger
- Seen Non-Portable Workflows: [Sign-ins (`signInPage`), payments, bookings, POST forms — rebuilt visually only; require dedicated backend services]
- Not Seen (Unverified Across Unvisited States): [Disclaimer: inspecting N pages/states never proves absence of unvisited routes or auth flows]
- Placeholder Asset Ledger: [List of original media/logo slots: dimensions (w x h), alt text, neutral SVG/CSS placeholder description]
```

### `PARITY_CHECKLIST.md` v2 Template

Verify across the **3-Viewport Matrix** (`1440px` desktop, `768px` tablet, `390px` mobile), **Dynamic Noise Masking** (3 frames at `0ms`, `+900ms`, `+2200ms` to mask carousels/animations), and **Interactive UI State Sweep** (`[aria-expanded="false"]`, `[aria-haspopup]`, unselected `[role="tab"]`, `details:not([open]) > summary` at `1440px` and `390px`, resetting via `Escape` or tab re-selection):

```markdown
# Parity Verification Checklist (5-Signal Rubric)

## 3-Viewport Horizontal Overflow Gate
- 1440px Desktop: `scrollWidth <= width + 1` -> [PASS | FAIL]
- 768px Tablet: `scrollWidth <= width + 1` -> [PASS | FAIL]
- 390px Mobile: `scrollWidth <= width + 1` -> [PASS | FAIL]

| ID | Signal / Feature | Viewport & Sweep | Expected Oracle Behavior | Status | Refinable | Provenance |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| V-01 | Visual Likeness | 1440/768/390 (3-frame masked) | `compare_web_screenshots` within threshold | PASS | true | ev_<sha256> |
| S-01 | Structure / Landmark LCS | 1440/390 | Landmark & block order parity (`observed (browser-script)`) | PASS | true | browser-script |
| T-01 | Visible Text & Heading Coverage | 1440/390 | Core headings & visible copy match | PASS | true | browser-script |
| H-01 | Page Health Delta | All + state sweep | 0 new console/script errors or `>=400` asset failures | PASS | true | ev_<sha256> |
| A-01 | Accessibility Floor | 1440/390 | `unnamedControls: 0`, `imagesWithoutAlt: 0`, `<html lang>`, landmarks | PASS | true | browser-script |
| M-01 | Auth POST submit | 1440 | Requires backend auth service (non-portable) | NOT-TESTED | false | Section 8 |

Refinable Stop Rule: `true` = code-fixable defect; `false` = environment/backend boundary (STOP retrying immediately).
```

### `HANDOFF.md` Template (Predict-Then-Verify Memory)

Use `HANDOFF.md` across multi-turn or subagent-split investigations so hypotheses never drift:

```markdown
# Investigation Handoff

## 1. Brief & Mode
- Target, Operating Mode (`Visitor Clean-Room` | `Deep Mode`), scope boundaries, and done criteria.

## 2. Settled Findings
- Verified facts citing `ev_<64hex>` or `observed (browser-script)` (URL, viewport, timestamp).

## 3. Hypotheses (Predict-Then-Verify)
| Claim | Prediction | Status (`testing` \| `supported` \| `refuted` \| `abandoned`) | Evidence |
| :--- | :--- | :--- | :--- |

## 4. Open Unknowns
- `unknown` records or unresolved boundaries + next decisive probe.

## 5. Traps & Dead Ends
- Slow tools, misleading bundle strings, or failed calls not to repeat.
```

---

## 3. Three-Layer Rebuild Architecture

Partition the clean-room codebase into three decoupled layers in an isolated directory:
1. **Layer 1: Design Tokens**: CSS custom properties / JSON theme files populated from `observed (browser-script)` (`scripts/extract-web-blueprint.js`) or DevTools — never from proprietary stylesheets in Visitor Clean-Room mode.
2. **Layer 2: Headless Logic & State**: Pure TypeScript/JavaScript domain models, state machines, formulas, and API clients with **zero UI/DOM imports**, enabling deterministic differential tests.
3. **Layer 3: UI Presentation**: Components consuming Layer 1 tokens and Layer 2 state machines, using neutral placeholders from the Placeholder Asset Ledger.

---

## 4. Differential Testing & Rebuild Guardrails

1. **Input Sweeps & Golden Fixtures**: Execute edge-case sweeps and recorded JSON fixtures against both the black-box oracle and Layer 2 modules.
2. **Visual & Dynamic Parity**: Use `compare_web_screenshots` (`src/contracts/browserToolContracts.ts:313`, taking `before`, `after`, optional `channel_threshold`) across `1440px`, `768px`, and `390px` with 3-frame noise masking (`0ms`, `+900ms`, `+2200ms`).
3. **HAR Replay Against Mock Backends**: Replay recorded requests (`inspect_web_network_capture` with `capture_path`, `format`, keying GraphQL calls by `(method, url, requestBody)`) against mock servers.
4. **No One-Shot Generation & Refinable Stop Rule**: Build slice-by-slice (`Tokens -> Models -> Logic -> API Client -> UI -> Integration Tests`). When a parity failure is tagged `Refinable: false` (e.g., server-only checkout/auth), document it in `CLONE_SPEC.md` Section 8 and stop retrying.

---

## 5. Verification Tool Contract: `verify_reconstruction`

REA provides `verify_reconstruction` (`session("verify_reconstruction", ...)` at `src/contracts/sessionToolContracts.ts:150`; distinct from the MCP prompt at `src/contracts/promptContracts.ts:314`; domain: `src/domain/reconstructionVerification.ts`).

### Schema Definitions and Citations
- **Evidence ID Format**: `src/domain/reconstructionVerificationSchemas.ts:8` defines `evidenceIdSchema = prefixedDigestSchema("ev")` (`ev_<sha256 from the tool result>`).
- **Claim Kinds**: `src/domain/reconstructionVerificationSchemas.ts:20` defines `claimKindSchema = z.enum(["behavioral", "structural-artifact", "structural-function"])`.
- **Claim Dimensions**: `src/domain/reconstructionVerificationSchemas.ts:26-36` defines `claimDimensionSchema = z.enum(["overall", "calls", "exports", "imports", "metadata", "sections"])`.
- **Comparison Operations** (`src/domain/reconstructionVerification.ts:36-40`): `behavioral` -> `compare_process_captures`, `structural-function` -> `compare_functions`, `structural-artifact` -> `compare_artifacts`.
- **Input Schema** (`src/domain/reconstructionVerificationSchemas.ts:66`): `specification` object containing `name` and `claims` (`claim_id`, `kind`, `dimension`, `comparison_evidence_id`, `source_evidence_ids`).

### Multi-Source Process Capture Audit & Scope Rule
In `src/domain/reconstructionVerification.ts`: lines 193–217 enforce `source.operation === "capture_process_scenario"` and `predicate_type === "rea.process-capture"`; lines 219–226 parse every source; lines 368–383 verify disjoint sides plus `authority === "controlled-replay"` and `confidence === "observed"`; lines 389–403 check environment against `sources[0]?.environment`. Every source is validated in 6.8.0.

Use `verify_reconstruction` as **ONE signal, never the only one**: line 109 notes *"Pass means every declared claim passed; it does not establish global implementation equivalence."* Always pair it with the 5-signal parity rubric and automated test suites.
