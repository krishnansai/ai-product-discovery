# Threat model

## Assets and boundaries

Assets: account credentials/sessions; unpublished listing revisions; contact messages; product ownership; moderator decisions; analytics consent; approved public fields. Boundaries: unauthenticated caller → session auth; user role → route permissions; developer → owned records; draft → moderation-approved listing; internal row → public search/MCP output; opted-in events → aggregate dashboard.

| Risk | Current control | Limit |
|---|---|---|
| Password theft | Argon2id hashes, one-hour opaque bearer sessions | No MFA, reset, session revocation UI, or login throttling |
| Cross-account edits | Server-side ownership checks | Need broader route-by-route authorization tests before deployment |
| Unapproved listing searchable | Search filters active products only; review changes status | SQLite and PostgreSQL concurrency around simultaneous edit/review not tested |
| Hidden/private data exposed to agents | Read-only MCP tools use explicit public-field allowlist and result cap | MCP stdio runs a local process with host-user permissions; no sandbox or host policy included |
| SSRF via evidence URL | HTTPS `example.test` allowlist; never fetched | External links are illustrative only |
| Prompt injection in listing | Descriptions are treated as data and rendered through React text interpolation | No LLM currently interprets descriptions; future semantic/agent ranking needs separate prompt-injection tests |
| Raw search privacy | Search text not stored; no raw query analytics | Search provider/model calls are not present; adding them changes privacy boundary |
| Small-cohort inference | Demand endpoint suppresses fewer than 10 distinct consenting accounts | Repeated events and broad categories can still permit inference; no real data without stronger aggregation/privacy review |
| Contact misuse | Explicit consent, local-only storage, no email dispatch | No abuse/report workflow UI, spam throttling or retention/deletion UI |
| Fake trust/certification | Synthetic labels, limitations, no star ratings | Moderator approval is content review, not independent verification |
| Abuse/DoS | Bounded input fields and search result count | No distributed rate limiter, body cap middleware, WAF or load testing |
| Unauthorized analytics | Consent required to record events; developer query scoped to owned product; cohort threshold | Consent withdrawal does not erase prior events yet |

## Non-goals and future safeguards

This MVP does not protect products or infrastructure, vet vendors, guarantee safe listings, certify evidence, validate demand, sell leads, or process payments. No real customer data or listing content should be used. Before any shared pilot, add verified account lifecycle, rate limiting, data deletion/retention controls, audit trails for moderator decisions, PostgreSQL role separation, migration/deployment review, independent security review and abuse handling.
