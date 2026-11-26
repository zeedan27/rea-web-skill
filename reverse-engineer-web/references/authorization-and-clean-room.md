# Authorization and Clean-Room Engineering

This guide defines authorization boundaries, clean-room operating modes, two-agent separation, and sensitive data handling for reverse engineering web targets.

> Technical guidance only; not legal advice. Reverse engineering, copyright, and trade secret laws differ across jurisdictions.

---

## 1. Scope and Authorization Gate

Proceed only when the target meets at least one criterion:
1. **User-owned software**: Developed or owned by the user.
2. **Open-source software (check its license before reusing any code)**: Distributed under an open-source license.
3. **Written authorization**: Explicit written consent from the rights holder.
4. **Interoperability or learning, where permitted by applicable law and the target's terms of use**: Conducted for protocol interoperability or study.

### Prohibited Activities (Hard Refusals)
Never participate in or facilitate:
- Bypassing DRM, anti-cheat systems, copy protection, or hardware encryption.
- Evading authentication, paywalls, license checks, rate limits, CAPTCHAs, or bot detection.
- Exfiltrating private user data, confidential databases, or third-party infrastructure.
- Generating automated attack tooling or exploit payloads.

---

## 2. Two-Tier Clean-Room Gate (`Visitor Clean-Room` vs. `Deep Mode`)

Select the operating mode before running tools and record it in `CLONE_SPEC.md` and `HANDOFF.md`:

| Dimension | `Visitor Clean-Room` (Default for Third-Party Reference Sites) | `Deep Mode` (Owned, Open-Source, or Written-Consent Targets) |
| :--- | :--- | :--- |
| **Permitted Inputs** | Rendered UI, screenshots, public text/structure, user-approved `extract-web-blueprint.js` (`visitorOnly: true`) | Bundles, source maps, HAR/SAZ captures, CDP/V8 snapshots, `extract-web-blueprint.js` (`visitorOnly: false`) |
| **HTML / CSS / JS Inspection** | **Prohibited** — do not download, deobfuscate, or read target markup, stylesheets, or client JS | **Permitted** — static AST, source maps, and HAR analysis via REA |
| **Design Tokens & Selectors** | Computed palette/type/spacing only; IDs, class names, CSS vars, font faces, and asset URLs stripped | Full `:root` CSS variables, `@media` breakpoints, `@font-face` metadata, and asset inventory |
| **Brand & Media Assets** | Replaced with neutral SVG/CSS placeholders logged in `Placeholder Asset Ledger` | Reusable only when license/ownership permits; otherwise replaced with placeholders |

### Ideas vs. Expression and Legal Boundaries
- **Risk Reduction vs. Legal Guarantee**: Clean-room procedures reduce copyright and trade secret risk; they are not a formal legal defense or legal advice.
- **LLMs and Public Training Data**: Enforce directory isolation, require human review of generated code, and never paste target code into the clean room.

| Phase | Analyzed (Ideas & Behavior) | Never Copied (Protected Expression) |
| :--- | :--- | :--- |
| **Analysis** | HTTP routes, JSON schemas, state machines | Source files, minified bundles, AST fragments |
| **Specification** | Parameter names, types, validation rules | Proprietary function code, decompiled text |
| **Rebuild** | Functional logic, newly authored components | Proprietary icons, logos, brand fonts, copy |

---

## 3. Clean-Room Hygiene & Two-Agent Separation

Enforce strict structural and role isolation between observation and implementation:
1. **Two-Agent Role Separation**:
   - **Observer / Spec-Writer (`research` subagent or analysis phase)**: Inspects the target within the active clean-room tier and writes only `CLONE_SPEC.md`, `PARITY_CHECKLIST.md`, `HANDOFF.md`, and anonymized fixtures. Never edits rebuild application code.
   - **Isolated Builder**: Reads only the specification artifacts and builds the fresh implementation in a separate directory. In **Visitor Clean-Room** mode, the builder never fetches the target URL or reads original markup, CSS, JS, or assets.
2. **Directory Isolation**: Keep the **analysis sandbox** (captures, HARs, dumps) separate from the **reconstruction directory** containing zero analysis files.
3. **Human Review Required**: A human engineer must inspect generated code for copyright compliance, originality, and absence of target artifacts.
4. **Black-Box Test Oracle**: Treat the target as a black-box oracle. Send identical test inputs to observe outputs and assert parity against the rebuild.
5. **Provenance Logging**: Cite exact REA `evidence_id` (`ev_<64hex>`) or `observed (browser-script)` records for every documented behavior.

---

## 4. Saved-Profile & Sensitive Data Sanitization

### Saved-Profile Authentication Caveat
- **Isolated Profile Only**: Always run browser observation (`capture_browser_scenario`, DevTools, or CDP) in an isolated, empty profile (`--user-data-dir="%TEMP%\rea-chrome-profile"`). Never attach to or reuse a user's personal logged-in browser profile.
- **Sign-In Boundaries**: When a target presents a login wall (`signInPage: true` in `extract-web-blueprint.js`), stop at the unauthenticated boundary unless explicit written authorization and test-account credentials are provided; log auth-gated workflows under `CLONE_SPEC.md` Section 8 (`Seen Non-Portable Workflows`).

### Sanitization Rules
- **Authentication Headers**: Scrub `Authorization: Bearer <token>`, `Basic <credentials>`, and custom session headers before saving or sharing captures.
- **Session Cookies & Storage**: Never read `document.cookie`, `localStorage`, or `sessionStorage` values into specs; redact `Cookie` and `Set-Cookie` headers (`connect.sid`, `JSESSIONID`, JWTs).
- **URLs & Personal Data**: Strip `?query` strings and `#hash` fragments from documented blueprint URLs; mask emails, phone numbers, and PII in HTTP payloads before calling `export_evidence_bundle`.
