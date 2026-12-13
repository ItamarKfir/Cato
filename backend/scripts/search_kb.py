from __future__ import annotations

import argparse
import json

from backend.app.config import load_config
from backend.app.config import RuntimeConfig
from backend.app.rag.embeddings import create_embeddings, effective_config
from backend.app.rag.retrieval import RetrievalService
from backend.app.rag.vector_store import (
    load_index_manifest,
    open_evidence_store,
    open_store,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Search the Cato RAG index.")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--query", required=True)
    parser.add_argument("--snapshot")
    parser.add_argument(
        "--fake-embeddings",
        action="store_true",
        help="Search a test index built with deterministic fake vectors.",
    )
    args = parser.parse_args()

    config = load_config(args.config)
    if args.snapshot:
        config = config.model_copy(
            update={"runtime": RuntimeConfig(snapshot_id=args.snapshot)}
        )
    config = effective_config(config, fake=args.fake_embeddings)
    embeddings = create_embeddings(config.embedding, fake=args.fake_embeddings)
    manifest = load_index_manifest(config)
    service = RetrievalService(
        config,
        open_store(config, embeddings, manifest),
        open_evidence_store(config, embeddings, manifest),
    )
    result = service.search(args.query).model_dump(mode="json")
    print(json.dumps(result, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()

