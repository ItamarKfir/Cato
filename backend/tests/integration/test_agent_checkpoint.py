from __future__ import annotations

import uuid

from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict

from backend.app.agents.checkpoint import postgres_checkpointer


class CheckpointState(TypedDict):
    value: int


def increment(state: CheckpointState) -> CheckpointState:
    return {"value": state["value"] + 1}


def build_graph(checkpointer):
    builder = StateGraph(CheckpointState)
    builder.add_node("increment", increment)
    builder.add_edge(START, "increment")
    builder.add_edge("increment", END)
    return builder.compile(checkpointer=checkpointer)


def test_postgres_checkpointer_persists_and_resumes_state() -> None:
    thread_id = f"checkpoint-test-{uuid.uuid4()}"
    config = {"configurable": {"thread_id": thread_id}}

    with postgres_checkpointer() as checkpointer:
        first_graph = build_graph(checkpointer)
        first = first_graph.invoke({"value": 40}, config)

    with postgres_checkpointer() as checkpointer:
        resumed_graph = build_graph(checkpointer)
        snapshot = resumed_graph.get_state(config)

    assert first == {"value": 41}
    assert snapshot.values == {"value": 41}
