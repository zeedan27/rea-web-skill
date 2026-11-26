# Maintenance and Operations Runbook (`rea-web-skill`)

## 1. Routine & Gate 2 Validation Commands
Run from `d:\Projects\Skills\re-lab\rea-web-skill`:
```powershell
python -m py_compile tools/validate_skill.py
node --check reverse-engineer-web/scripts/extract-web-blueprint.js
python tools/validate_skill.py --json
python -m unittest discover -s tests -p "test_*.py" -v
```
And from `d:\Projects\Skills\re-lab\rea-readonly` (legacy cross-checks):
```powershell
python "..\rea-web-skill\scratch\check_all_citations.py"
python "..\rea-web-skill\scratch\check_param_truth.py"
```

## 2. Installing / Syncing the Global Antigravity Skill Copy
Only run after Gate 2 validation passes, changes are committed locally, and the user approves updating the global skill installation:
```powershell
$src = "d:\Projects\Skills\re-lab\rea-web-skill\reverse-engineer-web"
$dest = "$env:USERPROFILE\.gemini\config\skills\reverse-engineer-web"
$bak = "$dest.bak"

# Backup existing copy before syncing
if (Test-Path $dest) {
  if (Test-Path $bak) { Remove-Item $bak -Recurse -Force }
  Copy-Item $dest $bak -Recurse -Force
  Remove-Item $dest -Recurse -Force
}
Copy-Item $src $dest -Recurse -Force

# Verify 15-file SHA-256 parity
Get-ChildItem -Recurse -File $src | ForEach-Object {
  $rel = $_.FullName.Substring($src.Length + 1)
  $h1 = (Get-FileHash $_.FullName -Algorithm SHA256).Hash
  $h2 = (Get-FileHash (Join-Path $dest $rel) -Algorithm SHA256).Hash
  if ($h1 -ne $h2) { throw "SHA-256 mismatch on $rel" }
}
```

## 3. Rollback Procedure
```powershell
# Roll back repo changes to last verified commit
git -C "d:\Projects\Skills\re-lab\rea-web-skill" checkout -- reverse-engineer-web/

# Restore global skill backup if needed
$dest = "$env:USERPROFILE\.gemini\config\skills\reverse-engineer-web"
$bak = "$dest.bak"
if (Test-Path $bak) {
  if (Test-Path $dest) { Remove-Item $dest -Recurse -Force }
  Move-Item $bak $dest
}
```

## 4. Upstream Tracking & Revisit Triggers
- **REA Upstream (`morluto/rea`)**: Currently pinned to commit `dbfab4a` (`v6.8.0`). Revisit when `rea-agents` publishes a release including `reset_investigation` and `compare_static_and_observed_endpoints` or adds native computed-style/CSS-token extraction.
- **Craft Anything Upstream (`storytold/craft-anything`)**: Patterns adapted from `v0.6.1` (`MIT OR Apache-2.0`; `docs/brand/` excluded). Revisit if the user installs `craft-anything-cli` locally and requests a dedicated companion skill or dual-engine routing.
- **Deferred S.C.O.P.E. Layers (`findings.md` 12-Layer Decision Table)**:
  - `APIs & Backend`: Revisit if exposing a local HTTP daemon or custom MCP wrapper.
  - `Cloud & Compute`: Revisit if adding remote sandbox runners or hosted CI execution.
  - `Rate Limiting`: Revisit if exposing a public HTTP API or automated crawler.
  - `Caching & CDN`: Revisit if hosting web documentation or a WASM/browser viewer.
  - `Load Balancing & Scaling`: Revisit if running a multi-tenant hosted service.
