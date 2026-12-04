# Foundry — AI-native product discovery

Foundry is a local synthetic marketplace. Buyers describe a problem, inspect listings with evidence and limitations, compare, shortlist and make contact requests that remain local. Developers draft listings and submit revisions to moderation. Only approved active revisions appear in search. Moderators approve/reject listings and suspend them.

All 20 seeded listings are fictional; their evidence URLs use `example.test`. One additional listing describes the local AI Runtime Firewall prototype and states that it is mock-only, has no production protection and has no real agent/Kubernetes/AWS integration. Profiles contain no fabricated customers, ratings, pricing or independent certifications. Search treats listing descriptions as data and never fetches URLs.

## Run locally

Requirements: Python 3.12 and Node 22. SQLite is the local database. Package downloads are needed during setup; the application itself makes no outbound service calls.

```bash
cd /home/krishnansai/Documents/ai-product-discovery
python3 -m venv .venv
.venv/bin/pip install -r backend/requirements.txt
npm ci --prefix frontend
.venv/bin/alembic -c backend/alembic.ini upgrade head
PYTHONPATH=backend .venv/bin/python -m app.seed
./scripts/dev.sh
```

Visit http://127.0.0.1:5174. API: http://127.0.0.1:8001. OpenAPI/Swagger: http://127.0.0.1:8001/docs.

| Role | Email | Synthetic demo password |
|---|---|---|
| Buyer | buyer@demo.example.com | synthetic-demo-buyer-password |
| Developer | builder@demo.example.com | synthetic-demo-developer-password |
| Moderator | moderator@demo.example.com | synthetic-demo-moderator-password |

These are local synthetic demo accounts, not real user credentials. Change/remove them before any shared environment. Seed is idempotent and will not reset existing user passwords. Stop local servers with Ctrl+C.

## Docker Compose

Requires Docker Engine and Compose v2. This path is included but has not been runtime-tested here.

```bash
cp .env.example .env
# Set POSTGRES_PASSWORD to a random local value.
docker compose up --build -d
docker compose exec api python -m app.seed
```

Console http://127.0.0.1:5174 and API http://127.0.0.1:8001. `docker compose down` preserves the database volume. Only synthetic data is seeded.

## Try the workflows

As a buyer, search `prevent unsafe AI agent actions in Kubernetes`; inspect evidence and limitations; compare cards and save a shortlist. Try an irrelevant query to see the no-match state. Submit a local contact request with explicit consent; no email or external message is sent.

As a developer, use `POST /api/auth/register` or sign in to see the portfolio. Product draft, revision, submission and metrics routes are in `/docs`; authoring forms are not yet in the console. A draft stays invisible; editing creates a new revision while the prior approved revision remains searchable until the new revision passes moderation.

As moderator, sign in to inspect the queue, approve/reject submissions and suspend active listings. Moderation is content review, not independent certification.

## Search and analytics

Search uses deterministic lexical token overlap with a small synonym map. The API identifies ranking mode, match reasons and confidence limits. There are no embeddings, sponsored results, generated citations or arbitrary URL requests. The evaluation in `docs/search-evaluation.json` covers 20 authored relevant query/profile labels and two no-match queries. This synthetic result measures only the local implementation and does not establish buyer relevance or demand.

Search text is not stored. Analytics default to off and require opt-in. Demand summaries suppress categories with fewer than ten distinct consenting accounts. These controls are not sufficient for real customer data: small-system inference, deletion and retention need more work. Contact messages are stored locally only. Developers see metrics for their own listings.

## Local MCP tools

A read-only server uses the official Python MCP SDK, pinned at `mcp==2.2.0`:

```json
{"mcpServers":{"foundry-discovery":{"command":"/absolute/path/to/ai-product-discovery/.venv/bin/python","args":["-m","app.mcp_server"],"env":{"PYTHONPATH":"/absolute/path/to/ai-product-discovery/backend","DATABASE_URL":"sqlite:////absolute/path/to/ai-product-discovery/discovery.db"}}}
```

Tools: `search_products` and `get_product_details`. They bound inputs/results, serve active approved listings and return allowlisted public fields only. There are no writes, contacts, private analytics or user information. This stdio configuration launches a local process under the host user's permissions; only use a trusted checkout. MCP client compatibility was checked with the local SDK test client. No automatic visibility in Codex, Claude, Gemini, ChatGPT or other agent catalogs is claimed.

## Project documentation

- [Architecture and schema](docs/architecture.md)
- [Threat model](docs/threat-model.md)
- [Product hypothesis and alternatives](docs/product-position.md)
- [Validation results](docs/validation.md)
- [Known limitations and backlog](docs/backlog.md)
- [OpenAPI document](docs/openapi.json)
- [Screenshot gallery](docs/screenshots/)

Run backend tests with `PYTHONPATH=backend .venv/bin/pytest backend/tests -q`; frontend build with `npm run build --prefix frontend`; browser checks with `npm run test:e2e --prefix frontend`. PostgreSQL/Compose, real integrations, market demand, and production security remain unverified.

## Screenshots

Current local UI captures (synthetic demo content):

| Landing and sign-in | Buyer discovery |
|---|---|
| ![Landing](docs/screenshots/landing.png) | ![Discovery results](docs/screenshots/discover.png) |

| Shortlist | Privacy controls |
|---|---|
| ![Shortlist](docs/screenshots/shortlist.png) | ![Privacy controls](docs/screenshots/privacy.png) |

| Moderator queue | Developer portfolio |
|---|---|
| ![Moderation queue](docs/screenshots/moderation.png) | ![Developer studio](docs/screenshots/developer-studio.png) |
