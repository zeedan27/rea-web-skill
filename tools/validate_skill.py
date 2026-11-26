"""Deterministic validator for the rea-web-skill repository.

Enforces token budgets, markdown relative links, rea-readonly citations,
REA schema truth, and secret/invisible-character hygiene.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", "scratch", ".tmp", ".worktrees", "node_modules", "__pycache__"}

TOKEN_CEILINGS = {
    "SKILL.md": 3000.0,
    "references/authorization-and-clean-room.md": 6000.0,
    "references/reconstruction-and-verification.md": 6000.0,
    "references/web-reverse-engineering.md": 6000.0,
}

LINK_RE = re.compile(
    r'(?<!!)\[(?:!\[[^\]]*\]\([^)]+\)|[^\]])*\]\(([^)\s]+)(?:\s+"[^"]*")?\)'
)

CITE_RE = re.compile(
    r"(?:`|\b)((?:src|scripts|docs|native|tests)\/[a-zA-Z0-9_\-\.\/]+\.[a-zA-Z0-9]+"
    r"|package\.json|\.nvmrc|README\.md|AGENTS\.md|CONTRIBUTING\.md):(\d+)(?:-(\d+))?"
)

SNAKE_TOKEN_RE = re.compile(r"`([a-z][a-z0-9]*_[a-z0-9_]+)`")
ANY_BACKTICK_IDENT_RE = re.compile(r"`([a-z][a-z0-9_]+)`")

SCHEMA_KEY_PATTERNS = [
    re.compile(r"^\s*([a-z][a-z0-9_]*)\s*:\s*z\s*(?:\.|\n\s*\.)", re.MULTILINE),
    re.compile(
        r"^\s*([a-z][a-z0-9_]*)\s*:\s*[a-zA-Z0-9_]+(?:Schema|InputSchema|ControlsSchema)",
        re.MULTILINE,
    ),
    re.compile(
        r"^\s*(?:readonly\s+)?([a-z][a-z0-9_]*)\s*(?:\?|\!)?\s*:\s*[a-zA-Z0-9_\[\]\<\>\"\']",
        re.MULTILINE,
    ),
    re.compile(r'[\'"]([a-z][a-z0-9_]+)[\'"]\s*:', re.MULTILINE),
    re.compile(r'generic\(\s*["\']([a-z][a-z0-9_]+)["\']\s*\)', re.MULTILINE),
    re.compile(r'[\'"]([a-z][a-z0-9_]+)[\'"]\s*(?:,|\)|\])', re.MULTILINE),
]

TOOL_INPUT_KEYS: dict[str, set[str]] = {
    "analyze_javascript_application": {
        "input_path", "format", "integrity_policy", "source_paths", "detail", "view",
        "max_heap_mb", "analysis_timeout_ms", "total_analysis_timeout_ms",
        "semantic_precision", "max_semantic_nodes", "max_semantic_nodes_per_file",
        "max_semantic_unknowns", "max_semantic_unknowns_per_file",
    },
    "analyze_web_bundle": {
        "cdp_endpoint", "target_id", "allowed_origins", "discovery_timeout_ms",
        "command_timeout_ms", "observation_ms", "include_accessibility_text",
        "include_console_text", "include_json_body_shapes", "include_websocket_shapes",
        "include_storage_keys", "include_storage_fingerprints", "include_script_sources",
        "fetch_source_maps", "semantic_precision", "source_map_limits", "max_heap_mb",
        "analysis_timeout_ms", "total_analysis_timeout_ms", "detail", "view",
    },
    "binary_session": {"detail", "refresh_candidates"},
    "capture_browser_scenario": {
        "browser", "start_url", "actions", "storage", "secrets", "capture",
        "environment", "command_timeout_ms", "detail",
    },
    "capture_electron_scenario": {
        "executable_path", "application_path", "application_root", "args", "actions",
    },
    "close_binary": {"snapshot_path", "overwrite"},
    "compare_application_versions": {
        "left", "right", "left_native_observations", "right_native_observations",
    },
    "compare_artifacts": {"left", "right"},
    "compare_functions": {"left", "right"},
    "compare_process_captures": {"left", "right", "trace_spec"},
    "compare_static_and_observed_endpoints": {
        "application", "capture", "origin", "view", "detail",
    },
    "compare_web_screenshots": {"before", "after", "channel_threshold"},
    "export_environment_bundle": {
        "source", "output_directory", "name", "package_tarball", "dry_run", "template_rules",
    },
    "export_evidence_bundle": {"path", "overwrite"},
    "export_web_scripts": {"capture_path", "output_directory"},
    "inspect_analysis_view": {"source", "view"},
    "inspect_artifact": {"detail", "occurrence_id"},
    "inspect_electron_fuses": {"executable_path", "path"},
    "inspect_electron_page": {
        "cdp_endpoint", "target_id", "include_script_sources", "observation_ms", "command_timeout_ms",
    },
    "inspect_web_network_capture": {
        "capture_path", "format", "record_ordinals", "max_input_bytes", "max_reply_bytes",
        "max_nesting_depth", "protobuf", "sensitive_values", "capture_timeout_ms", "detail",
    },
    "inspect_web_page": {
        "cdp_endpoint", "allowed_origins", "discovery_timeout_ms", "target_id",
        "command_timeout_ms", "observation_ms", "include_accessibility_text",
        "include_console_text", "include_json_body_shapes", "include_websocket_shapes",
        "include_storage_keys", "include_storage_fingerprints", "include_script_sources",
    },
    "list_browser_targets": {"cdp_endpoint", "allowed_origins", "discovery_timeout_ms"},
    "list_electron_targets": {"cdp_endpoint"},
    "list_javascript_runtime_targets": {"inspector_endpoint"},
    "observe_javascript_runtime": {"inspector_endpoint", "target_id", "observation_ms"},
    "observe_web_session": {
        "cdp_endpoint", "allowed_origins", "discovery_timeout_ms", "target_id",
        "observation_ms", "command_timeout_ms",
    },
    "open_binary": {
        "path", "provider_id", "format", "architecture", "entry_point",
        "snapshot_path", "flash_offset", "partition_table_offset",
    },
    "recover_javascript_sources": {
        "path", "output_directory", "additional_paths", "extraction_mode", "rewrite_level",
    },
    "reconcile_javascript_runtime": {"application", "runtime_observations"},
    "reset_investigation": {"save_path"},
    "start_gdb_session": {"path", "args"},
    "gdb_console": {"command"},
    "start_rizin_debug_session": {"path", "inferior_tty"},
    "rizin_debug_command": {"command"},
    "trace_application_feature": {"application", "query", "detail", "view", "semantic_page"},
    "trace_javascript_semantics": {"application", "query"},
    "trace_web_module_imports": {
        "manifest_path", "script_index", "importer_url", "import_map", "base_url", "path",
    },
    "trace_web_source_location": {
        "manifest_path", "script_index", "source_map", "generated_position",
        "source_map_limits", "decode_timeout_ms", "detail", "view", "path", "url", "views",
    },
    "verify_reconstruction": {"specification"},
}

KNOWN_DOMAIN_TERMS = {
    "node_modules", "package_json", "manifest_json", "main_js", "index_js", "sw_js",
    "claude_code", "claude_desktop", "gemini_cli", "qwen_code", "grok_build", "grok_bot",
    "copilot_cli", "app_task_draft", "evidence_id", "parent_evidence_id", "sha256",
}

GENERIC_TABLE_TERMS = {
    "evidence_id", "parent_evidence_id", "sha256", "prefixed_digest",
    "format", "detail", "view", "source",
}

FORBIDDEN_FILENAMES = {"cookies.json"}
FORBIDDEN_EXTENSIONS = {".har", ".saz"}

SECRET_PATTERNS = [
    ("GitHub PAT", re.compile(r"\b(?:ghp|gho|ghu|ghs)_[A-Za-z0-9]{20,}\b")),
    ("GitHub Fine-Grained PAT", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("OpenAI/Anthropic Key", re.compile(r"\bsk-(?:proj-|ant-)?[A-Za-z0-9_-]{20,}\b")),
    ("AWS Access Key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private Key Header", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
]

INVISIBLE_CHARS_RE = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff]")


def _iter_repo_files(repo_root: Path, suffix: str | None = None) -> list[Path]:
    """Walk repo_root skipping ignored directories."""
    results: list[Path] = []
    for root, dirs, files in os.walk(repo_root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            if suffix is None or name.endswith(suffix):
                results.append(Path(root) / name)
    return results


def estimate_tokens(text: str) -> float:
    """Estimate token count using max(utf8_bytes, char_count) / 4.0."""
    utf8_bytes = len(text.encode("utf-8"))
    char_count = len(text)
    return max(utf8_bytes, char_count) / 4.0


def check_token_budgets(repo_root: Path) -> dict:
    """Validate token ceilings for SKILL.md and authored primary references."""
    skill_dir = repo_root / "reverse-engineer-web"
    measured: dict[str, float] = {}
    violations: list[str] = []

    for rel, limit in TOKEN_CEILINGS.items():
        path = skill_dir / rel
        if not path.is_file():
            violations.append(f"Missing budgeted file: reverse-engineer-web/{rel}")
            continue
        est = round(estimate_tokens(path.read_text(encoding="utf-8")), 2)
        measured[rel] = est
        if est > limit:
            violations.append(
                f"reverse-engineer-web/{rel}: {est} est. tokens exceeds limit {limit}"
            )

    return {
        "passed": len(violations) == 0,
        "files": measured,
        "violations": violations,
    }


def check_markdown_links(repo_root: Path) -> dict:
    """Verify all relative links across repository Markdown files resolve on disk."""
    checked = 0
    broken: list[str] = []

    for md_path in _iter_repo_files(repo_root, ".md"):
        rel = md_path.relative_to(repo_root).as_posix()
        fence_char: str | None = None
        for line_no, line in enumerate(md_path.read_text(encoding="utf-8").splitlines(), 1):
            stripped = line.strip()
            if fence_char is None:
                if stripped.startswith("```"):
                    fence_char = "`"
                    continue
                if stripped.startswith("~~~"):
                    fence_char = "~"
                    continue
            else:
                if (fence_char == "`" and stripped.startswith("```")) or (
                    fence_char == "~" and stripped.startswith("~~~")
                ):
                    fence_char = None
                continue
            scan_line = re.sub(r"`[^`]*`", "", line)
            for match in LINK_RE.finditer(scan_line):
                target = match.group(1)
                if target.startswith(("http://", "https://", "mailto:", "#", "file://", "sidecar://")):
                    continue
                clean_target = target.split("#", 1)[0]
                if not clean_target:
                    continue
                checked += 1
                resolved = (md_path.parent / clean_target).resolve()
                if not resolved.exists():
                    broken.append(f"{rel}:{line_no} -> {target}")

    return {"passed": len(broken) == 0, "checked": checked, "broken": broken}


def check_rea_citations(repo_root: Path, rea_repo: Path) -> dict:
    """Verify all path:line citations to rea-readonly resolve to valid file and lines."""
    if not rea_repo.is_dir():
        return {
            "passed": False,
            "checked": 0,
            "invalid": [f"Missing rea-readonly directory: {rea_repo}"],
        }

    checked = 0
    invalid: list[str] = []

    for md_path in _iter_repo_files(repo_root, ".md"):
        rel = md_path.relative_to(repo_root).as_posix()
        for line_no, line in enumerate(md_path.read_text(encoding="utf-8").splitlines(), 1):
            for match in CITE_RE.finditer(line):
                checked += 1
                file_rel = match.group(1)
                start_line = int(match.group(2))
                end_line = int(match.group(3)) if match.group(3) else start_line
                target = rea_repo / file_rel
                if not target.is_file():
                    invalid.append(f"{rel}:{line_no} -> {file_rel}:{start_line} (FILE NOT FOUND)")
                    continue
                target_lines = target.read_text(encoding="utf-8", errors="ignore").splitlines()
                if start_line < 1 or end_line < start_line or end_line > len(target_lines):
                    invalid.append(
                        f"{rel}:{line_no} -> {file_rel}:{start_line}"
                        f" (LINE OUT OF RANGE max {len(target_lines)})"
                    )

    return {"passed": len(invalid) == 0, "checked": checked, "invalid": invalid}


def _load_rea_schema_inventory(rea_repo: Path) -> tuple[set[str], set[str]]:
    """Extract schema keys and registered tool names from rea-readonly/src."""
    any_schema_keys: set[str] = set()
    src_dir = rea_repo / "src"
    for ts_path in src_dir.rglob("*.ts"):
        text = ts_path.read_text(encoding="utf-8", errors="ignore")
        for pat in SCHEMA_KEY_PATTERNS:
            for match in pat.finditer(text):
                any_schema_keys.add(match.group(1))

    registered_tools = set(TOOL_INPUT_KEYS.keys())
    effects_file = src_dir / "contracts" / "toolEffects.ts"
    if effects_file.is_file():
        effect_re = re.compile(
            r"^\s*([a-zA-Z0-9_]+):\s*(?:effects|evidence|browserEvidence|toolEffects|operationEffects)"
        )
        for line in effects_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            match = effect_re.match(line)
            if match:
                registered_tools.add(match.group(1))

    contracts_dir = src_dir / "contracts"
    if contracts_dir.is_dir():
        for cf in contracts_dir.rglob("*.ts"):
            content = cf.read_text(encoding="utf-8", errors="ignore")
            for match in re.finditer(r'name:\s*["\']([a-zA-Z0-9_]+)["\']', content):
                registered_tools.add(match.group(1))
            for match in re.finditer(r'(?:session|artifact)\(\s*["\']([a-zA-Z0-9_]+)["\']', content):
                registered_tools.add(match.group(1))

    return any_schema_keys, registered_tools


def check_rea_schema_truth(repo_root: Path, rea_repo: Path) -> dict:
    """Validate backticked snake_case identifiers against rea-readonly/src schemas."""
    if not (rea_repo / "src").is_dir():
        return {
            "passed": False,
            "test1Failures": 1,
            "test2Failures": 0,
            "failures": [f"Missing rea-readonly/src directory: {rea_repo / 'src'}"],
        }

    any_schema_keys, registered_tools = _load_rea_schema_inventory(rea_repo)
    test1_failures: list[str] = []
    test2_failures: list[str] = []

    for md_path in _iter_repo_files(repo_root, ".md"):
        rel = md_path.relative_to(repo_root).as_posix()
        for line_no, line in enumerate(md_path.read_text(encoding="utf-8").splitlines(), 1):
            tools_on_line = [
                t for t in ANY_BACKTICK_IDENT_RE.findall(line) if t in registered_tools
            ]
            for tok in SNAKE_TOKEN_RE.findall(line):
                if tok in registered_tools:
                    continue
                if tok not in any_schema_keys and tok not in KNOWN_DOMAIN_TERMS:
                    test1_failures.append(f"[Test 1] {rel}:{line_no} -> `{tok}` not in src schemas")
                if line.strip().startswith("|") and tools_on_line:
                    valid_for_tool = tok in GENERIC_TABLE_TERMS or any(
                        tok in TOOL_INPUT_KEYS.get(tool, set()) for tool in tools_on_line
                    )
                    if not valid_for_tool:
                        tools_joined = ",".join(tools_on_line)
                        test2_failures.append(
                            f"[Test 2] {rel}:{line_no} -> `{tok}` not in `{tools_joined}` schema"
                        )

    all_failures = test1_failures + test2_failures
    return {
        "passed": len(all_failures) == 0,
        "test1Failures": len(test1_failures),
        "test2Failures": len(test2_failures),
        "failures": all_failures,
    }


def check_hygiene_and_secrets(repo_root: Path) -> dict:
    """Scan repo for forbidden artifacts, secret patterns, and invisible/bidi characters."""
    findings: list[str] = []

    for file_path in _iter_repo_files(repo_root):
        rel = file_path.relative_to(repo_root).as_posix()
        name = file_path.name
        if (name == ".env" or name.startswith(".env.")) and name != ".env.example":
            findings.append(f"Forbidden environment file present: {rel}")
        if name in FORBIDDEN_FILENAMES or file_path.suffix.lower() in FORBIDDEN_EXTENSIONS:
            findings.append(f"Forbidden capture/session artifact present: {rel}")

        if file_path.suffix.lower() in {".md", ".js", ".py", ".json", ".yml", ".yaml", ".txt"}:
            text = file_path.read_text(encoding="utf-8", errors="ignore")
            for line_no, line in enumerate(text.splitlines(), 1):
                for label, pat in SECRET_PATTERNS:
                    if pat.search(line):
                        findings.append(f"Potential secret ({label}) at {rel}:{line_no}")
                if INVISIBLE_CHARS_RE.search(line):
                    findings.append(
                        f"Invisible/bidi Unicode character at {rel}:{line_no}"
                    )

    return {"passed": len(findings) == 0, "findings": findings}


def run_validation(repo_root: Path, rea_repo: Path) -> dict:
    """Run all five validation suites and return the structured report."""
    checks = {
        "tokenBudgets": check_token_budgets(repo_root),
        "markdownLinks": check_markdown_links(repo_root),
        "reaCitations": check_rea_citations(repo_root, rea_repo),
        "reaSchemaTruth": check_rea_schema_truth(repo_root, rea_repo),
        "hygieneAndSecrets": check_hygiene_and_secrets(repo_root),
    }
    passed = all(c["passed"] for c in checks.values())
    return {"passed": passed, "checks": checks}


def _print_human_report(report: dict) -> None:
    """Print concise human-readable diagnostics to stdout."""
    checks = report["checks"]
    tb = checks["tokenBudgets"]
    print(f"[{'PASS' if tb['passed'] else 'FAIL'}] tokenBudgets: {tb['files']}")
    for msg in tb.get("violations", []):
        print(f"  - {msg}")

    ml = checks["markdownLinks"]
    print(f"[{'PASS' if ml['passed'] else 'FAIL'}] markdownLinks: checked={ml['checked']} broken={len(ml['broken'])}")
    for msg in ml["broken"]:
        print(f"  - {msg}")

    rc = checks["reaCitations"]
    print(f"[{'PASS' if rc['passed'] else 'FAIL'}] reaCitations: checked={rc['checked']} invalid={len(rc['invalid'])}")
    for msg in rc["invalid"]:
        print(f"  - {msg}")

    st = checks["reaSchemaTruth"]
    print(
        f"[{'PASS' if st['passed'] else 'FAIL'}] reaSchemaTruth: "
        f"test1Failures={st['test1Failures']} test2Failures={st['test2Failures']}"
    )
    for msg in st.get("failures", []):
        print(f"  - {msg}")

    hs = checks["hygieneAndSecrets"]
    print(f"[{'PASS' if hs['passed'] else 'FAIL'}] hygieneAndSecrets: findings={len(hs['findings'])}")
    for msg in hs["findings"]:
        print(f"  - {msg}")


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for validate_skill.py."""
    default_repo = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Validate rea-web-skill contracts.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    parser.add_argument("--repo-root", type=Path, default=default_repo)
    parser.add_argument("--rea-repo", type=Path, default=default_repo.parent / "rea-readonly")
    args = parser.parse_args(argv)

    report = run_validation(args.repo_root.resolve(), args.rea_repo.resolve())
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        _print_human_report(report)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
