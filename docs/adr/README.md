
# Architecture Decision Records

An ADR records why a significant choice was made, so the reasoning survives. Write one for
decisions that are costly to reverse or likely to be questioned. Do not edit an accepted
ADR when you change your mind: add a new one and mark the old one "Superseded by ADR-00YY".

Copy `0000-template.md` for each new record and keep it to about one page.

| ADR                                      | Title                                                   | Status   | Date       |
| ---------------------------------------- | ------------------------------------------------------- | -------- | ---------- |
| [0001](0001-modular-monolith.md)          | Modular monolith with resumable agent workflows         | Accepted | 2026-12-30 |
| [0002](0002-polars-primary-data-tool.md)  | Polars as the primary data processing tool              | Accepted | 2026-12-30 |
| [0003](0003-postgres-and-qdrant.md)       | PostgreSQL as source of truth, Qdrant for vector search | Accepted | 2026-12-30 |
| [0004](0004-deterministic-eligibility.md) | Eligibility and application state are decided by code   | Accepted | 2026-12-30 |
| [0005](0005-synthetic-outcome-policy.md)  | Synthetic outcome data policy                           | Accepted | 2026-12-30 |
