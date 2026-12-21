"""Unit and integration tests for the NIEVO multi-AI directive generator."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

import generate_directives as gen


class GenerateDirectivesTests(unittest.TestCase):
    """Verify rendering, check mode, consumer mode, and custom rule preservation."""

    def test_self_repo_matches_all_eight_tracked_files(self) -> None:
        """All 8 directive files in Nievo-AI must match the canonical template."""
        repo_root = Path(__file__).resolve().parents[4]
        drifted = gen.sync_directives(root=repo_root, mode="self", check_only=True)
        self.assertEqual(drifted, [])

    def test_generate_and_check_in_self_and_consumer_modes(self) -> None:
        """Generator writes all 8 files in self and consumer modes and passes --check."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            updated = gen.sync_directives(root=root, mode="self", check_only=False)
            self.assertEqual(len(updated), 8)
            self.assertEqual(gen.main(["--root", str(root), "--mode", "self", "--check"]), 0)

            agents_text = (root / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("[manifest/agents/agents.yaml](manifest/agents/agents.yaml)", agents_text)

            # Simulate consumer project by creating Nievo-AI submodule directory
            (root / "Nievo-AI").mkdir()
            self.assertEqual(gen.resolve_mode(root, "auto"), "consumer")
            self.assertEqual(gen.main(["--root", str(root), "--check"]), 1)

            self.assertEqual(gen.main(["--root", str(root)]), 0)
            self.assertEqual(gen.main(["--root", str(root), "--check"]), 0)

            cursor_text = (root / ".cursor/rules/nievo-rules.mdc").read_text(encoding="utf-8")
            self.assertIn("alwaysApply: true", cursor_text)
            self.assertIn(
                "[Nievo-AI/manifest/agents/agents.yaml](../../Nievo-AI/manifest/agents/agents.yaml)",
                cursor_text,
            )

    def test_preserves_custom_project_rules_marker(self) -> None:
        """Custom rules below CUSTOM_PROJECT_RULES survive regeneration and --check."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            gen.sync_directives(root=root, mode="consumer", check_only=False)

            claude_path = root / "CLAUDE.md"
            custom_block = (
                f"\n{gen.CUSTOM_RULES_MARKER}\n\n"
                "## Regras Específicas deste Projeto\n\n"
                "- Rodar testes de domínio financeiro antes do build.\n"
            )
            claude_path.write_text(
                claude_path.read_text(encoding="utf-8") + custom_block,
                encoding="utf-8",
            )

            self.assertEqual(gen.sync_directives(root=root, mode="consumer", check_only=True), [])
            gen.sync_directives(root=root, mode="consumer", check_only=False)
            regenerated = claude_path.read_text(encoding="utf-8")
            self.assertIn(gen.CUSTOM_RULES_MARKER, regenerated)
            self.assertIn("Rodar testes de domínio financeiro antes do build.", regenerated)

    def test_error_handling_for_missing_root_or_template(self) -> None:
        """CLI returns exit code 2 when root or template path does not exist."""
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "does-not-exist"
            self.assertEqual(gen.main(["--root", str(missing)]), 2)
            self.assertEqual(
                gen.main(["--root", tmp, "--template", str(missing / "directive.template.md")]),
                2,
            )


if __name__ == "__main__":
    unittest.main()
