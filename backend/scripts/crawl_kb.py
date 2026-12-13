from __future__ import annotations

import argparse
import json
from pathlib import Path

from backend.app.config import load_config
from backend.app.rag.crawler import (
    classify_failed_pages,
    crawl_sample,
    verify_snapshot,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a permitted Cato KB snapshot.")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--verify", type=Path)
    parser.add_argument("--classify-indexes", type=Path)
    parser.add_argument(
        "--full",
        action="store_true",
        help="Crawl the complete permitted English sitemap instead of the sample.",
    )
    args = parser.parse_args()

    if args.verify:
        manifest = verify_snapshot(args.verify)
    elif args.classify_indexes:
        config = load_config(args.config)
        manifest = classify_failed_pages(
            args.classify_indexes,
            user_agent=config.crawler.user_agent,
            request_rate=config.crawler.request_rate,
            on_progress=lambda current, total: (
                print(f"Classified {current}/{total}", flush=True)
                if current == 1
                or current == total
                or current % 25 == 0
                else None
            ),
        )
    else:
        config = load_config(args.config)
        manifest = crawl_sample(
            config.crawler.base_url,
            Path(config.sources.public_kb.root),
            user_agent=config.crawler.user_agent,
            request_rate=config.crawler.request_rate,
            preferred_slugs=[] if args.full else config.crawler.sample_slugs,
            article_limit=None if args.full else config.crawler.article_limit,
            on_progress=lambda current, total: (
                print(f"Crawled {current}/{total}", flush=True)
                if current == 1
                or current == total
                or current % 50 == 0
                else None
            ),
        )
    print(
        json.dumps(
            {
                "snapshot_id": manifest.snapshot_id,
                "articles": len(manifest.articles),
                "failures": len(manifest.failures),
                "skipped": len(manifest.skipped),
                "discovered": manifest.discovered_count,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

