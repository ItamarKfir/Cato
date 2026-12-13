from __future__ import annotations

import argparse

from backend.app.config import load_config
from backend.app.rag.embeddings import create_embeddings, effective_config
from backend.app.rag.vector_store import ingest_snapshot
from backend.app.config import RuntimeConfig


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Chunk and ingest the selected snapshot and policy sources."
    )
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--snapshot")
    parser.add_argument(
        "--fake-embeddings",
        action="store_true",
        help="Use deterministic fake vectors for offline integration tests only.",
    )
    args = parser.parse_args()

    config = load_config(args.config)
    if args.snapshot:
        config = config.model_copy(
            update={"runtime": RuntimeConfig(snapshot_id=args.snapshot)}
        )
    config = effective_config(config, fake=args.fake_embeddings)
    embeddings = create_embeddings(config.embedding, fake=args.fake_embeddings)
    manifest = ingest_snapshot(config, embeddings)
    print(manifest.model_dump_json(indent=2))


if __name__ == "__main__":
    main()

