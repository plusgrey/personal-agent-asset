from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT / "adapters" / "multica" / "export.py"
WORKFLOWS = ("coding", "researching", "organizing")


class MulticaExportTests(unittest.TestCase):
    def run_export(self, output: Path, language: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-B", str(EXPORT), "--output", str(output), "--lang", language],
            cwd=output.parent,
            capture_output=True,
            text=True,
        )

    def test_exports_only_the_three_workflow_skills_in_the_selected_language(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            for language in ("en", "zh_cn"):
                with self.subTest(language=language):
                    output = Path(directory) / language
                    result = self.run_export(output, language)
                    self.assertEqual(0, result.returncode, result.stderr)
                    self.assertEqual({f"{skill}.skill" for skill in WORKFLOWS}, {path.name for path in output.iterdir()})
                    for skill in WORKFLOWS:
                        source = ROOT / "skills" / language / skill / "SKILL.md"
                        with ZipFile(output / f"{skill}.skill") as bundle:
                            self.assertEqual(["SKILL.md"], bundle.namelist())
                            self.assertEqual(source.read_bytes(), bundle.read("SKILL.md"))

    def test_refuses_to_overwrite_an_existing_bundle(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            original = output / "researching.skill"
            original.write_bytes(b"existing bundle")
            result = self.run_export(output, "en")
            self.assertNotEqual(0, result.returncode)
            self.assertIn("bundle already exists", result.stderr)
            self.assertEqual(b"existing bundle", original.read_bytes())
            self.assertEqual([original], list(output.iterdir()))
