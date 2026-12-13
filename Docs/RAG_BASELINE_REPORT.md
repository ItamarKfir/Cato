# RAG Full-Corpus Baseline

**Measured:** 2026-12-11  
**Scope:** Full permitted Cato KB snapshot and retrieval baseline before agents and UI

## Corpus and index

- Public KB snapshot: `kb-20261211T102035Z`
- Discovered sitemap URLs: 1,528
- Real public articles: 1,370
- Verified non-article index pages: 158
- Internal policy documents: 6
- Chunks: 13,023
- Vector model: `BAAI/bge-small-en-v1.5`
- Embedding dimensions: 384
- Retrieval: PostgreSQL dense cosine search + English full-text search + reciprocal-rank fusion
- Final evidence count: 5
- Index: PostgreSQL/pgvector with a GIN full-text index

The snapshot is reproducible from the crawler, and its manifest verifies SHA-256 content hashes offline. Image query parameters containing expiring signed URLs are removed during extraction.

## Development evaluation

The labels were manually established from the crawled KB articles. They are local development judgments, not the withheld reviewer answer key.

| Metric | Result |
|---|---:|
| Labeled questions | 11 of 35 |
| Recall@1 | 0.64 |
| Recall@5 | 0.91 |
| MRR | 0.76 |
| Mean full-corpus retrieval latency | 384–386 ms in the local run |

Ten of 11 labeled questions had a relevant article within the first five results. Q05 did not retrieve the expected BGP prefix-exhaustion article within the final top five after full-corpus expansion. This is the main documented quality gap for the next retrieval-tuning pass.

Run the current baseline with:

```powershell
.\.venv\Scripts\python -m backend.scripts.eval_retrieval --index
```

## Reliability checks

- 36 unit and integration tests pass.
- Re-ingesting the real index leaves the table at 13,023 rows.
- Public KB is the default search scope.
- Internal policies require an explicit policy filter.
- Retrieval failures return `unavailable`; empty candidate sets return `insufficient_evidence`.
- A provisional cosine-distance gate rejects unrelated dense neighbors before hybrid results are exposed.
- Partial snapshots cannot be ingested.
- Index identity includes the source corpus hash, preventing stale chunks after source changes.
- A PostgreSQL restart preserves the persisted index.
- The CLI returns source URL/path, article title, section heading, chunk ID, snapshot ID, and RRF score.
- Tests verify exact Cato terms such as `NO_PROPOSAL_CHOSEN`, citation round-tripping, token-budget accounting, tamper detection, and incompatible-index rejection.

## Limitations

- Only 11 locally labeled questions are currently covered; results do not represent all 35 questions.
- Reranking was tested with `Xenova/ms-marco-MiniLM-L-6-v2` and deliberately not retained: Recall@1 fell from 0.64 to 0.55, Recall@5 from 0.91 to 0.73, MRR from 0.76 to 0.64, and mean latency increased to about 1.86 seconds per query on the current local evaluation.
- No LLM answer-generation or agent behavior is evaluated in this phase.
- The 0.35 cosine-distance evidence gate is provisional and must be recalibrated on broader labeled data and after changing the embedding model.
- The evaluation must be expanded and independently labeled for all 35 questions before final submission.
