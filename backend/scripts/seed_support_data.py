from __future__ import annotations

from backend.app.agents.tools.store import seed_support_data
from backend.app.config import load_config


def main() -> None:
    counts = seed_support_data(load_config())
    print(counts.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
