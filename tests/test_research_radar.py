from __future__ import annotations

import json
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timezone
from io import BytesIO, StringIO
from pathlib import Path
from unittest.mock import Mock, patch
from urllib.parse import parse_qs, urlsplit

from automations.arxiv import fetch_paper, fetch_recent
from automations.config import Config
from automations.research_radar import Preferences
from automations.run import main
from automations.tasks import run_task

NOW = datetime(2026, 12, 8, 12, tzinfo=timezone.utc)
FEED = Path(__file__).parent / "fixtures" / "arxiv_atom.xml"
PAPER_ID = "2611.01001"
SECOND_ID = "2611.01002"


def response() -> BytesIO:
    return BytesIO(FEED.read_bytes())


def suggestion(paper_id: str = PAPER_ID) -> dict[str, str]:
    return {"id": paper_id, "why": "Relevant cost model", "limitation": "Simulation only", "next_step": "Read the assumptions"}


class ArxivTests(unittest.TestCase):
    @patch("automations.arxiv.urllib.request.urlopen")
    def test_search_filters_dates_and_deduplicates_paper_versions(self, urlopen: Mock) -> None:
        urlopen.return_value = response()
        papers = fetch_recent("cat:q-fin.TR", now=NOW)
        self.assertEqual([PAPER_ID, SECOND_ID], [paper.id for paper in papers])
        self.assertEqual("Market impact at short horizons", papers[0].title)
        self.assertEqual(f"https://arxiv.org/abs/{PAPER_ID}", papers[0].url)
        request = urlsplit(urlopen.call_args.args[0].full_url)
        self.assertEqual("export.arxiv.org", request.hostname)
        self.assertEqual("https", request.scheme)
        self.assertEqual(
            ["(cat:q-fin.TR) AND submittedDate:[202611241200 TO 202612081200]"],
            parse_qs(request.query)["search_query"],
        )

    @patch("automations.arxiv.urllib.request.urlopen")
    def test_lookup_accepts_an_arxiv_url_and_uses_the_base_id(self, urlopen: Mock) -> None:
        urlopen.return_value = response()
        paper = fetch_paper(f"https://arxiv.org/abs/{PAPER_ID}v2")
        self.assertEqual(PAPER_ID, paper.id)
        request = urlsplit(urlopen.call_args.args[0].full_url)
        self.assertEqual([PAPER_ID], parse_qs(request.query)["id_list"])

    @patch("automations.arxiv.urllib.request.urlopen", side_effect=TimeoutError("timed out"))
    def test_source_timeout_reports_arxiv_error(self, urlopen: Mock) -> None:
        with self.assertRaisesRegex(RuntimeError, "arXiv request failed: timed out"):
            fetch_recent(now=NOW)


class ResearchRadarTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.directory = Path(tmp)
        with patch("automations.arxiv.urllib.request.urlopen", return_value=response()):
            self.papers = fetch_recent(now=NOW)
        self.provider = Mock()
        self.provider.generate.return_value = json.dumps([suggestion()])
        self.notifier = Mock()
        self.fetch_recent = self.enterContext(patch("automations.research_radar.fetch_recent", return_value=self.papers))

    def test_preview_never_uses_the_configured_notifier_or_writes_state(self) -> None:
        config = Config(state_dir=self.directory, dry_run=True, locale="zh_cn")
        with redirect_stdout(StringIO()) as output:
            result = run_task("research-radar", config, self.provider, self.notifier)

        self.assertEqual(1, result["new_items"])
        self.assertIn("\u6765\u6e90", output.getvalue())
        self.assertIn(f"https://arxiv.org/abs/{PAPER_ID}", output.getvalue())
        self.assertFalse(list(self.directory.iterdir()))
        self.notifier.send.assert_not_called()

    def test_delivered_papers_are_not_recommended_again(self) -> None:
        self.fetch_recent.return_value = self.papers[:1]
        config = Config(state_dir=self.directory)
        initial = run_task("research-radar", config, self.provider, self.notifier)
        repeated = run_task("research-radar", config, self.provider, self.notifier)

        self.assertEqual(1, initial["new_items"])
        self.assertEqual(0, repeated["new_items"])
        self.provider.generate.assert_called_once()
        self.notifier.send.assert_called_once()

    def test_invalid_ranking_cannot_notify_or_write_state(self) -> None:
        cases = ([suggestion("2611.99999")], [suggestion(), suggestion()], [suggestion() for _ in range(4)])
        for output in cases:
            with self.subTest(output=output):
                self.provider.generate.return_value = json.dumps(output)
                with self.assertRaises(ValueError):
                    run_task("research-radar", Config(state_dir=self.directory), self.provider, self.notifier)
        self.notifier.send.assert_not_called()
        self.assertFalse(list(self.directory.iterdir()))

    def test_source_error_cannot_generate_notify_or_write_state(self) -> None:
        self.fetch_recent.side_effect = RuntimeError("arXiv request failed: timed out")
        with self.assertRaisesRegex(RuntimeError, "arXiv request failed"):
            run_task("research-radar", Config(state_dir=self.directory), self.provider, self.notifier)
        self.provider.generate.assert_not_called()
        self.notifier.send.assert_not_called()
        self.assertFalse(list(self.directory.iterdir()))

    def test_feedback_and_topics_change_the_next_ranking_context(self) -> None:
        with patch.dict("os.environ", {"AUTOMATION_STATE_DIR": str(self.directory)}), redirect_stdout(StringIO()):
            with patch("automations.run.build_provider") as build_provider:
                with patch("sys.argv", ["run", "research-radar", "--topics", "market impact"]):
                    self.assertEqual(0, main())
                for paper, status in zip(self.papers, ("read", "skip")):
                    with patch("automations.research_radar.fetch_paper", return_value=paper):
                        with patch("sys.argv", ["run", "research-radar", "--feedback", paper.id, status]):
                            self.assertEqual(0, main())
                build_provider.assert_not_called()

        preferences = Preferences.load(self.directory)
        self.assertEqual(["market impact"], preferences.topics)
        run_task("research-radar", Config(state_dir=self.directory), self.provider, self.notifier)
        prompt = self.provider.generate.call_args.args[1]
        context = json.loads(prompt.split("\n\n", 1)[1])
        self.assertEqual(["market impact"], context["topics"])
        self.assertEqual([PAPER_ID], [item["id"] for item in context["candidates"]])
        self.assertEqual("read", context["recent_feedback"][PAPER_ID]["status"])
        self.assertEqual("skip", context["recent_feedback"][SECOND_ID]["status"])
