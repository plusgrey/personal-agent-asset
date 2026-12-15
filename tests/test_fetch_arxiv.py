from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class FetchArxivTests(unittest.TestCase):
    def test_tex_processing_stays_inside_the_source_directory(self) -> None:
        for locale in ("en", "zh_cn"):
            with self.subTest(locale=locale), tempfile.TemporaryDirectory() as temp:
                script = ROOT / "skills" / locale / "researching" / "scripts" / "fetch_arxiv.py"
                spec = importlib.util.spec_from_file_location(f"fetch_arxiv_{locale}", script)
                fetch = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(fetch)

                workspace = Path(temp).resolve()
                source = workspace / "source"
                (source / "sections").mkdir(parents=True)
                sibling = workspace / "source-neighbor"
                sibling.mkdir()
                external = sibling / "unrelated.tex"
                external.write_text("\\documentclass{article}\nOutside fixture\n", encoding="utf-8")
                link = source / "linked.tex"
                link.symlink_to(external)
                self.assertIsNone(fetch.find_main_tex(source))
                self.assertIsNone(fetch.resolve_source_file(external, source))

                main = source / "main.tex"
                main.write_text(
                    "\\documentclass{article}\n\\input{sections/body}\n\\input{linked}\n",
                    encoding="utf-8",
                )
                (source / "sections" / "body.tex").write_text("\\input{detail}", encoding="utf-8")
                (source / "sections" / "detail.tex").write_text("Paper content", encoding="utf-8")

                self.assertEqual(main, fetch.find_main_tex(source))
                rendered = fetch.inline_inputs(main, source)
                self.assertIn("Paper content", rendered)
                self.assertNotIn("Outside fixture", rendered)
                self.assertEqual("", fetch.inline_inputs(link, source))
