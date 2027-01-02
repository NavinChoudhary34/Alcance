
# ADR-0003: PostgreSQL on Neon as source of truth, Qdrant for vector search

## Context

The system stores structured operational data (regions, segments, candidates, consent
records, campaigns, engagement events, applications, audit logs, agent checkpoints) and
needs semantic search over documents (FAQs, program information, skill reports, outreach
templates) in several Indian languages, filtered by state, language and verification
status.

## Options considered

1. **PostgreSQL only, with the pgvector extension.** One store and fewer moving parts, but
   vector search and transactions would share one small free-tier database.
2. **PostgreSQL plus Qdrant.** Purpose-built filtered vector search, scaled separately
   from the transactional store. I chose this.
3. **SQLite plus a local vector index.** Easy locally, but not suited to a deployed,
   multi-user service.

For the Postgres host I chose Neon over Supabase. Neon has a free plan and built-in
connection pooling, which suits a prototype.

## Decision

- I will use PostgreSQL on Neon (Free plan to start) as the system of record for all
  structured data and for workflow checkpoints.
- I will use Qdrant (Qdrant Cloud) to store embeddings and chunk payloads for retrieval.
  Every chunk will carry its document id and metadata (source, page, year, language,
  geography, verification status).
- I will keep a document registry in Postgres as the source of truth for documents. I can
  rebuild the Qdrant index from it at any time.

## Consequences

Easier: filtered, multilingual retrieval that I can tune independently of transactions.

Harder, and what I will do about it:

| Consequence                                                                      | Why it matters                                                                                    | What I will do                                                                                                                       |
| -------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| Two stores can disagree                                                          | A document may be registered but not indexed, or indexed after I removed it                       | Idempotent indexing jobs, the registry as the only source of truth, a reconciliation check, and a rebuild-from-sources command       |
| Neon Free storage cap (1 GB per project; writes that grow storage fail above it) | Synthetic event tables and agent checkpoints can grow quietly                                     | Keep files and embeddings out of Postgres, size the synthetic data, prune old checkpoints and monitor size                           |
| Neon compute sleeps after 5 minutes idle (cannot be disabled on Free)            | The first query after a pause is slower, and a burst right after resume can hit connection limits | Use the pooled connection string (`-pooler` host) for the app, with generous timeouts and retries                                  |
| Limited recovery window on Free (6 hours of instant restore)                     | I cannot rewind a bad migration or delete that I find late                                        | Everything except workflow state and audit logs can be regenerated from raw data and code, and I will take an occasional `pg_dump` |
| Pooled versus direct connections                                                 | Some features (migrations, session-level settings) may not work through a pooler                  | Run Alembic migrations on the direct URL, and test the LangGraph checkpointer against the pooled URL early (S22)                     |
| Embedding model lock-in                                                          | Changing the embedding model changes vector size and meaning, so every chunk must be re-indexed   | Version collections (for example `docs_v1`), record the model name in each chunk and keep the indexing job repeatable              |
| Qdrant unavailable or over its limits                                            | Retrieval fails                                                                                   | The Enrollment Agent escalates to a human instead of answering without sources                                                       |
| More infrastructure in tests                                                     | Tests need Postgres and Qdrant                                                                    | Use the Docker Compose file locally, and keep retrieval tests out of the default CI run until needed                                 |

At S32, after the retrieval evaluation, I will revisit whether pgvector alone would have
been enough.
