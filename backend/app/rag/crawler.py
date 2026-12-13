from __future__ import annotations

import time
import xml.etree.ElementTree as ET
from collections.abc import Callable
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser

import httpx
from bs4 import BeautifulSoup
from markdownify import markdownify
from pydantic import HttpUrl, ValidationError
import yaml

from backend.app.rag.models import (
    ArticleMetadata,
    DocumentType,
    SnapshotFailure,
    SnapshotManifest,
    SnapshotSkip,
    SourceType,
    sha256_text,
)

SITEMAP_NAMESPACE = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}


@dataclass(frozen=True, slots=True)
class SitemapArticle:
    url: HttpUrl
    last_updated: datetime | None

    @property
    def slug(self) -> str:
        return self.url.path.rstrip("/").rsplit("/", 1)[-1]


def discover_articles(
    base_url: HttpUrl,
    *,
    user_agent: str,
    timeout_seconds: float = 30,
) -> list[SitemapArticle]:
    base = str(base_url).rstrip("/")
    with httpx.Client(
        headers={"User-Agent": user_agent},
        timeout=timeout_seconds,
        follow_redirects=True,
    ) as client:
        robots_url = f"{base}/robots.txt"
        robots_text = client.get(robots_url)
        robots_text.raise_for_status()
        parser = RobotFileParser(robots_url)
        parser.parse(robots_text.text.splitlines())
        if not parser.can_fetch(user_agent, f"{base}/sitemap_index.xml"):
            raise PermissionError(f"{user_agent} is not permitted by {robots_url}")

        sitemap_index = _fetch_xml(client, f"{base}/sitemap_index.xml")
        english_sitemap = _english_sitemap_url(sitemap_index, base)
        sitemap = _fetch_xml(client, english_sitemap)

    articles: list[SitemapArticle] = []
    for node in sitemap.findall("sm:url", SITEMAP_NAMESPACE):
        location = node.findtext("sm:loc", default="", namespaces=SITEMAP_NAMESPACE)
        if "/docs/" not in location:
            continue
        last_modified = node.findtext(
            "sm:lastmod", default="", namespaces=SITEMAP_NAMESPACE
        )
        try:
            articles.append(
                SitemapArticle(
                    url=HttpUrl(location),
                    last_updated=_parse_timestamp(last_modified),
                )
            )
        except ValidationError:
            continue
    return articles


def crawl_sample(
    base_url: HttpUrl,
    output_root: Path,
    *,
    user_agent: str,
    request_rate: float,
    preferred_slugs: list[str],
    article_limit: int | None,
    on_progress: Callable[[int, int], None] | None = None,
) -> SnapshotManifest:
    discovered = discover_articles(base_url, user_agent=user_agent)
    if article_limit is None:
        selected = discovered
    else:
        discovered_by_slug = {article.slug: article for article in discovered}
        selected = [
            discovered_by_slug[slug]
            for slug in preferred_slugs
            if slug in discovered_by_slug
        ][:article_limit]
    if article_limit is not None and len(selected) < article_limit:
        selected_slugs = {article.slug for article in selected}
        selected.extend(
            article
            for article in discovered
            if article.slug not in selected_slugs
        )
        selected = selected[:article_limit]

    snapshot_id = f"kb-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
    snapshot_dir = output_root / snapshot_id
    article_dir = snapshot_dir / "articles"
    article_dir.mkdir(parents=True, exist_ok=False)

    articles: list[ArticleMetadata] = []
    failures: list[SnapshotFailure] = []
    with httpx.Client(
        headers={"User-Agent": user_agent},
        timeout=30,
        follow_redirects=True,
    ) as client:
        for index, article in enumerate(selected):
            if index:
                time.sleep(1 / request_rate)
            try:
                response = _get_with_retry(client, str(article.url))
                response.raise_for_status()
                title, markdown = extract_article(response.text)
                content_path = article_dir / f"{article.slug}.md"
                content_path.write_text(markdown, encoding="utf-8")
                articles.append(
                    ArticleMetadata(
                        article_id=article.slug,
                        article_title=title,
                        source_type=SourceType.PUBLIC_KB,
                        document_type=document_type_for(article.slug, title),
                        source_url=article.url,
                        language="en",
                        snapshot_id=snapshot_id,
                        content_hash=sha256_text(markdown),
                        content_path=content_path.relative_to(snapshot_dir).as_posix(),
                        last_updated=article.last_updated,
                        crawled_at=datetime.now(timezone.utc),
                    )
                )
            except (httpx.HTTPError, ValueError) as error:
                failures.append(
                    SnapshotFailure(url=article.url, reason=type(error).__name__)
                )
            if on_progress is not None:
                on_progress(index + 1, len(selected))

    manifest = SnapshotManifest(
        snapshot_id=snapshot_id,
        created_at=datetime.now(timezone.utc),
        source=base_url,
        articles=articles,
        failures=failures,
        discovered_count=len(discovered),
    )
    (snapshot_dir / "manifest.json").write_text(
        manifest.model_dump_json(indent=2),
        encoding="utf-8",
    )
    return manifest


def classify_failed_pages(
    snapshot_dir: Path,
    *,
    user_agent: str,
    request_rate: float,
    on_progress: Callable[[int, int], None] | None = None,
) -> SnapshotManifest:
    manifest = SnapshotManifest.model_validate_json(
        (snapshot_dir / "manifest.json").read_text(encoding="utf-8")
    )
    if not manifest.failures:
        return manifest

    remaining: list[SnapshotFailure] = []
    with httpx.Client(
        headers={"User-Agent": user_agent},
        timeout=30,
        follow_redirects=True,
    ) as client:
        for index, failure in enumerate(manifest.failures):
            if index:
                time.sleep(1 / request_rate)
            try:
                response = _get_with_retry(client, f"{failure.url}.md")
                response.raise_for_status()
                frontmatter = _markdown_frontmatter(response.text)
                if frontmatter.get("type") == "index":
                    manifest.skipped.append(
                        SnapshotSkip(
                            url=failure.url,
                            reason="sitemap_entry_is_documentation_index",
                        )
                    )
                else:
                    remaining.append(
                        SnapshotFailure(
                            url=failure.url,
                            reason=(
                                "not_an_index:"
                                + str(frontmatter.get("type", "unknown"))
                            ),
                        )
                    )
            except (httpx.HTTPError, ValueError) as error:
                remaining.append(
                    SnapshotFailure(
                        url=failure.url,
                        reason=f"{type(error).__name__}:{error}",
                    )
                )
            if on_progress is not None:
                on_progress(index + 1, len(manifest.failures))

    manifest.failures = remaining
    (snapshot_dir / "manifest.json").write_text(
        manifest.model_dump_json(indent=2),
        encoding="utf-8",
    )
    return manifest


def extract_article(html: str) -> tuple[str, str]:
    soup = BeautifulSoup(html, "html.parser")
    title_node = soup.select_one("h1") or soup.select_one("title")
    title = title_node.get_text(" ", strip=True) if title_node else ""
    if not title:
        raise ValueError("article has no title")

    root = soup.select_one("main article") or soup.select_one("article") or soup.select_one("main")
    if root is None:
        raise ValueError("article has no main content")
    for unwanted in root.select("script, style, nav, footer, button, form"):
        unwanted.decompose()
    for image in root.select("img[src]"):
        parts = urlsplit(image["src"])
        if parts.query:
            image["src"] = urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))
    markdown = markdownify(str(root), heading_style="ATX").strip()
    if not markdown:
        raise ValueError("article has no extracted content")
    return title, markdown


def verify_snapshot(snapshot_dir: Path) -> SnapshotManifest:
    manifest = SnapshotManifest.model_validate_json(
        (snapshot_dir / "manifest.json").read_text(encoding="utf-8")
    )
    for article in manifest.articles:
        if article.content_path is None:
            raise ValueError(f"{article.article_id} has no content_path")
        content = (snapshot_dir / article.content_path).read_text(encoding="utf-8")
        if sha256_text(content) != article.content_hash:
            raise ValueError(f"content hash mismatch for {article.article_id}")
    return manifest


def _markdown_frontmatter(markdown: str) -> dict:
    match = re.match(r"\s*---\s*\n(.*?)\n---\s*(?:\n|$)", markdown, re.DOTALL)
    if match is None:
        raise ValueError("Markdown response has no frontmatter")
    value = yaml.safe_load(match.group(1))
    if not isinstance(value, dict):
        raise ValueError("Markdown frontmatter is not an object")
    return value


def document_type_for(slug: str, title: str) -> DocumentType:
    words = f"{slug} {title}".lower()
    if "playbook" in words or "troubleshoot" in words or "failure" in words:
        return DocumentType.TROUBLESHOOTING
    if "configur" in words or "recommendation" in words or "best practice" in words:
        return DocumentType.CONFIGURATION
    if "release note" in words:
        return DocumentType.RELEASE_NOTE
    if "guide" in words or "how" in words:
        return DocumentType.CONCEPTUAL
    return DocumentType.REFERENCE


def _fetch_xml(client: httpx.Client, url: str) -> ET.Element:
    response = client.get(url)
    response.raise_for_status()
    return ET.fromstring(response.content)


def _get_with_retry(
    client: httpx.Client,
    url: str,
    *,
    max_attempts: int = 3,
) -> httpx.Response:
    for attempt in range(max_attempts):
        try:
            response = client.get(url)
            if response.status_code not in {429, 500, 502, 503, 504}:
                return response
            error = httpx.HTTPStatusError(
                f"retryable HTTP status {response.status_code}",
                request=response.request,
                response=response,
            )
            if attempt == max_attempts - 1:
                raise error
            retry_after = response.headers.get("Retry-After")
            delay = float(retry_after) if retry_after and retry_after.isdigit() else 2**attempt
            time.sleep(min(delay, 30))
        except httpx.TransportError:
            if attempt == max_attempts - 1:
                raise
            time.sleep(2**attempt)
    raise RuntimeError(f"failed to fetch {url}")


def _english_sitemap_url(sitemap_index: ET.Element, base_url: str) -> str:
    for location in sitemap_index.findall("sm:sitemap/sm:loc", SITEMAP_NAMESPACE):
        if location.text and "sitemap-en.xml" in location.text:
            return location.text
    return f"{base_url.rstrip('/')}/sitemap-en.xml"


def _parse_timestamp(value: str) -> datetime | None:
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))

