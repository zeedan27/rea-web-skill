"""Unit and CLI tests for tools/validate_skill.py."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = REPO_ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))


def _create_minimal_rea_repo(root: Path) -> Path:
    """Create a minimal synthetic rea-readonly checkout for validator tests."""
    rea_dir = root / "rea-readonly"
    contracts_dir = rea_dir / "src" / "contracts"
    domain_dir = rea_dir / "src" / "domain"
    contracts_dir.mkdir(parents=True, exist_ok=True)
    domain_dir.mkdir(parents=True, exist_ok=True)

    (contracts_dir / "toolEffects.ts").write_text(
        'export const toolEffects = {\n  inspect_web_page: browserEvidence("inspect_web_page"),\n};\n',
        encoding="utf-8",
    )
    (contracts_dir / "browserToolContracts.ts").write_text(
        "\n".join(
            [
                'export const listBrowserTargetsTool = {',
                '  name: "list_browser_targets",',
                '  inputSchema: { cdp_endpoint: z.string(), allowed_origins: z.array(z.string()) },',
                "};",
                'export const inspectWebPageTool = {',
                '  name: "inspect_web_page",',
                '  inputSchema: { cdp_endpoint: z.string(), target_id: z.string(), allowed_origins: z.array(z.string()) },',
                "};",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    (domain_dir / "schemas.ts").write_text(
        "\n".join(
            [
                "export const exampleSchema = z.object({",
                "  cdp_endpoint: z.string(),",
                "  target_id: z.string(),",
                "  allowed_origins: z.array(z.string()),",
                "  evidence_id: z.string(),",
                "  parent_evidence_id: z.string(),",
                "});",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return rea_dir


def _create_valid_skill_repo(root: Path) -> Path:
    """Create a minimal valid rea-web-skill repo fixture."""
    repo = root / "rea-web-skill"
    skill_dir = repo / "reverse-engineer-web"
    refs_dir = skill_dir / "references"
    refs_dir.mkdir(parents=True, exist_ok=True)

    (skill_dir / "SKILL.md").write_text(
        "\n".join(
            [
                "---",
                'name: reverse-engineer-web',
                'description: "Authorized web reverse engineering."',
                "---",
                "# Reverse Engineer Web",
                "See [auth](references/authorization-and-clean-room.md) and `src/contracts/browserToolContracts.ts:5`.",
                "Use `inspect_web_page` with `cdp_endpoint`.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    (refs_dir / "authorization-and-clean-room.md").write_text(
        "# Authorization\n\nValid reference.\n",
        encoding="utf-8",
    )
    (refs_dir / "reconstruction-and-verification.md").write_text(
        "# Reconstruction\n\nValid reference.\n",
        encoding="utf-8",
    )
    (refs_dir / "web-reverse-engineering.md").write_text(
        "# Web Guide\n\nValid reference.\n",
        encoding="utf-8",
    )
    (repo / ".env.example").write_text("EXAMPLE_VAR=\n", encoding="utf-8")
    return repo


class ValidateSkillTests(unittest.TestCase):
    """Tests covering all 5 deterministic validation checks and CLI contract."""

    def test_token_budgets_pass_and_fail(self) -> None:
        import validate_skill

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = _create_valid_skill_repo(tmp_path)

            res_ok = validate_skill.check_token_budgets(repo)
            self.assertTrue(res_ok["passed"])
            self.assertLessEqual(res_ok["files"]["SKILL.md"], 3000.0)

            # Multibyte UTF-8 characters (>3000.0 est tokens via UTF-8 byte count)
            (repo / "reverse-engineer-web" / "SKILL.md").write_text(
                "\u2014" * 4001, encoding="utf-8"
            )
            res_skill_fail = validate_skill.check_token_budgets(repo)
            self.assertFalse(res_skill_fail["passed"])
            self.assertGreater(res_skill_fail["files"]["SKILL.md"], 3000.0)

            # Reset SKILL.md and overflow a primary reference (> 6000.0 est tokens)
            (repo / "reverse-engineer-web" / "SKILL.md").write_text("# OK\n", encoding="utf-8")
            (
                repo
                / "reverse-engineer-web"
                / "references"
                / "web-reverse-engineering.md"
            ).write_text("a" * 24001, encoding="utf-8")
            res_ref_fail = validate_skill.check_token_budgets(repo)
            self.assertFalse(res_ref_fail["passed"])
            self.assertGreater(
                res_ref_fail["files"]["references/web-reverse-engineering.md"], 6000.0
            )

    def test_markdown_links_pass_and_detect_broken(self) -> None:
        import validate_skill

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = _create_valid_skill_repo(tmp_path)
            (repo / "reverse-engineer-web" / "LICENSE").write_text("MIT\n", encoding="utf-8")
            (repo / "README.md").write_text(
                "\n".join(
                    [
                        "[![License](https://img.shields.io/badge/L-MIT-blue.svg)](reverse-engineer-web/LICENSE#top)",
                        "[External](https://example.com/missing)",
                        "[Email](mailto:test@example.com)",
                        "```markdown",
                        "[IgnoredInFence](does-not-exist.md)",
                        "```",
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            ok = validate_skill.check_markdown_links(repo)
            self.assertTrue(ok["passed"])
            self.assertEqual(ok["broken"], [])

            (repo / "README.md").write_text(
                "[![Badge](https://img.shields.io/a.svg)](MISSING_LICENSE)\n"
                "See [Broken Guide](reverse-engineer-web/references/nope.md#sec).\n",
                encoding="utf-8",
            )
            bad = validate_skill.check_markdown_links(repo)
            self.assertFalse(bad["passed"])
            self.assertEqual(len(bad["broken"]), 2)

    def test_rea_citations_valid_and_invalid(self) -> None:
        import validate_skill

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = _create_valid_skill_repo(tmp_path)
            rea_repo = _create_minimal_rea_repo(tmp_path)

            ok = validate_skill.check_rea_citations(repo, rea_repo)
            self.assertTrue(ok["passed"])
            self.assertEqual(ok["checked"], 1)
            self.assertEqual(ok["invalid"], [])

            # Missing file and out-of-range line
            (repo / "reverse-engineer-web" / "SKILL.md").write_text(
                "Bad1 `src/contracts/nope.ts:12` and Bad2 `src/contracts/browserToolContracts.ts:999`.\n",
                encoding="utf-8",
            )
            bad = validate_skill.check_rea_citations(repo, rea_repo)
            self.assertFalse(bad["passed"])
            self.assertEqual(len(bad["invalid"]), 2)

            # Missing rea_repo fails loudly
            missing = validate_skill.check_rea_citations(repo, tmp_path / "missing-rea")
            self.assertFalse(missing["passed"])

    def test_rea_schema_truth_test1_and_test2(self) -> None:
        import validate_skill

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = _create_valid_skill_repo(tmp_path)
            rea_repo = _create_minimal_rea_repo(tmp_path)

            ok = validate_skill.check_rea_schema_truth(repo, rea_repo)
            self.assertTrue(ok["passed"])
            self.assertEqual(ok["test1Failures"], 0)
            self.assertEqual(ok["test2Failures"], 0)

            # Test 1 failure: invented snake_case token in backticks
            (repo / "reverse-engineer-web" / "SKILL.md").write_text(
                "Never invent `fake_nonexistent_param`.\n",
                encoding="utf-8",
            )
            fail1 = validate_skill.check_rea_schema_truth(repo, rea_repo)
            self.assertFalse(fail1["passed"])
            self.assertEqual(fail1["test1Failures"], 1)

            # Test 2 failure: real schema key used in table row for tool that does not accept it
            (repo / "reverse-engineer-web" / "SKILL.md").write_text(
                "| `list_browser_targets` | uses `target_id` |\n",
                encoding="utf-8",
            )
            fail2 = validate_skill.check_rea_schema_truth(repo, rea_repo)
            self.assertFalse(fail2["passed"])
            self.assertEqual(fail2["test2Failures"], 1)

    def test_hygiene_and_secrets_detects_env_har_tokens_and_bidi(self) -> None:
        import validate_skill

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = _create_valid_skill_repo(tmp_path)

            clean = validate_skill.check_hygiene_and_secrets(repo)
            self.assertTrue(clean["passed"])
            self.assertEqual(clean["findings"], [])

            # Forbidden sensitive artifacts
            (repo / ".env").write_text("SECRET=1\n", encoding="utf-8")
            (repo / "capture.har").write_text("{}\n", encoding="utf-8")
            (repo / "cookies.json").write_text("[]\n", encoding="utf-8")
            # Synthetic credential string & invisible bidi char inside markdown
            fake_ghp = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"
            (repo / "reverse-engineer-web" / "references" / "authorization-and-clean-room.md").write_text(
                f"Leaked {fake_ghp} and hidden\u202echar\n",
                encoding="utf-8",
            )

            dirty = validate_skill.check_hygiene_and_secrets(repo)
            self.assertFalse(dirty["passed"])
            joined = "\n".join(dirty["findings"])
            self.assertIn(".env", joined)
            self.assertIn("capture.har", joined)
            self.assertIn("cookies.json", joined)
            self.assertIn("secret", joined.lower())
            self.assertIn("invisible", joined.lower())

    def test_cli_json_output_and_exit_codes(self) -> None:
        script = REPO_ROOT / "tools" / "validate_skill.py"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = _create_valid_skill_repo(tmp_path)
            rea_repo = _create_minimal_rea_repo(tmp_path)

            proc_ok = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "--json",
                    "--repo-root",
                    str(repo),
                    "--rea-repo",
                    str(rea_repo),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_ok.returncode, 0, proc_ok.stderr)
            payload = json.loads(proc_ok.stdout)
            self.assertTrue(payload["passed"])
            self.assertEqual(
                set(payload["checks"].keys()),
                {
                    "tokenBudgets",
                    "markdownLinks",
                    "reaCitations",
                    "reaSchemaTruth",
                    "hygieneAndSecrets",
                },
            )

            # Induce failure -> exit 1
            (repo / "cookies.json").write_text("[]", encoding="utf-8")
            proc_fail = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "--json",
                    "--repo-root",
                    str(repo),
                    "--rea-repo",
                    str(rea_repo),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_fail.returncode, 1)
            payload_fail = json.loads(proc_fail.stdout)
            self.assertFalse(payload_fail["passed"])
            self.assertFalse(payload_fail["checks"]["hygieneAndSecrets"]["passed"])

    def test_markdown_links_ignores_tilde_fences_and_inline_code(self) -> None:
        import validate_skill

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = _create_valid_skill_repo(tmp_path)
            (repo / "README.md").write_text(
                "\n".join(
                    [
                        "~~~markdown",
                        "[IgnoredInTildeFence](missing1.md)",
                        "~~~",
                        "Inline example `[IgnoredInInlineCode](missing2.md)` stays ignored.",
                        "Real link [BrokenReal](missing3.md) should fail.",
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            res = validate_skill.check_markdown_links(repo)
            self.assertFalse(res["passed"])
            self.assertEqual(len(res["broken"]), 1)
            self.assertIn("missing3.md", res["broken"][0])

    def test_live_repo_package_layout_and_frontmatter(self) -> None:
        skill_dir = REPO_ROOT / "reverse-engineer-web"
        expected_files = [
            skill_dir / "SKILL.md",
            skill_dir / "LICENSE",
            skill_dir / "NOTICE.md",
            skill_dir / "scripts" / "extract-web-blueprint.js",
            skill_dir / "references" / "android-applications.md",
            skill_dir / "references" / "authorization-and-clean-room.md",
            skill_dir / "references" / "connection-and-recovery.md",
            skill_dir / "references" / "environments.md",
            skill_dir / "references" / "evidence-workflows.md",
            skill_dir / "references" / "javascript-applications.md",
            skill_dir / "references" / "native-and-artifacts.md",
            skill_dir / "references" / "reconstruction-and-verification.md",
            skill_dir / "references" / "routing-native-and-artifacts.md",
            skill_dir / "references" / "runtime-observation.md",
            skill_dir / "references" / "web-reverse-engineering.md",
        ]
        for path in expected_files:
            self.assertTrue(path.is_file(), f"Missing required package file: {path}")

        self.assertEqual(
            (REPO_ROOT / "NOTICE.md").read_bytes(),
            (skill_dir / "NOTICE.md").read_bytes(),
            "Root NOTICE.md and reverse-engineer-web/NOTICE.md must match byte-for-byte",
        )

        skill_text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("name: reverse-engineer-web", skill_text)
        self.assertIn('version: "2"', skill_text)
        self.assertIn("morluto/rea@dbfab4a", skill_text)
        self.assertIn("storytold/craft-anything@v0.6.1", skill_text)


if __name__ == "__main__":
    unittest.main()
