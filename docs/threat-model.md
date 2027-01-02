
# Threat model

Version 1, 2026-12-30. Review again at S42 (security and privacy review) and before any real
personal data is used.

## 1. Scope and assumptions

- The prototype uses synthetic candidates and simulated outcomes (see ADR-0005). The
  design must still be safe for real personal data, because that is the intended future.
- The GitHub repository is public. Nothing sensitive may ever be committed.
- Live communication channels are off by default. A mock provider is used, and live
  providers are enabled only with credentials, authorization and candidate consent.
- Every campaign needs human approval before it is sent.
- Eligibility and application status are decided by code (ADR-0004).

## 2. Assets

- Candidate personal data and uploaded documents (synthetic now, real later)
- Consent and opt-out records
- Credentials: LLM key, database URLs, Qdrant key, storage key
- Campaign content and approval history
- Models, raw data and the knowledge base
- Audit logs and agent workflow state

## 3. Trust boundaries

1. Browser to FastAPI backend
2. Backend to the LLM provider
3. Agents to their tools
4. Backend to communication providers, and their webhooks back to the backend
5. Backend to PostgreSQL, Qdrant and file storage
6. Developer machine and CI to the public repository and the data remote

## 4. Threats and mitigations

Rating is likelihood (L) and impact (I): Low, Medium or High.

| ID  | Threat                                                         | L / I | Mitigation                                                                                                                                                     | Built in      | Status      |
| --- | -------------------------------------------------------------- | ----- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------- | ----------- |
| T1  | Secrets committed to the public repo or printed in logs        | M / H | `.env` ignored, pre-commit private-key and large-file hooks, `SecretStr` in settings, no secrets in CI, restricted storage key, no secrets in logs by rule | S01, S03      | Partly done |
| T2  | Exposure of candidate personal data                            | M / H | Data minimisation, synthetic-only prototype, role-based access, restricted file storage, no personal data in logs, audit log                                   | S18, S20      | Planned     |
| T3  | Message sent without valid consent or after opt-out            | M / H | Consent table checked before every send, opt-out handling, tests for refusal                                                                                   | S26, S30      | Planned     |
| T4  | Campaign sent without human approval                           | M / H | Approval interrupt in the workflow, dispatcher refuses unapproved campaigns, approval recorded                                                                 | S22, S28      | Planned     |
| T5  | Prompt injection through candidate messages or uploads         | H / M | Treat input as data, structured outputs validated by schema, per-agent tool allow-lists, code-decided eligibility, injection test cases                        | S25, S34, S35 | Planned     |
| T6  | Poisoned or unverified documents in the knowledge base         | M / M | Index only registered sources, `verified` or `demonstration` label on every chunk, citations in answers, escalate when retrieval is weak                   | S31, S32, S34 | Planned     |
| T7  | Agent misuses a tool (too much privilege)                      | M / H | Per-agent allow-lists, Pydantic-validated arguments, no raw-SQL tool, destructive actions need approval                                                        | S22-S24       | Planned     |
| T8  | LLM invents eligibility rules, deadlines or figures            | H / H | Eligibility in code (ADR-0004), numbers only from tool results, groundedness checks                                                                            | S33-S35       | Planned     |
| T9  | Forged or replayed provider webhooks                           | L / M | Signature verification, event ids, idempotency checks                                                                                                          | S26, S30      | Planned     |
| T10 | Duplicate sends or duplicate application updates               | M / M | Idempotency keys, outbox pattern, unique database constraints                                                                                                  | S19, S26, S30 | Planned     |
| T11 | Unfair targeting of groups                                     | M / H | Fairness audit by sex, social group and sector, sensitive attributes kept out of model features, results documented                                            | S16           | Planned     |
| T12 | Simulated results mistaken for real performance                | M / H | `is_synthetic` flags, "simulated" labels, limitations section (ADR-0005)                                                                                     | S11, S45      | Planned     |
| T13 | Supply-chain attack through dependencies or CI actions         | L / H | Lockfile with `--locked`, pinned action versions, branch protection, dependency scanning                                                                     | S02, S42      | Partly done |
| T14 | Cost or abuse of LLM and API endpoints                         | M / M | Rate limits, request timeouts, token limits, cost logging                                                                                                      | S20, S25, S42 | Planned     |
| T15 | Raw data lost or silently changed                              | L / H | DVC with an off-machine remote, catalog and checksum manifests                                                                                                 | S03           | Partly done |
| T16 | Inappropriate or low-quality generated outreach (multilingual) | M / M | Template governance, content validation, human approval                                                                                                        | S27, S28      | Planned     |
| T17 | Data used beyond its permitted purpose (PLFS rider)            | L / M | Usage notes in the data catalog, documented limitations                                                                                                        | S03, S45      | Planned     |
| T18 | Non-compliance with data protection law when real data is used | M / H | Consent log, opt-out, retention rules, review of obligations before real data                                                                                  | S18, S42      | Planned     |

## 5. Not covered yet

- A formal privacy impact assessment (needed before real candidate data)
- Penetration testing
- Production incident response beyond the runbook written at S44

## 6. Review log

| Date       | Change        |
| ---------- | ------------- |
| 2026-12-30 | First version |
