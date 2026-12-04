# Architecture and schema

```mermaid
flowchart LR
 B[Buyer / developer / moderator UI] --> API[FastAPI auth + role/ownership checks]
 MCP[Local read-only MCP stdio tools] --> S[Shared lexical search]
 API --> S
 S --> DB[(SQLAlchemy / SQLite local or PostgreSQL)]
 API --> DB
 DB --> M[Moderation-approved revisions]
 DB --> A[Opt-in analytics + suppressed demand]
```

Only products whose listing status is `active` and whose active revision was approved can be searched. A developer editing an approved product creates a new draft revision; the approved snapshot stays active until the new revision is approved. The API builds a public response from an allowlist, excluding owner contact, moderation internals and analytics. Evidence URLs are validated HTTPS `example.test` URLs. The backend never resolves or requests URLs.

| Entity | Purpose |
|---|---|
| users / sessions | Role, Argon2 password hash, hashed one-hour bearer session and analytics consent |
| developers | Developer profile owned by one user |
| products | Stable slug, owner, publication state and active revision pointer |
| revisions | Immutable-by-workflow listing snapshots; draft/pending/approved/rejected |
| evidence | Synthetic evidence references and moderator review state |
| moderation | Reviewer, decision, reason and time per revision |
| shortlists | Buyer-to-active-product relation |
| contact_requests | Consent-marked local-only message; never sent externally |
| analytics_events | Opt-in interaction event without search text |
| demand_signals | Reserved schema for future materialized aggregate; not used as raw query storage |

Search expands a small deterministic synonym map and weights exact token overlap by listing field. It reports ranking mode and matched fields. It is not semantic search, quality ranking or an effectiveness claim. MCP uses the same lexical ranker and returns a bounded list. MCP cannot mutate listings or create contact requests.

Current implementation note: SQLite schema initialization uses SQLAlchemy `create_all` at app startup so a local demo works without migration commands; Alembic initial migration is supplied for PostgreSQL/managed schema workflows. Production migration ownership, access separation and transactional moderation review remain work before pilot.
