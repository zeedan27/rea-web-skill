# Web Reverse Engineering Reference Guide

This reference guide provides concrete technical workflows, tool parameters, blueprint extraction, and known limitations for analyzing web targets using REA.

---

## 1. Source-Map-First Discovery

Source maps represent the highest-value artifact for web applications, bundles, and extensions, mapping compiled/minified code back to original TypeScript/JavaScript source files, directory structures, comments, and identifiers.

### Discovery Patterns
Search build outputs and web root directories for:
- Source map files: `*.map` (e.g. `main.js.map`, `bundle.js.map`).
- Inline directives: `//# sourceMappingURL=...`
- Data URL maps: `//# sourceMappingURL=data:application/json;base64,...`

### Resolving Coordinates with REA
Use `trace_web_source_location` (`src/contracts/webScriptToolContracts.ts:38`) to translate runtime error locations, call stacks, or minified coordinates back to original source files:
- Input schema parameters (`src/contracts/webScriptToolContracts.ts:28`, `src/domain/webSourceLocation.ts:28`):
  - `manifest_path`: Absolute path to the script manifest from `export_web_scripts`.
  - `script_index`: Zero-based integer index of the target script in `manifest.scripts`.
  - `source_map`: Object `{ path: "<absolute-path-to-map>", url: "<source-map-url-context>" }` (explicit `url` context is required to resolve source names).
  - `generated_position`: Object `{ line: <number>, column: <number> }` (1-based lines, 0-based UTF-16 columns).
  - Optional: `detail` ("complete" | "summary"), `view`, `source_map_limits`, `decode_timeout_ms`.
- Output: Original source path, line, column, and identifier name without executing target code or making network requests.

---

## 2. Bundle Anatomy and Search Techniques

### Modern Bundler Structure
Most web targets are bundled with Webpack, Vite, Rollup, or esbuild:
- **Runtime Bootstrap**: Module loader function (e.g. `__webpack_require__`, `__esm`).
- **Module Registry**: Object or array mapping integer IDs or paths to factory functions:
  ```javascript
  // Webpack pattern
  { 412: function(module, exports, require) { ... } }
  ```
- **Chunk Loading**: Dynamic import handlers (`import()`) invoking JSONP or `fetch()` for code-split chunks.

### Searching Build Directories
Before performing heavy AST analysis, run fast text scans across the target directory:
- API Routes: Search for literal strings `"/api/"`, `"https://"`, or path patterns.
- Environment & Secrets: Search for `VITE_`, `REACT_APP_`, `process.env`.
- Storage Keys: Search for `localStorage.getItem`, `sessionStorage`, `indexedDB.open`.
- Framework Identifiers: Search for `react`, `vue`, `svelte`, `@angular` signatures.

---

## 3. REA JavaScript Tooling Capabilities

REA provides specialized tools for static and runtime JavaScript analysis:

| Capability | REA Tool | Purpose | Primary Options |
| :--- | :--- | :--- | :--- |
| **AST Application Graph** | `analyze_javascript_application` | Static call-graphs, routes, IPC channels, and entry points without executing code. | `input_path`, `detail: "summary" \| "complete"`, `source_paths` |
| **Export Web Scripts** | `export_web_scripts` | Exports scripts captured during browser observation to a structured directory with manifest. | `capture_path`, `output_directory` |
| **Module Import Tracing** | `trace_web_module_imports` | Resolves ES module imports and exports from script manifests. | `manifest_path`, `script_index`, optional `import_map`, `importer_url` |
| **Source Coordinate Mapping**| `trace_web_source_location` | Translates generated positions to original source positions via source maps. | `manifest_path`, `script_index`, `source_map` (`{ path, url }`), `generated_position` |
| **Semantic Data-Flow** | `trace_javascript_semantics` | Traces static data-flow, calls, and closures from retained Evidence. | `application` (Evidence ID), `query` (`seed`, `direction`) |
| **Application Diffing** | `compare_application_versions` | Computes structural diffs between two application graphs. | `left` (Evidence ID), `right` (Evidence ID) |

---

## 4. Optional External Deobfuscation & Unpacking Guardrails

*Note: External utilities below are NOT part of REA. Verify with `--version`; never install external tools without explicit user approval.*

### 4-Stage Deobfuscation Pipeline
When analyzing heavily obfuscated bundles without source maps (in **Deep Mode**):
1. **Unpack / Unbundle**: Split concatenated bundles into modules using `webcrack`.
2. **Deobfuscate & Rename**: Simplify control flow and decode string arrays using `wakaru`.
3. **Format / Prettify**: Reformat unminified files using `prettier`.
4. **Static AST Ingestion**: Ingest the unpacked directory via `analyze_javascript_application` (`input_path: "<out_dir>"`).

### Case-Insensitive Collision & Safe AST Cautions
- **Windows/macOS Path Collisions**: When unpacking bundles on case-insensitive filesystems (NTFS, APFS), guard against case collisions (`Button.js` vs `button.js`) by renaming collisions to `<stem>.<sha8>.<ext>` and resolving directory-vs-file prefix conflicts (e.g., `auth.js` vs `auth/index.js`) before running `analyze_javascript_application`.
- **Safe AST Unminification**: Avoid aggressive semantic variable-renaming passes before source-map resolution or `trace_javascript_semantics` — destructive rewrites can obscure original identifiers or alter control-flow semantics. Prefer structural unbundling + formatting and tag recovered files as `derived`.

---

## 5. Runtime Observation and Presentation Boundaries

### What REA Returns via `inspect_web_page`
Verified in `src/domain/browserObservationSchemas.ts:267-340`, `src/browser/CdpPageCapture.ts:316-324`, and `src/domain/cdpObservationSchemas.ts:14-25`:
- **DOM Structure**: Node index, parent index, node type, node name, node value length, attribute names (`cdpDomNodeSchema`). Omits computed styles (`DOMSnapshot.captureSnapshot` passes `{ computedStyleWhitelist: [] }`).
- **Accessibility Tree**: Full tree from CDP `Accessibility.getFullAXTree` (`cdpAccessibilityNodeSchema`).
- **Scripts & Storage**: Script URLs, hashes, mime types, script sources (optional), LocalStorage/SessionStorage keys, and cookie metadata (redacted values).
- **Network Metadata**: URLs, HTTP methods, status codes, MIME types, transfer sizes, and WebSocket frame sizes.

### Design Token Capture (`scripts/extract-web-blueprint.js`)
REA does **NOT** return computed styles, CSS variables, typography metrics, or block geometry. Use the bundled read-only helper [../scripts/extract-web-blueprint.js](../scripts/extract-web-blueprint.js) (`globalThis.__reaExtractWebBlueprint(options)`) via user-approved DevTools Console, Playwright `page.evaluate()`, or CDP `Runtime.evaluate`:
- **Modes**: Defaults to `visitorOnly: true` (`"visitor-clean-room"`, stripping IDs, classes, CSS variables, font faces, breakpoints, and asset URLs). Pass `{ visitorOnly: false }` only in authorized **Deep Mode**; pass `{ scrollReveal: true }` to flip lazy images to `"eager"`, scroll to reveal lazy sections, and reset scroll to `(0, 0)`.
- **Theme Pinning & Normalization**: Pin `prefers-color-scheme` (`light` or `dark`) before capture for deterministic palettes. Parses `rgb(...)`/`rgba(...)` directly via regex before 1x1 canvas fallback for `oklch()`/`color()`, clamps pill radii `> 9999px` to `"9999px"`, and strips `?query`/`#hash` from all URLs.
- **Security & Provenance**: Never reads `.value`, `document.cookie`, `localStorage`, or `sessionStorage`. Tag output explicitly as `observed (browser-script, non-REA)` — **never** as cryptographic REA Evidence.

### Screenshot Comparison
Use `compare_web_screenshots` (`src/contracts/browserToolContracts.ts:313`, `src/domain/webScreenshot.ts:72`) with `before`, `after`, and optional `channel_threshold` for local pixel-by-pixel diffs without external uploads.

---

## 6. Network Layer, WebSockets, GraphQL/tRPC & API Reconstruction

### Capture and Ingestion
1. **Live Browser Capture**: `inspect_web_page` (`src/contracts/browserToolContracts.ts:188`) with `allowed_origins` for multi-origin SPAs; `capture_browser_scenario` (`src/contracts/browserScenarioToolContracts.ts:30`) for active flows.
2. **Offline HAR/SAZ Ingestion**: `inspect_web_network_capture` (`src/contracts/webNetworkCaptureToolContracts.ts:16`, `src/domain/webNetworkCapture.ts:124`) with `capture_path` and `format: "har" | "mitmproxy" | "saz" | "qlog"`.

### GraphQL & tRPC Discovery + `requestBody` HAR Keying
- **GraphQL Patterns**: Search client bundles for `query `, `mutation `, `operationName`, `__typename`, and persisted-query SHA-256 hashes; inspect `POST /graphql` payloads.
- **tRPC Patterns**: Search for `/api/trpc/<procedure>` routes (`?batch=1&input=...` query encoding on queries, JSON batch arrays on mutations).
- **HAR Keying Note**: Multiple GraphQL operations share `POST /graphql`. Always key HAR replay and mock-backend diffs by `(method, url, requestBody)` (specifically `operationName` + variable shape) rather than `(method, url)` alone.

### WebSocket & JSON Body Shapes
- `inspect_web_page` records WebSocket handshake URLs, headers, and frame byte sizes (`cdpWebSocketCaptureSchema`); payloads are omitted by default.
- Use `inspect_web_network_capture` (`capture_path`, `format`, `detail: "summary"`) then `inspect_analysis_view` with `source: { kind: "retained-evidence", evidence_id: "<parent_evidence_id>" }` and `view: { kind: "network-endpoints" }`.

---

## 7. Black-Box Backend Inference Limits

- **Visible to REA**: HTTP method, path, query names, headers/body structures, status codes, WebSocket frames.
- **Invisible to REA (Residual Unknowns)**: Database schemas, SQL queries, internal RPCs, queues, server auth checks, secrets, server-only formulas.
- **Inference Rule**: Tag observed pairs `observed`, inferred server behavior `inferred`, and unobserved backend logic `unknown` in `CLONE_SPEC.md`.

---

## 8. Electron, Extension, and PWA Specifics

### Electron Applications
- **IPC Pairing**: `analyze_javascript_application` pairs `ipcMain.handle`/`on` with `ipcRenderer.invoke`/`send` (`src/application/javascript/ElectronBoundaryAnalysis.ts:28`).
- **Fuses**: `inspect_electron_fuses` (`src/contracts/javascript/electronToolContracts.ts:172`, `src/domain/electron/electronFuses.ts:164`) with `executable_path`.
- **Live Windows & Scenarios**: `list_electron_targets` (`src/contracts/javascript/electronToolContracts.ts:76`) and `inspect_electron_page` (`src/contracts/javascript/electronToolContracts.ts:93`) with `cdp_endpoint`, `target_id`; `capture_electron_scenario` (`src/contracts/javascript/electronToolContracts.ts:160`, `src/domain/javascript/electronActiveObservation.ts:62`) with `executable_path`, `application_path`, `actions`.

### Browser Extensions & PWAs
- **Extensions**: Unpack CRX/ZIP (user-approved), inspect `manifest.json` manually for permissions/workers, run `analyze_javascript_application` on scripts.
- **PWAs**: Inspect `manifest.json` metadata and `sw.js` caching strategies (`CacheFirst`, `NetworkFirst`, `StaleWhileRevalidate`).

---

## 9. Table of Previously Unreferenced Web Tools

| Tool Name | Declaration | Contract Source | Purpose | Key Inputs | Constraints & Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `analyze_web_bundle` | `name:` | `src/contracts/browserToolContracts.ts:206` | Static chunk graph, route/endpoint candidates, vendor fingerprints, WebMCP metadata from CDP page JS. | `cdp_endpoint`, `target_id`, `detail`, optional `fetch_source_maps`, `allowed_origins`, `observation_ms` | Does not execute JS; may fetch source maps from allowed origins (`src/contracts/browserToolContracts.ts:207-208`). WebMCP metadata is untrusted data. |
| `observe_web_session` | `name:` | `src/contracts/browserToolContracts.ts:229` | Arm CDP observation window while user operates page. | `cdp_endpoint`, `target_id`, `observation_ms`, optional `allowed_origins`, `discovery_timeout_ms`, `command_timeout_ms` | Follows target origin unless `allowed_origins` given; records navigation/lifecycle/errors. |
| `capture_electron_scenario` | `name:` | `src/contracts/javascript/electronToolContracts.ts:160` | Exercises Electron app with declared active actions. | `executable_path`, `application_path`, `actions` | Active execution; declared actions only. |
| `compare_web_screenshots` | `name:` | `src/contracts/browserToolContracts.ts:313` | Pixel-by-pixel local PNG diff with bounding boxes. | `before`, `after`, optional `channel_threshold` | Offline local image comparison; zero network calls. |
| `inspect_electron_page` | `name:` | `src/contracts/javascript/electronToolContracts.ts:93` | Passive Electron DOM and scripts capture via loopback CDP. | `cdp_endpoint`, `target_id`, optional `include_script_sources` | Passive observation; no JS evaluation. |
| `list_javascript_runtime_targets` | `name:` | `src/contracts/javascript/javascriptRuntimeObservationToolContracts.ts:16` | Lists Node/Electron V8 Inspector targets on loopback. | `inspector_endpoint` | Loopback only; does not attach or pause. |
| `observe_javascript_runtime` | `name:` | `src/contracts/javascript/javascriptRuntimeObservationToolContracts.ts:33` | Passive observation of scripts/contexts on loopback V8 target. | `inspector_endpoint`, `target_id`, optional `observation_ms` | Does not evaluate code or pause/resume. |
| `trace_javascript_semantics` | `name:` | `src/contracts/applicationToolContracts.ts:172` | Static data-flow, call/return, and closure tracing from Evidence. | `application` (Evidence ID), `query` (`seed`, `direction`) | Static only; directions: `"backward-provenance"`, `"forward-influence"`, `"callers"`, `"ownership"`. |
| `trace_web_module_imports` | `name:` | `src/contracts/webScriptToolContracts.ts:70` | Resolves ES imports/re-exports from exported script manifest. | `manifest_path`, `script_index`, optional `import_map`, `importer_url` | Static imports only; execution remains unknown. |
| `trace_web_source_location` | `name:` | `src/contracts/webScriptToolContracts.ts:38` | Maps minified coords via local source map. | `manifest_path`, `script_index`, `source_map` (`{ path, url }`), `generated_position` | Offline codec; 1-based lines, 0-based columns. |

---

## 10. Platform Notes (Windows Host)

*Status legend*: **No OS gate (untested on Win)** = No OS restriction found in source; not tested on Windows.

| Tool Name | Windows Host Status | Launch vs. Connect Mode | Binary / Runtime Requirement |
| :--- | :--- | :--- | :--- |
| `analyze_javascript_application` | No OS gate (untested on Win) | N/A (Static) | Local Node.js runtime |
| `recover_javascript_sources` | Linux x64 only (`src/contracts/javascript/javascriptRecoveryToolContracts.ts:12`, `16`; `src/javascript/recovery/WakaruCommand.ts:100`) | N/A (Offline) | Linux x64, `prlimit`, Wakaru ^1.13.0 |
| `list_browser_targets` | No OS gate (untested on Win) | Connect only (`src/contracts/browserToolContracts.ts:171`) | Loopback CDP (`http://127.0.0.1:9222`) |
| `inspect_web_page` | No OS gate (untested on Win) | Connect only (`src/contracts/browserToolContracts.ts:188`) | Loopback CDP (`http://127.0.0.1:9222`) |
| `capture_browser_scenario` | Win behavior unestablished; launch tests skipped on win32 (`src/browser/PlaywrightScenarioBrowser.test.ts:99`; `docs/specs/agent-environments/scenario-capture/verification.md:139`) | Launch & connect (`src/contracts/browserScenarioToolContracts.ts:30`) | `playwright-core: 1.64.1` (`package.json`); launch needs `browser.executable_path` |
| `analyze_web_bundle` | No OS gate (untested on Win) | Connect only (`src/contracts/browserToolContracts.ts:206`) | Loopback CDP (`http://127.0.0.1:9222`) |
| `observe_web_session` | No OS gate (untested on Win) | Connect only (`src/contracts/browserToolContracts.ts:229`) | Loopback CDP (`http://127.0.0.1:9222`) |
| `compare_web_screenshots` | No OS gate (untested on Win) | N/A (Offline) | Pure Node.js PNG comparison |
| `export_web_scripts` | No OS gate (untested on Win) | N/A (Offline export) | Local filesystem access |
| `trace_web_module_imports` | No OS gate (untested on Win) | N/A (Static) | Local filesystem access |
| `trace_web_source_location` | No OS gate (untested on Win) | N/A (Static codec) | Local filesystem access |
| `trace_javascript_semantics` | No OS gate (untested on Win) | N/A (Static AST) | Pure TypeScript AST engine |
| `inspect_web_network_capture` | No OS gate (untested on Win) | N/A (Offline HAR) | Local HAR/SAZ capture files |
| `compare_static_and_observed_endpoints` | No OS gate (untested on Win) | N/A (Offline) | Static and network Evidence IDs |
| `inspect_electron_fuses` | Win support in docs (`docs/electron-fuses.md:26`, `64`) | N/A (Static PE/ELF/Mach-O) | Local Electron executable |
| `list_electron_targets` | No OS gate (untested on Win) | Connect only (`src/contracts/javascript/electronToolContracts.ts:76`) | Running Electron with debug port |
| `inspect_electron_page` | No OS gate (untested on Win) | Connect only (`src/contracts/javascript/electronToolContracts.ts:93`) | Running Electron with debug port |
| `capture_electron_scenario` | Win behavior unestablished; launch tests skipped on win32 (`src/browser/PlaywrightScenarioBrowser.test.ts:99`; `docs/specs/agent-environments/scenario-capture/verification.md:139`) | Launch mode (`src/contracts/javascript/electronToolContracts.ts:160`) | Playwright; local Electron binary path |
| `export_environment_bundle` | Win support in docs (`docs/agent-environments.md:1025`) | N/A (Offline export) | Local filesystem (Windows ACLs) |
| `compare_application_versions` | No OS gate (untested on Win) | N/A (Static graph diff) | Two application graph Evidence IDs |

### Windows Host Prerequisites & Workarounds
- **Node.js Runtime Admission**: Requires Node `^22.23.4 || ^24.22.1 || >=26.12.1` (`package.json:46`, `.nvmrc:1`); `v24.12.0` is rejected at `scripts/lib/runtime-admission.mjs:14-54` via `scripts/rea.mjs:22-29`.
- **Windows Native Authority Addon (`rea-windows-x64.node`)**: Worker-backed tools (`analyze_javascript_application` at `src/javascript/analysis/JavaScriptAnalysisWorker.ts:191`, `analyze_web_bundle` at `src/browser/WebBundleAnalysisWorker.ts:196`, `inspect_web_network_capture` at `src/browser/history/HistoricalCaptureDecoder.ts:83`, `trace_web_source_location` at `src/javascript/sourceMaps/SourceMapCommand.ts:236`) allocate `PrivateRuntimeRoot` (`src/process/PrivateRuntimeRoot.ts:58-68`) or `WindowsOwnedProcess` (`src/process/ProviderProcess.ts:289-302`), requiring `native/windows/build/manifest.json` and `native/windows/build/rea-windows-x64.node` (`src/windows/WindowsNativeLoader.ts:89-114`; restore from `rea-agents@6.8.0` tarball per `native/windows/README.md:31-48`).
- **Linux-Only Tools**: Run the Section 4 external pipeline (`webcrack` -> `wakaru` -> `prettier`) under Node.js or WSL2 on Windows instead of `recover_javascript_sources` (`src/javascript/recovery/WakaruCommand.ts:100`).

### Chrome Connection and Browser Management
- **Passive Tools** (`list_browser_targets`, `inspect_web_page`, `analyze_web_bundle`, `observe_web_session`): Connect over loopback CDP (`http://127.0.0.1:9222`); launch Chrome manually in an isolated profile:
  ```cmd
  "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="%TEMP%\rea-chrome-profile"
  ```
- **Scenario Tools** (`capture_browser_scenario`): `playwright-core: 1.64.1` (`package.json:67`) is bundled. Prefer **connect mode** on Windows (`browser: { mode: "connect", cdp_endpoint: "http://127.0.0.1:9222" }`, `src/browser/PlaywrightScenarioBrowser.ts:728`) or explicit `executable_path` (`src/browser/PlaywrightScenarioBrowser.ts:883-884`).

---

## 11. Known Cautions (Verified in Source)

1. **Passive Browser/V8 Observation Enables Debugger Without Skipping Pauses**: `src/browser/CdpPageCapture.ts:436` and `src/inspector/V8InspectorProvider.ts:412` call `Debugger.enable` without `Debugger.setSkipAllPauses({skip: true})`. Targets executing `debugger;` can pause until timeout (*inferred from code, not tested*).
2. **Scenario Capture Lacks Request Initiator Stacks**: `src/browser/PlaywrightScenarioSession.ts:327` omits initiator stacks; use passive CDP capture or static AST tracing.
3. **Large Inline Output on Large Electron Applications**: `src/contracts/javascript/electronToolContracts.ts:114` and `docs/desktop-applications.md:16-21` — always pass `detail: "summary"` and `source_paths: ["main.js"]`.
4. **Network Capture Omits Bodies by Default**: `src/contracts/browserToolContracts.ts:191`, `src/domain/browserObservationSchemas.ts:131-135` — `body_shapes.status` defaults to `not_approved` or `unavailable`.
