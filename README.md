# rea-web-skill: Web-First Reverse Engineering for Antigravity

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](reverse-engineer-web/LICENSE)
[![Platform: Windows / Linux / macOS](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-brightgreen.svg)](#windows-host-compatibility)
[![REA Engine: 6.8.0](https://img.shields.io/badge/REA%20Engine-6.8.0-blueviolet.svg)](https://github.com/morluto/rea)

A specialized, web-first reverse engineering skill (v2) for [Google Antigravity](https://deepmind.google/technologies/antigravity/) and AI coding agents. Derived from [morluto/rea](https://github.com/morluto/rea) at commit `dbfab4a` (v6.8.0, MIT License), with web reverse-engineering, clean-room, and multi-signal verification patterns adapted from [storytold/craft-anything](https://github.com/storytold/craft-anything) (`v0.6.1`, MIT OR Apache-2.0).

`rea-web-skill` streamlines the analysis of frontend JavaScript bundles, minified scripts, web APIs (REST, GraphQL, tRPC), network captures (HAR/SAZ), live pages, and Electron desktop applications into clean-room architectural specifications and verified code reconstructions.

---

## Repository Structure

```text
rea-web-skill/
├── reverse-engineer-web/                     # The Antigravity skill package (v2)
│   ├── SKILL.md                              # Skill entry point (<= 3,000 est. tokens)
│   ├── LICENSE                               # MIT license
│   ├── NOTICE.md                             # Upstream copyright, attribution & version gap notice
│   ├── scripts/
│   │   └── extract-web-blueprint.js          # Read-only browser ES2022 design-token & layout extractor
│   └── references/                           # 11 focused reference guides
│       ├── web-reverse-engineering.md        # Bundles, source maps, tokens, GraphQL/tRPC, Electron, Windows
│       ├── reconstruction-and-verification.md # 4-tier epistemics, CLONE_SPEC v2, PARITY_CHECKLIST v2, HANDOFF.md
│       ├── authorization-and-clean-room.md   # Two-tier clean-room gate (Visitor vs. Deep), role separation, sanitization
│       ├── connection-and-recovery.md        # MCP server recovery, diagnostics, and repairs
│       ├── javascript-applications.md        # AST analysis and framework-specific patterns
│       ├── runtime-observation.md            # CDP browser attachment, blueprint capture, noise masking & scenario capture
│       ├── evidence-workflows.md             # Evidence lifecycle, epistemics, exports, and HANDOFF checkpoints
│       ├── environments.md                   # AgentEnv browser automation and bundles
│       ├── routing-native-and-artifacts.md     # Hand-off routing for binary/firmware targets
│       ├── native-and-artifacts.md           # Native boundaries and Electron core analysis
│       └── android-applications.md           # Android/JADX hand-off reference
├── architecture/                             # S.C.O.P.E. schemas, ADRs, and maintenance runbooks
├── tools/
│   └── validate_skill.py                     # Deterministic validator (budgets, links, citations, schema truth, hygiene)
├── tests/
│   ├── test_validate_skill.py                # Unit & CLI tests for validate_skill.py
│   └── test_blueprint_script.py              # Node VM DOM harness tests for extract-web-blueprint.js
├── RUN_FROM_SOURCE.md                        # Windows source build guide & Node 26 compatibility
├── CHANGES.md                                # Derivation log, v2 upgrade summary, audit tables, and token budgets
├── NOTICE.md                                 # Repository attribution notice
└── README.md                                 # This file
```

---

## Key Features

1. **Two-Tier Clean-Room & Role Separation**: Defaults to `Visitor Clean-Room` on third-party sites (`visitorOnly: true`, no reading original markup/CSS/JS, observer vs. isolated builder separation), reserving `Deep Mode` for owned, open-source, or written-consent targets.
2. **4-Tier Epistemics & `HANDOFF.md`**: Distinguishes `observed` (REA `ev_<64hex>`), `observed (browser-script)`, `derived`, `inferred`, and `unknown`, with Predict-Then-Verify `HANDOFF.md` checkpoints.
3. **Read-Only Browser Blueprint Helper**: Bundles `reverse-engineer-web/scripts/extract-web-blueprint.js` (`__reaExtractWebBlueprint`) for frequency-ranked design tokens (`rgb`/`rgba` + `oklch` hex normalization, `9999px` pill clamp), block geometry, `signInPage`, and `a11y` counts with zero `.value`/cookie/storage reads.
4. **5-Signal, 3-Viewport Verification**: Evaluates `1440px`, `768px`, and `390px` viewports with 3-frame dynamic noise masking (`0ms`, `+900ms`, `+2200ms`), interactive UI state sweeps, and a `Refinable: false` stop rule.
5. **Deterministic Validation Suite**: `tools/validate_skill.py` enforces `SKILL.md <= 3,000` and primary reference `<= 6,000` estimated token ceilings, valid relative links, verified `rea-readonly` citations, schema truth, and secret hygiene.
6. **Verified Windows Native Support**: Documents Node.js 26 LTS (`v26.13.0`), prebuilt Windows native addon (`rea-windows-x64.node`) restoration, and NTFS case-collision deduplication (`<stem>.<sha8>.<ext>`).

---

## Validation

Run locally from `rea-web-skill` (with `../rea-readonly` present for citation & schema verification):

```powershell
python -m py_compile tools/validate_skill.py
node --check reverse-engineer-web/scripts/extract-web-blueprint.js
python tools/validate_skill.py
python -m unittest discover -s tests -p "test_*.py" -v
```

---

## Installation

### 1. Install the Skill into Antigravity

Copy the `reverse-engineer-web` folder into your global Antigravity skills directory:

**Windows (PowerShell):**
```powershell
Copy-Item -Path ".\reverse-engineer-web" `
  -Destination "$env:USERPROFILE\.gemini\config\skills\reverse-engineer-web" -Recurse -Force
```

**macOS / Linux:**
```bash
cp -r ./reverse-engineer-web ~/.gemini/config/skills/reverse-engineer-web
```

Or place it in a local project repository under `.agents/skills/reverse-engineer-web/`.

### 2. Configure the REA MCP Server

Add the `rea` MCP server to your Antigravity MCP configuration (`~/.gemini/antigravity/mcp_config.json`):

```json
{
  "mcpServers": {
    "rea": {
      "command": "node",
      "args": [
        "D:\\Projects\\Skills\\re-lab\\rea-run\\scripts\\rea.mjs",
        "mcp"
      ]
    }
  }
}
```

*(Adjust the path to match your local REA build directory. If running without the MCP server, the skill automatically uses the CLI fallback `node scripts/rea.mjs <command>`)*.

---

## Windows Host Compatibility

| Tier | Tools | Windows Support | Recommended Action / Workaround |
| :--- | :--- | :--- | :--- |
| **Tier 1: In-Process & CDP Connect** | `list_browser_targets`, `inspect_web_page`, `observe_web_session`, `compare_web_screenshots`, `export_web_scripts`, `trace_web_module_imports`, `trace_application_feature`, `trace_javascript_semantics`, `compare_application_versions`, `compare_static_and_observed_endpoints`, `inspect_electron_fuses`, `list_electron_targets`, `inspect_electron_page`, `inspect_analysis_view`, `verify_reconstruction`, `export_environment_bundle`, `export_evidence_bundle`, `reset_investigation` | **Supported** (No OS restrictions) | Start Chrome or Edge with remote debugging enabled:<br>`chrome.exe --remote-debugging-port=9222 --user-data-dir="%TEMP%\rea-chrome-profile"` |
| **Tier 2: Worker & PrivateRuntimeRoot** | `analyze_javascript_application`, `analyze_web_bundle`, `inspect_web_network_capture` (`format: "har" \| "saz" \| "qlog"`), `trace_web_source_location` | **Supported** (requires native addon) | Follow [RUN_FROM_SOURCE.md](RUN_FROM_SOURCE.md) to restore `manifest.json` and `rea-windows-x64.node` into `native\windows\build\`. Ensure `%TEMP%` is on local NTFS. |
| **Tier 3: Active Scenario Launch** | `capture_browser_scenario`, `capture_electron_scenario` | **Partial** (launch boundary skipped on Win32) | Use **connect mode** against an already running browser instance (`browser: { mode: "connect", cdp_endpoint: "http://127.0.0.1:9222" }`). |
| **Tier 4: Linux-Gated Tools** | `recover_javascript_sources`, `inspect_web_network_capture` (`format: "mitmproxy"`) | **Unsupported on Win32** (requires Linux `/usr/bin/prlimit`) | Run external deobfuscators (`webcrack`, `wakaru`, `prettier`) via Node.js or WSL2, then pass the output directory to `analyze_javascript_application`. |

For complete instructions on building REA from source on Windows with Node.js 26 LTS, see [RUN_FROM_SOURCE.md](RUN_FROM_SOURCE.md).

---

## Analysis Workflow

The skill executes through 8 structured phases (`SKILL.md` Section 6):

```text
Phase 0: Scope & Clean-Room Gate (Visitor Clean-Room vs. Deep Mode)
Phase 1: Triage (Hashes, .map discovery, case-collision deduplication)
Phase 2: Inventory (Summary-first AST & HAR/SAZ inspection)
Phase 3: Feature Tracing (trace_application_feature & trace_javascript_semantics)
Phase 4: Runtime & Blueprint (CDP observation + extract-web-blueprint.js)
Phase 5: Specification (CLONE_SPEC.md v2, PARITY_CHECKLIST.md v2, HANDOFF.md)
Phase 6: Isolated Rebuild (3-layer clean-room implementation)
Phase 7: 5-Signal Verification (1440/768/390px sweeps, diffs, verify_reconstruction)
Phase 8: Reset (Scrub credentials, export bundles, reset_investigation)
```

---

## Attribution & Provenance

This project is derived from the open-source [REA (Reverse Engineer Anything)](https://github.com/morluto/rea) framework and adapts web methodology patterns from [storytold/craft-anything](https://github.com/storytold/craft-anything):
- **REA Upstream**: `https://github.com/morluto/rea` at commit `dbfab4a` (v6.8.0, MIT License, Copyright © 2026 morluto)
- **Craft Anything Upstream**: `https://github.com/storytold/craft-anything` at `v0.6.1` (`MIT OR Apache-2.0`; brand assets excluded)

Full details of changes, rule verifications, and parameter schemas are documented in [CHANGES.md](CHANGES.md) and [NOTICE.md](NOTICE.md).

---

## License

This repository is distributed under the [MIT License](reverse-engineer-web/LICENSE).
