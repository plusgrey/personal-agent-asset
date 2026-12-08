"""Read-only access to arXiv paper metadata."""
from __future__ import annotations

import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

API_URL = "https://export.arxiv.org/api/query"
DEFAULT_QUERY = (
    'cat:q-fin.* OR ((cat:cs.AI OR cat:cs.CL OR cat:cs.LG OR cat:cs.MA OR cat:cs.SE) '
    'AND (ti:agent OR ti:agents OR ti:agentic OR ti:"tool use"))'
)
NAMESPACES = {"atom": "http://www.w3.org/2005/Atom"}
ID_PATTERN = re.compile(r"(\d{4}\.\d{4,5}|[a-z][a-z0-9.-]*/\d{7})(?:v\d+)?", re.IGNORECASE | re.ASCII)


@dataclass(frozen=True)
class Paper:
    id: str
    title: str
    abstract: str
    published: datetime
    categories: tuple[str, ...]

    @property
    def url(self) -> str:
        return f"https://arxiv.org/abs/{self.id}"


def normalize_id(value: str) -> str:
    value = re.sub(r"^(?:arxiv:\s*|https?://(?:(?:www|export)\.)?arxiv\.org/abs/)", "", value.strip(), flags=re.I)
    match = ID_PATTERN.fullmatch(value)
    if not match:
        raise ValueError(f"invalid arXiv ID: {value!r}")
    return match.group(1).lower()


def _query(params: dict[str, str]) -> list[Paper]:
    url = f"{API_URL}?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(url, headers={"User-Agent": "personal-agent-asset/research-radar"})
    max_bytes = 2 * 1024 * 1024
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            feed = response.read(max_bytes + 1)
    except (TimeoutError, urllib.error.URLError) as exc:
        raise RuntimeError(f"arXiv request failed: {exc}") from exc
    if len(feed) > max_bytes:
        raise RuntimeError("arXiv feed exceeded 2 MiB")
    try:
        root = ET.fromstring(feed)
    except ET.ParseError as exc:
        raise RuntimeError("invalid arXiv Atom feed") from exc
    if root.tag != f"{{{NAMESPACES['atom']}}}feed":
        raise RuntimeError("expected an arXiv Atom feed")

    papers = []
    for entry in root.findall("atom:entry", NAMESPACES):
        raw_id = entry.findtext("atom:id", "", NAMESPACES)
        title = " ".join(entry.findtext("atom:title", "", NAMESPACES).split())
        if "/api/errors" in raw_id:
            raise RuntimeError("arXiv rejected the search or paper ID")
        try:
            paper_id = normalize_id(raw_id)
            published = datetime.fromisoformat(entry.findtext("atom:published", "", NAMESPACES).replace("Z", "+00:00"))
        except ValueError:
            continue
        abstract = " ".join(entry.findtext("atom:summary", "", NAMESPACES).split())
        if title and abstract and published.tzinfo is not None:
            categories = tuple(category.get("term", "") for category in entry.findall("atom:category", NAMESPACES))
            papers.append(Paper(paper_id, title, abstract, published, categories))
    return papers


def fetch_recent(query: str | None = None, *, now: datetime | None = None) -> list[Paper]:
    now = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    start = now - timedelta(days=14)
    period = f"{start:%Y%m%d%H%M} TO {now:%Y%m%d%H%M}"
    papers = _query({
        "search_query": f"({query or DEFAULT_QUERY}) AND submittedDate:[{period}]",
        "sortBy": "submittedDate",
        "sortOrder": "descending",
        "max_results": "40",
    })
    unique = {}
    for paper in papers:
        if start <= paper.published <= now:
            unique.setdefault(paper.id, paper)
    return list(unique.values())


def fetch_paper(value: str) -> Paper:
    paper_id = normalize_id(value)
    for paper in _query({"id_list": paper_id, "max_results": "1"}):
        if paper.id == paper_id:
            return paper
    raise ValueError(f"paper not found on arXiv: {paper_id}")
