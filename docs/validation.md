# Validation report

Validated 2026-12-05 on local Linux, Python 3.12.3 and Node 22.23.0. Everything uses synthetic data; no real vendor/customer information or external messages were used.

## Results

- Backend and MCP integration: `PYTHONPATH=backend .venv/bin/pytest backend/tests -q --tb=short` → **8 passed**. Covers draft visibility, moderation/publish/suspend, owner checks, unsafe evidence URLs, shortlist/contact consent, analytics consent/cohort suppression, MCP tool listing/search/detail, malformed MCP arguments and private field exclusion.
- Frontend: `npm run build --prefix frontend` → **passed** (TypeScript and Vite production build).
- Browser: `npm run test:e2e --prefix frontend` → **3 Chromium workflows passed**. Covers relevant and no-match search, buyer comparison/detail/contact, moderator view, privacy opt-in and developer view.
- Python dependency check: `.venv/bin/pip check` → no broken requirements.
- OpenAPI JSON exported to `docs/openapi.json`.
- PostgreSQL and Docker Compose were not runtime-tested. Current `npm audit` could not reach npm's audit endpoint because registry DNS was unavailable, so a fresh vulnerability report is not available in this run.

Warnings: FastAPI currently emits a deprecation warning for the `on_event` startup hook. The implementation still works in current local tests. Resolve before upgrading FastAPI again.

## Search evaluation

`PYTHONPATH=backend .venv/bin/python scripts/evaluate_search.py` evaluates 20 synthetic relevant query/listing labels and 2 authored no-match queries against 20 fictional profiles. Current report: precision@5 **1.0**, relevant-query recall@5 **1.0**, both no-match labels returned no results; median in-memory rank time **0.5312 ms**, p95 **0.5809 ms**, maximum **0.811 ms**. Conditions and per-query results are in [search-evaluation.json](search-evaluation.json).

Labels are deliberately authored to match the seeded synthetic listings. This checks deterministic code behavior only. It is not representative buyer intent, product quality, business demand, or a production latency benchmark. Query matching is lexical and synonym-assisted, no semantic model is used.

## Known validation gaps

- PostgreSQL migration and Compose startup/concurrency are unverified.
- Browser tests cover the core buyer flow but not full moderation rejection/edit sequences or the developer CRUD API.
- No real MCP host compatibility claim; only the SDK's local stdio test client was used.
- Cohort suppression and consent paths are unit-tested, not tested against repeated-query inference attacks.
- No production security review, accessibility audit, abuse test, or real user study.

See [backlog](backlog.md) for next steps and [threat model](threat-model.md) for boundaries.
