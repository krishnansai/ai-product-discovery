# Prioritized backlog

## P0 — before any shared pilot

- Independent privacy/security review; explicit data retention, deletion, account recovery, and abuse/reporting controls.
- Verify PostgreSQL migrations, least-privilege database roles, cross-account boundaries, concurrency and backup restore.
- Add distributed login/search/contact throttling, request body limits, session revocation, password reset and MFA.
- Add moderator audit log and second-person review for high-impact publishing decisions.
- Review contact message handling, consent withdrawal and deletion requirements before real users.
- Validate demand cohort suppression against differencing/repeated query attacks before any real analytics.

## P1 — complete buyer/developer workflows

- Developer UI forms for create, edit revision, submit, evidence management and own product metrics.
- Moderator report intake, decision history, takedown reason and reactivation workflow.
- Buyer shortlist comparison UX cleanup, category/deployment/integration filter wiring and contact-request history.
- Event deduplication and consent withdrawal behavior for stored analytics.
- Explicit threshold/no-match calibration against a larger independently labeled query set; assess spelling and morphology.
- External evidence verification workflow; current evidence is synthetic and never fetched.

## P2 — distribution and research

- Test MCP against named host versions using disposable local clients; document observed compatibility without claiming automatic listing in agent catalogs.
- Evaluate semantic retrieval only behind a local adapter; compare with lexical baseline and keep query text retention disabled.
- Competitor and native IAM research based on current public docs and measured capabilities; avoid novelty claims without evidence.
- PostgreSQL performance and concurrency evaluation; improve aggregate query materialization only after evidence supports it.
- Payments, sponsored ranking and lead subscriptions remain deferred until trust, moderation, privacy and buyer value are established.
