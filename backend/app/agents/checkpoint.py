from __future__ import annotations

import os
from collections.abc import Generator
from contextlib import contextmanager

from langgraph.checkpoint.postgres import PostgresSaver

DEFAULT_DATABASE_URL = "postgresql://cato:cato@localhost:5433/cato_rag"


@contextmanager
def postgres_checkpointer(
    value: str | None = None,
) -> Generator[PostgresSaver, None, None]:
    database_url = value or os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)
    with PostgresSaver.from_conn_string(database_url) as checkpointer:
        checkpointer.setup()
        yield checkpointer

