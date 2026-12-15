from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "scripts" / "pi-assistant.sh"
INSTALLER = ROOT / "install.sh"


class PiAdapterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.agent_dir = self.workspace / "custom agent dir"
        bin_dir = self.workspace / "bin"
        bin_dir.mkdir()
        pi = bin_dir / "pi"
        pi.write_text('#!/bin/sh\nprintf "%s\\n" "$PWD" "$@"\n', encoding="utf-8")
        pi.chmod(0o755)
        self.env = dict(os.environ, HOME=str(self.workspace), PI_CODING_AGENT_DIR=str(self.agent_dir))
        self.env["PATH"] = f"{bin_dir}{os.pathsep}{os.defpath}"

    def run_script(self, path: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([str(path), *args], cwd=self.workspace, env=self.env, capture_output=True, text=True)

    def test_launch_defaults_to_read_tools_and_keeps_the_working_directory(self) -> None:
        result = self.run_script(LAUNCHER)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(
            [str(self.workspace), "--no-skills", "--skill", str(ROOT / "skills" / "en"),
             "--no-extensions", "--no-mcp", "--tools", "read,grep,find,ls"],
            result.stdout.splitlines(),
        )

    def test_work_mode_changes_locale_and_preserves_pi_arguments(self) -> None:
        result = self.run_script(LAUNCHER, "--lang", "zh_cn", "--work", "--", "--model", "openai/model", "one prompt")
        self.assertEqual(0, result.returncode, result.stderr)
        args = result.stdout.splitlines()
        self.assertEqual(str(ROOT / "skills" / "zh_cn"), args[args.index("--skill") + 1])
        self.assertEqual("read,grep,find,ls,edit,write,bash", args[args.index("--tools") + 1])
        self.assertEqual(["--model", "openai/model", "one prompt"], args[-3:])

    def test_install_and_uninstall_only_manage_skills_and_instructions(self) -> None:
        self.agent_dir.mkdir()
        private = self.agent_dir / "auth.json"
        private.write_text("{}\n", encoding="utf-8")
        instructions = self.agent_dir / "AGENTS.md"
        instructions.write_text("Existing instructions\n", encoding="utf-8")

        install = self.run_script(INSTALLER, "--lang", "zh_cn", "pi")
        self.assertEqual(0, install.returncode, install.stderr)
        assistant = self.agent_dir / "skills" / "assistant"
        self.assertTrue(assistant.is_symlink())
        self.assertEqual(ROOT / "skills" / "zh_cn" / "assistant", assistant.resolve())
        self.assertTrue(instructions.is_symlink())
        self.assertEqual(ROOT / "AGENTS.md", instructions.resolve())
        backup, = self.agent_dir.glob("AGENTS.md.bak.*")
        self.assertEqual("Existing instructions\n", backup.read_text(encoding="utf-8"))

        obsolete = assistant.with_name("retired-skill")
        obsolete.symlink_to(ROOT / "skills" / "en" / obsolete.name)
        uninstall = self.run_script(INSTALLER, "--uninstall", "pi")
        self.assertEqual(0, uninstall.returncode, uninstall.stderr)
        self.assertFalse(assistant.is_symlink())
        self.assertFalse(obsolete.is_symlink())
        self.assertFalse(instructions.is_symlink())
        self.assertEqual("{}\n", private.read_text(encoding="utf-8"))
        self.assertTrue(backup.is_file())

    def test_upgrade_prunes_only_obsolete_repo_skill_links(self) -> None:
        skills = self.agent_dir / "skills"
        skills.mkdir(parents=True)
        obsolete = skills / "personal-assistant"
        obsolete.symlink_to(ROOT / "skills" / "en" / obsolete.name)
        coding = skills / "coding"
        coding.symlink_to(ROOT / "skills" / "en" / "coding")
        custom = skills / "custom-skill"
        custom.mkdir()
        external = skills / "external-skill"
        external.symlink_to(self.workspace / "external-skill")
        alias = skills / "custom-alias"
        alias.symlink_to(ROOT / "skills" / "en" / "coding")

        preview = self.run_script(INSTALLER, "--dry-run", "--lang", "zh_cn", "pi")
        self.assertEqual(0, preview.returncode, preview.stderr)
        self.assertIn(f"[dry-run] rm {obsolete}", preview.stdout)
        self.assertTrue(obsolete.is_symlink())
        self.assertFalse((skills / "assistant").is_symlink())

        upgrade = self.run_script(INSTALLER, "--lang", "zh_cn", "pi")
        self.assertEqual(0, upgrade.returncode, upgrade.stderr)
        self.assertFalse(obsolete.is_symlink())
        self.assertEqual(ROOT / "skills" / "zh_cn" / "assistant", (skills / "assistant").resolve())
        self.assertEqual(ROOT / "skills" / "zh_cn" / "coding", coding.resolve())
        self.assertTrue(custom.is_dir())
        self.assertEqual(self.workspace / "external-skill", external.readlink())
        self.assertEqual(ROOT / "skills" / "en" / "coding", alias.readlink())

    def test_dry_run_does_not_create_the_agent_directory(self) -> None:
        result = self.run_script(INSTALLER, "--dry-run", "pi")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("[dry-run]", result.stdout)
        self.assertFalse(self.agent_dir.exists())
