# done.md — affiliate-site

## Session Log

### 2026-03-30 — Project Scaffold + Seed

**Built:**
- `requirements.txt` — Flask, SQLAlchemy, psycopg2-binary, Jinja2, python-dotenv
- `.env` — DATABASE_URL pointing at cloud Postgres (68.183.44.120), FLASK_PORT=5002
- `db/models.py` — all 6 SQLAlchemy models: bookmakers, bonuses, pages, odds_snapshots, content_references, site_config
- `db/seed.py` — 5 Nigerian bookmakers with realistic data + welcome bonuses
- `app.py` — Flask skeleton with health endpoint
- `.gitignore`, `CLAUDE.md`, `done.md`

**Tested:**
- Seed script ran successfully against cloud Postgres
- Confirmed all 5 bookmakers in database: Bet9ja (4.5), SportyBet (4.3), 1xBet Nigeria (4.2), Betking (4.1), Parimatch Nigeria (4.0)

**Violations found:** None

**Not done yet:**
- Routes (home, reviews, comparison, guides, news, odds)
- Services layer (nav_service, odds_service remain)
- Templates (all 6 page templates + components)
- Static assets (CSS, JS)

---

### 2026-03-30 — Internal API Endpoints

**Built:**
- `services/publish_service.py` — payload validation + page insert logic
- `services/bookmaker_service.py` — active bookmaker query with nested bonuses
- `services/content_service.py` — content references filtered by bookmaker_id
- `api/publish.py` — Flask blueprint with 3 endpoints:
  - `POST /api/publish` — validates INTERNAL_API_KEY header, validates payload, writes to pages table
  - `GET /api/bookmakers` — returns all active bookmakers with bonuses (sorted by rating desc)
  - `GET /api/content-references?bookmaker_id=N` — returns content references for a bookmaker
- Registered blueprint in `app.py`

**Architecture:** Follows CLAUDE.md separation — routes handle HTTP only, services contain business logic, DB access through models only.

**Tested:**
- `GET /api/bookmakers` — returns all 5 bookmakers with bonuses, sorted by rating
- `POST /api/publish` — successfully published test page (page_id: 1), returned correct URL
- `GET /api/content-references?bookmaker_id=1` — returns empty array (no refs seeded yet, correct)
- `POST /api/publish` with missing fields — returns 400 with list of missing fields
- `GET /api/content-references` without bookmaker_id — returns 400 with error message

**Violations found:** None

**Not done yet:**
- Routes (home, reviews, comparison, news, odds)
- Services layer (nav_service, odds_service)
- Templates (5 remaining: homepage, bookmaker_review, bonus_review, comparison, news, odds)
- Static assets (CSS, JS)
- Component templates (bookmaker_card, bonus_card, comparison_table, etc.)

---

### 2026-03-30 — Template System + Guide Route

**Built:**
- `templates/base.html` — full site shell: Nigerian green/gold palette, Inter + JetBrains Mono fonts, sticky header with nav (Sports Betting, Casino, Guides, Tips), footer, responsible gambling bar fixed at bottom
- `templates/guide.html` — extends base: breadcrumb, article header with byline + last updated + word count, rendered HTML content, FAQ accordion (3 items), sidebar with top 3 bookmaker CTA cards from DB
- `services/page_service.py` — page lookup by slug/template, top bookmakers query
- `routes/guides.py` — serves pages where template='guide', 404 if not found
- Wired guide blueprint in `app.py` at `/<url_prefix>/<slug>/`
- Added `current_year` context processor

**Architecture:** Routes (guides.py) handle HTTP only. Services (page_service.py) contain DB query logic. Templates render data only. No violations.

**Tested:**
- Published guide page via `/api/publish` — "How to Bet on Football in Nigeria"
- `GET /guides/how-to-bet-on-football-nigeria/` — HTTP 200, 19,770 bytes
  - Title rendered correctly
  - NigeriaWager logo + nav present
  - Responsible gambling bar present (non-dismissable)
  - Breadcrumb: Home > Guides > title
  - 3 FAQ accordion items
  - 3 bookmaker CTA cards in sidebar (Bet9ja, SportyBet, 1xBet Nigeria)
  - Article content rendered from DB
- Non-existent guide returns HTTP 404

**Violations found:** None

**Not done yet:**
- Routes (home, reviews, comparison, news, odds)
- Services (nav_service, odds_service)
- Templates (homepage, bookmaker_review, bonus_review, comparison, news, odds)
- Component templates (bookmaker_card, bonus_card, comparison_table, star_rating, pros_cons, etc.)
- Static CSS/JS files (currently inline in base.html)

---

### 2026-03-31 — Brand Data API Endpoints

**Built:**
- `api/__init__.py` — shared blueprint + `require_internal_key()` auth helper (uses `X-Internal-Key` header per CLAUDE.md)
- `api/brands.py` — all bookmaker/bonus/content-reference CRUD endpoints:
  - `GET /api/bookmakers` — list all active bookmakers with bonuses
  - `POST /api/bookmakers` — create bookmaker (409 on duplicate slug)
  - `PUT /api/bookmakers/{id}` — update bookmaker fields
  - `GET /api/bookmakers/{slug}` — get single bookmaker by slug
  - `POST /api/bonuses` — create bonus with confidence + data_source
  - `PUT /api/bonuses/{id}` — update bonus fields
  - `GET /api/content-references?bookmaker_id=N` — list references
  - `POST /api/content-references` — create reference with confidence
- `services/bookmaker_service.py` — added create, update, get_by_slug methods
- `services/bonus_service.py` — new: create + update bonus logic
- `services/content_service.py` — added create method + validation
- `db/models.py` — added fields: `last_verified`/`data_source` on bookmakers, `data_source`/`confidence` on bonuses, `confidence` on content_references
- Updated `api/publish.py` — now uses `X-Internal-Key` header (was `X-API-Key`)
- Refactored blueprint structure: single shared `api_bp` in `api/__init__.py`, route modules import and decorate on it

**Architecture:** All routes delegate to services only — zero DB logic in routes. CLAUDE.md separation upheld.

**Tested (15 tests, all pass):**
1. POST /api/bookmakers — 201, creates bookmaker
2. POST /api/bookmakers dup slug — 409
3. PUT /api/bookmakers/{id} — 200, updates fields
4. PUT /api/bookmakers/999 — 404
5. GET /api/bookmakers/{slug} — 200, returns full bookmaker with bonuses
6. GET /api/bookmakers/nope — 404
7. POST /api/bonuses — 201, creates bonus with confidence
8. PUT /api/bonuses/{id} — 200, updates fields
9. PUT /api/bonuses/999 — 404
10. POST /api/content-references — 201, creates with confidence
11. GET /api/content-references?bookmaker_id=N — 200, returns refs
12. GET /api/bookmakers — 200, all active with nested bonuses
13. POST without X-Internal-Key — 401
14. POST missing required field — 400
15. POST /api/publish — 201, still works after refactor

**Violations found:** None

**Not done yet:**
- Routes (home, reviews, comparison, news, odds)
- Services (nav_service, odds_service)
- Templates (homepage, bookmaker_review, bonus_review, comparison, news, odds)
- Component templates
- Static CSS/JS files

---
