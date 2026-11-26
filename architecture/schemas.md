# Schemas and Contracts (`rea-web-skill` v2)

All file structures, token budgets, JavaScript blueprint payloads, reconstruction document templates, and validation CLI outputs in `rea-web-skill` conform to the deterministic contracts below.

---

## 1. Skill Package & Token Budget Contract

### Required Package Layout
```text
reverse-engineer-web/
├── SKILL.md
├── LICENSE
├── NOTICE.md
├── scripts/
│   └── extract-web-blueprint.js
└── references/
    ├── android-applications.md
    ├── authorization-and-clean-room.md
    ├── connection-and-recovery.md
    ├── environments.md
    ├── evidence-workflows.md
    ├── javascript-applications.md
    ├── native-and-artifacts.md
    ├── reconstruction-and-verification.md
    ├── routing-native-and-artifacts.md
    ├── runtime-observation.md
    └── web-reverse-engineering.md
```

### Token Budget Formula & Hard Ceilings
- Formula: `estTokens = max(len(utf8Bytes), len(unicodeChars)) / 4.0`
- `reverse-engineer-web/SKILL.md`: `<= 3000.0` est. tokens.
- Authored reference guides (`authorization-and-clean-room.md`, `reconstruction-and-verification.md`, `web-reverse-engineering.md`): `<= 6000.0` est. tokens each.
- Auxiliary executable helper (`scripts/extract-web-blueprint.js`): zero SKILL/reference token footprint; loaded on demand when extracting design tokens or layout geometry.

### Frontmatter Contract (`SKILL.md`)
- `name`: `"reverse-engineer-web"`
- `description`: Third-person trigger description covering authorized web/JS/HAR/Electron reverse engineering, Visitor Clean-Room vs. Deep mode, and spec-and-verify rebuilds.
- `metadata.version`: `"2"`
- `metadata.derived-from`: `"morluto/rea@dbfab4a (MIT); adapted patterns from storytold/craft-anything@v0.6.1 (MIT OR Apache-2.0)"`

---

## 2. Browser Blueprint Script Contract (`reverse-engineer-web/scripts/extract-web-blueprint.js`)

Pure read-only browser ES2022 script (zero external dependencies, zero network requests, zero DOM mutations except optional scroll-to-reveal reset when `scrollReveal: true` and flipping `img[loading="lazy"]` to `"eager"`). Exposes `globalThis.__reaExtractWebBlueprint(options)` and supports direct IIFE invocation in DevTools Console, Playwright `page.evaluate()`, or user-approved CDP `Runtime.evaluate`.

### Input Contract (`BlueprintOptions`)
```typescript
export interface BlueprintOptions {
  visitorOnly?: boolean;  // default: true (Visitor Clean-Room mode strips markup IDs/classes/URLs/CSS vars)
  scrollReveal?: boolean; // default: false (scrolls viewport to trigger lazy sections/images, then resets to 0,0)
  maxElements?: number;   // default: 12000 (upper bound for style tally walk)
  maxOutline?: number;    // default: 900 (upper bound for semantic outline nodes)
}
```

### Output Contract (`WebBlueprint`)
```typescript
export interface WebBlueprint {
  schemaVersion: 1;
  mode: "visitor-clean-room" | "deep";
  provenance: "observed (browser-script, non-REA)";
  url: string;            // stripped of ?query and #hash
  title: string;
  lang: string;
  signInPage: boolean;    // true when input[type="password"] is present
  viewport: { w: number; h: number };
  page: {
    w: number;
    h: number;
    overflowsHorizontally: boolean; // scrollWidth > innerWidth + 1
  };
  design: {
    fonts: Array<{ value: string; count: number }>;
    fontSizes: Array<{ value: string; count: number }>;
    fontWeights: Array<{ value: string; count: number }>;
    textColors: Array<{ value: string; count: number }>;   // normalized #rrggbb or #rrggbbaa
    backgrounds: Array<{ value: string; count: number }>;  // normalized #rrggbb or #rrggbbaa
    radii: Array<{ value: string; count: number }>;        // values > 9999px clamped to "9999px"
    shadows: Array<{ value: string; count: number }>;
    spacing: Array<{ value: string; count: number }>;
    maxWidths: Array<{ value: string; count: number }>;
    cssVariables?: Record<string, string>;                 // omitted when visitorOnly === true
    fontFaces?: Array<{ family: string; weight: string; style: string; status: string }>; // omitted when visitorOnly === true
  };
  breakpoints?: Array<{ query: string; px: number; count: number }>; // omitted when visitorOnly === true
  unreadableStylesheets?: number;                                    // omitted when visitorOnly === true
  layout: {
    width: number;
    pageWidth: number;
    pageHeight: number;
    overflowsHorizontally: boolean;
    typography: { h1: number; h2: number; h3: number; body: number };
    blocks: Array<{
      tag: string;
      heading?: string;
      y: number;
      w: number;
      h: number;
      pad: [number, number, number, number];
      gap?: number;
      perRow: number;
      column?: { maxW: number; x: number; w: number; pad: [number, number] };
      background?: string;
    }>;
  };
  a11y: {
    lang: string;
    landmarks: Record<string, number>;
    unnamedControls: number;
    unnamedExamples: string[]; // class suffixes stripped when visitorOnly === true
    imagesWithoutAlt: number;
  };
  outline: Array<{
    tag: string;
    depth: number;
    box: { x: number; y: number; w: number; h: number };
    role?: string;
    id?: string;         // omitted when visitorOnly === true
    className?: string;  // omitted when visitorOnly === true
    text?: string;
    href?: string;       // stripped of ?query and #hash
    src?: string;        // stripped of ?query and #hash
    alt?: string;
    type?: string;
    name?: string;
    placeholder?: string;
    display?: string;
    flex?: string;
    grid?: string;
    font: string;
    color: string;
    background?: string;
  }>;
  forms: Array<{
    action: string;      // stripped of ?query and #hash
    method: string;
    fields: Array<{
      tag: string;
      type: string;
      name: string;
      label: string;
      placeholder: string;
      required: boolean;
    }>;                  // NEVER reads .value, cookies, localStorage, or sessionStorage
  }>;
  links: Array<{ text: string; href: string }>;
  headings: Array<{ level: number; text: string }>;
  assets: {
    images: Array<{ src?: string; w: number; h: number; alt?: string }>; // src & alt omitted when visitorOnly === true
    backgroundImages?: string[];                                         // omitted when visitorOnly === true
    stylesheets?: string[];                                              // omitted when visitorOnly === true
    scripts?: string[];                                                  // omitted when visitorOnly === true
    inlineScripts?: number;                                              // omitted when visitorOnly === true
    fonts?: string[];                                                    // omitted when visitorOnly === true
  };
}
```

### Security & Confidentiality Invariants
- Never reads `input.value`, `textarea.value`, `select.value`, `document.cookie`, `localStorage`, or `sessionStorage`.
- Color normalization parses `rgb(...)` / `rgba(...)` directly via regex before falling back to a 1×1 canvas for `oklch()`/`color()`, avoiding ±1 channel anti-fingerprinting jitter.
- All URLs (`url`, `href`, `src`, `action`) are stripped of `?` query strings and `#` fragments before returning.

---

## 3. Epistemic Provenance & Reconstruction Document Contracts

### 4-Tier Epistemic Statuses (+ Non-REA Browser Script Tag)
| Status | Meaning | Required Provenance |
|---|---|---|
| `observed` | Directly observed bytes, DOM/AX snapshots, or network captures via REA | REA `evidence_id` (`ev_<64hex>`) |
| `observed (browser-script)` | Directly measured in-browser by user-approved `extract-web-blueprint.js` or DevTools | Target URL, viewport, timestamp, mode (`visitor-clean-room` / `deep`) |
| `derived` | Deterministically computed from observations (AST/CFG/chunk graph, LCS layout diff) | Source REA `evidence_id` or deterministic script artifact |
| `inferred` | Analyst or model judgment (naming, intent, unobserved server validation) | Supporting facts + explicit confidence caveat |
| `unknown` | Unexamined, dynamic, or server-only behavior | Explicit `unknown` record (`unk_...`) or `Residual Unknowns` entry |

### `CLONE_SPEC.md` v2 Contract
Retains Sections 1–7 (`Target Identity & Provenance`, `Behavioral Workflows & State Machines`, `Interfaces & Data Contracts`, `Algorithms & Business Formulas`, `API Surface & Network Contracts`, `Design Tokens & Presentation`, `Residual Unknowns`) and adds:
- `## 8. Non-Portable Features & Asset Ledger`:
  - `Seen Non-Portable Workflows`: sign-ins, payments, bookings, and POST forms (recreated visually only; require dedicated backend services).
  - `Not Seen (Unverified Across Unvisited States)`: explicit disclaimer that inspecting N pages in one state never proves absence elsewhere.
  - `Placeholder Asset Ledger`: list of original visual slots (dimensions, `alt` text, neutral placeholder description) where proprietary images/logos were replaced.

### `PARITY_CHECKLIST.md` v2 Contract
- Mandatory **3-Viewport Matrix**: `1440px` (desktop), `768px` (tablet), `390px` (mobile), each asserting zero horizontal overflow (`scrollWidth <= width + 1`) whenever the original has none.
- **Dynamic Noise Masking**: 3-frame capture at `0ms`, `+900ms`, `+2200ms` to exclude carousels/animations from pixel-diff penalties.
- **Interactive UI State Sweep**: visible non-form toggles (`[aria-expanded="false"]`, `[aria-haspopup]`, unselected `[role="tab"]`, `details:not([open]) > summary`) at desktop (`1440px`) and mobile (`390px`), resetting via `Escape` or tab re-selection.
- **5-Signal Parity Rubric**: `Visual Likeness` (`compare_web_screenshots`), `Structure / Landmark LCS`, `Visible Text & Heading Coverage`, `Page Health Delta` (0 new console/script errors or `>=400` asset failures), and `Accessibility Floor` (named controls, `alt` on visible `<img>`, `<html lang>`, original landmarks).
- **Refinable Stop Rule**: each row tags whether a failure is code-refinable (`true`) or unverified due to an environment/backend boundary (`false`, stop retrying).

### `HANDOFF.md` Contract (Predict-Then-Verify Memory)
Required sections for multi-turn / subagent investigations:
1. `Brief & Mode` (`Visitor Clean-Room` vs. `Deep Mode`, target boundaries, done criteria)
2. `Settled Findings` (citing `ev_<64hex>` or `observed (browser-script)`)
3. `Hypotheses (Predict-Then-Verify)` (`claim`, `prediction`, `status`: `testing | supported | refuted | abandoned`, `evidence`)
4. `Open Unknowns` (`unk_...` or unresolved boundary + next decisive probe)
5. `Traps & Dead Ends` (slow tools, misleading strings, failed calls not to repeat)

---

## 4. Validator CLI Output Contract (`tools/validate_skill.py`)

Invoked as `python tools/validate_skill.py [--json]`:
```json
{
  "passed": true,
  "checks": {
    "tokenBudgets": { "passed": true, "files": { "SKILL.md": 2988.0 } },
    "markdownLinks": { "passed": true, "checked": 0, "broken": [] },
    "reaCitations": { "passed": true, "checked": 251, "invalid": [] },
    "reaSchemaTruth": { "passed": true, "test1Failures": 0, "test2Failures": 0 },
    "hygieneAndSecrets": { "passed": true, "findings": [] }
  }
}
```
Exits `0` only when all five checks pass (`passed === true`); exits `1` otherwise.
