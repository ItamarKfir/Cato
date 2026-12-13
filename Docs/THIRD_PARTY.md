# Third-party reference code

No reference repository is vendored or copied into the production tree.

## `kleberbernardo/rag_agent`

- Revision: `9df6800ae07074cb7d2618b64de6a35d8c089b5d`
- URL: https://github.com/kleberbernardo/rag_agent
- License: MIT
- Adapted concepts:
  - reciprocal-rank fusion as a pure, testable function
  - deterministic IDs for idempotent chunk ingestion
  - section/block-first splitting with bounded fallback splitting
  - evaluation reports carrying the configuration identity
- Not used:
  - agent implementation
  - API or console application
  - prompts, guardrails, feedback storage, reranker
  - Portuguese corpus configuration

## `langchain-ai/langchain-postgres`

- Revision: `de0b07cec8b7439b408f46df3b5c53ceb15e52e8`
- URL: https://github.com/langchain-ai/langchain-postgres
- License: MIT
- Runtime dependency: `langchain-postgres==0.0.19`.
- Used through its public `PGEngine` and `PGVectorStore` APIs for:
  - pgvector storage
  - dense and English lexical candidates
  - reciprocal-rank fusion
  - GIN indexing and upsert behavior
- The repository was inspected but is not copied or modified.

## Components intentionally not used

- The full `rag_agent` application, API, prompts, guardrails and reranker.
- Crawl4AI: the current sample crawler uses a small `httpx` + BeautifulSoup path because the public site is statically extractable and the browser/runtime stack would add unnecessary weight.
- A local reranking model: deferred until hybrid retrieval is measured with real embeddings.
- A local reranking model was experimentally tested and not retained because it reduced the measured retrieval quality and increased latency.

## FastEmbed and BGE

- Runtime package: `fastembed==0.9.1`, Apache-2.0.
- Default embedding model: `BAAI/bge-small-en-v1.5`.
- FastEmbed uses the quantized ONNX conversion at `Qdrant/bge-small-en-v1.5-onnx-Q`, revision `aa8f8b060edb00e03bfdd08813a2949946c8ba55`.
- Model license: MIT.
- Model characteristics used by the implementation: 384 dimensions and 512-token model limit.
- The model is downloaded to the local cache on first ingestion and is not committed.

## LangGraph

- Runtime package: `langgraph==1.3.2`.
- PostgreSQL checkpoint package: `langgraph-checkpoint-postgres==3.3.0`.
- Used through public APIs for one `StateGraph`, deterministic routing and PostgreSQL checkpoints.
- The checkpoint persistence path is verified against the assignment database.

## UI reference

- Repository: https://github.com/JoshuaC215/agent-service-toolkit
- License: MIT.
- Intended use: structural reference for FastAPI/Streamlit separation and Pydantic client/service contracts.
- Not imported: agents, AG-UI, LangSmith feedback, memory implementation or exact visual design.
- Source attribution and the repository commit SHA must be recorded if any code is adapted.

## Optional OpenAI integration

`langchain-openai` remains an optional configured provider path. It is not the default and no OpenAI request is made in the documented offline setup.

## License notice

Both references above are MIT licensed. Their copyright notices are:

- Copyright (c) 2026 Kleber Bernardo
- Copyright (c) 2024 LangChain, Inc.

Permission is granted, free of charge, to any person obtaining a copy of the software and associated documentation files, to deal in the software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies, subject to inclusion of the copyright and permission notice.

The software is provided "as is", without warranty of any kind.
