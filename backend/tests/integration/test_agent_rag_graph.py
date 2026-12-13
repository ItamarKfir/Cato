from __future__ import annotations

from backend.app.agents.graph import (
    AgentRuntime,
    SupportConversationService,
    build_support_graph,
)
from backend.app.agents.models import (
    ActionClassification,
    ActionProposal,
    EvidenceRef,
    EvidenceStatus,
    KnowledgeOutput,
    Principal,
    PrincipalTrust,
    ResolutionOutput,
    Route,
    SupportedClaim,
    TriageIntent,
    TriageOutput,
)
from backend.app.agents.tools.store import seed_support_data
from backend.app.config import load_config
from backend.app.rag.embeddings import create_embeddings
from backend.app.rag.retrieval import RetrievalService
from backend.app.rag.vector_store import (
    load_index_manifest,
    open_evidence_store,
    open_store,
)


class RagGraphModel:
    def __init__(self) -> None:
        self.calls: list[str] = []
        self.evidence_ref: EvidenceRef | None = None

    def structured(self, agent_name, output_type, payload):
        self.calls.append(agent_name)
        if agent_name == "triage":
            return output_type.model_validate(
                TriageOutput(
                    intent=TriageIntent.TECHNICAL_QUESTION,
                    account_id="ACC-1007",
                    route=Route.KNOWLEDGE,
                    reason="Technical BGP limit question",
                )
            )
        if agent_name == "knowledge":
            hit = payload.tool_results[0]["hits"][0]["evidence"]
            self.evidence_ref = EvidenceRef.model_validate(hit)
            return output_type.model_validate(
                KnowledgeOutput(
                    status=EvidenceStatus.SUFFICIENT,
                    evidence_coverage=0.9,
                    claims=[
                        SupportedClaim(
                            claim="The retrieved passage describes the Cato BGP route limit.",
                            evidence_refs=[self.evidence_ref],
                        )
                    ],
                )
            )
        if agent_name == "resolution":
            assert self.evidence_ref is not None
            return output_type.model_validate(
                ResolutionOutput(
                    draft_response=(
                        "The retrieved Cato documentation supports the BGP route-limit answer."
                    ),
                    claims=[
                        SupportedClaim(
                            claim="The retrieved passage describes the Cato BGP route limit.",
                            evidence_refs=[self.evidence_ref],
                        )
                    ],
                    action=ActionProposal(
                        action_type=ActionClassification.AUTO_RESOLVE
                    ),
                )
            )
        raise AssertionError(f"unexpected agent: {agent_name}")


def test_real_full_corpus_rag_result_flows_through_agent_graph() -> None:
    config = load_config()
    seed_support_data(config)
    embeddings = create_embeddings(config.embedding)
    manifest = load_index_manifest(config)
    retrieval = RetrievalService(
        config,
        open_store(config, embeddings, manifest),
        open_evidence_store(config, embeddings, manifest),
    )
    model = RagGraphModel()
    runtime = AgentRuntime(config, model, retrieval=retrieval)
    service = SupportConversationService(build_support_graph(runtime))
    principal = Principal(
        requester_email="sam.dubois@atlas-eng.com",
        account_id="ACC-1007",
        identity_source="integration_test",
        trust=PrincipalTrust.AUTHENTICATED,
        authorized_site_ids=("S-1007-01",),
    )

    result = service.handle_turn(
        "real-rag-agent-integration",
        "How many BGP routes can a Socket accept and how should I reduce them?",
        principal,
    )

    search_tools = [
        tool for tool in result["tool_results"] if tool["tool_name"] == "search_kb"
    ]
    assert model.calls == ["triage", "knowledge", "resolution"]
    assert search_tools
    assert search_tools[0]["data"]["hit_count"] >= 1
    assert result["validated_action"] == "auto_resolve"
    assert result["knowledge"].status is EvidenceStatus.SUFFICIENT
