import json

import pytest

from backend.app.rag.crawler import (
    _get_with_retry,
    _markdown_frontmatter,
    document_type_for,
    extract_article,
    verify_snapshot,
)
from backend.app.rag.models import DocumentType


def test_extract_article_preserves_headings_and_drops_navigation() -> None:
    html = """
    <html><body>
      <nav>Site navigation</nav>
      <main>
        <h1>BGP configuration</h1>
        <h2 id="limits">Route limits</h2>
        <p>A Socket accepts 1024 routes.</p>
        <img src="https://cdn.example.com/figure.png?sv=secret&sig=token" alt="Figure">
        <button>Feedback</button>
      </main>
    </body></html>
    """

    title, markdown = extract_article(html)

    assert title == "BGP configuration"
    assert "# BGP configuration" in markdown
    assert "## Route limits" in markdown
    assert "Site navigation" not in markdown
    assert "Feedback" not in markdown
    assert "sv=secret" not in markdown
    assert "https://cdn.example.com/figure.png" in markdown


def test_document_type_uses_deterministic_slug_rules() -> None:
    assert (
        document_type_for("xops-network-playbook-ipsec-phase2-failure", "IPsec")
        is DocumentType.TROUBLESHOOTING
    )
    assert (
        document_type_for("configuring-bgp-neighbors", "BGP")
        is DocumentType.CONFIGURATION
    )


def test_snapshot_verification_detects_tampered_content(tmp_path) -> None:
    snapshot = tmp_path / "snapshot"
    articles = snapshot / "articles"
    articles.mkdir(parents=True)
    content = "# BGP\n\nOriginal content."
    content_path = articles / "bgp.md"
    content_path.write_text(content, encoding="utf-8")
    manifest = {
        "snapshot_id": "sample",
        "created_at": "2026-12-11T00:00:00Z",
        "source": "https://knowledge.catonetworks.com/",
        "articles": [
            {
                "article_id": "bgp",
                "article_title": "BGP",
                "source_type": "public_kb",
                "document_type": "reference",
                "source_url": "https://knowledge.catonetworks.com/docs/bgp",
                "source_path": None,
                "language": "en",
                "snapshot_id": "sample",
                "content_hash": "0" * 64,
                "content_path": "articles/bgp.md",
            }
        ],
        "failures": [],
    }
    (snapshot / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

    with pytest.raises(ValueError, match="content hash mismatch"):
        verify_snapshot(snapshot)


def test_crawler_retries_retryable_http_status(monkeypatch) -> None:
    class Response:
        def __init__(self, status_code: int) -> None:
            self.status_code = status_code
            self.headers = {}
            self.request = None

    class Client:
        def __init__(self) -> None:
            self.calls = 0

        def get(self, url: str) -> Response:
            self.calls += 1
            return Response(503 if self.calls == 1 else 200)

    sleeps: list[float] = []
    monkeypatch.setattr("backend.app.rag.crawler.time.sleep", sleeps.append)
    client = Client()

    response = _get_with_retry(client, "https://example.com/article")

    assert response.status_code == 200
    assert client.calls == 2
    assert sleeps == [1]


def test_markdown_frontmatter_identifies_index_pages() -> None:
    metadata = _markdown_frontmatter(
        '---\ntitle: "BGP"\nslug: "bgp"\ntype: "index"\n---\n\n# BGP'
    )

    assert metadata["type"] == "index"

