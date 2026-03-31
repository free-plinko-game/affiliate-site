# CLAUDE.md — affiliate-site

## Architectural Principles (Non-Negotiable)
This codebase follows SOLID principles and strict separation of concerns.

- **Single responsibility** — every module, class and function does one thing only
- **Routes** — handle HTTP only, no business logic
- **Business logic** — lives in services/ only
- **Database logic** — lives only in db/ models via SQLAlchemy
- **Templates** — render data only, no logic
- **No function does more than one thing** — if it needs a comment to explain a second responsibility, split it

Any code that violates these principles should be flagged and refactored immediately.

---

## Session Logging (Non-Negotiable)
After every session, update `done.md` in the repo root with:
- What was built or changed
- What was tested and the result
- Any violations found and fixed
- What is explicitly NOT done yet / waiting for next sprint

---

## What this repo is
The actual affiliate website product that end users visit. Serves dynamic pages from Postgres via Jinja2 templates. Exposes an internal API that the agent system uses to publish content and manage bookmaker data. This is the product — the other codebases exist to build and improve it.

This repo does NOT contain agent logic. Content and brand data arrive via the internal API only.

---

## Stack
- Python
- Flask
- Jinja2 templates
- Postgres (bookmakers, bonuses, pages, odds, content_references, site_config)
- SQLAlchemy (ORM)
- Nginx (serves static assets, proxies Flask)
- Deployed on 68.183.44.120

---

## Repo Structure
```
affiliate-site/
├── CLAUDE.md
├── done.md
├── .env
├── .gitignore
├── requirements.txt
├── app.py
├── api/
│   ├── publish.py          ← content publish endpoint
│   └── brands.py           ← bookmaker/bonus CRUD endpoints
├── routes/
│   ├── home.py
│   ├── reviews.py
│   ├── comparison.py
│   ├── guides.py
│   ├── news.py
│   └── odds.py
├── services/
│   ├── bookmaker_service.py
│   ├── bonus_service.py
│   ├── content_service.py
│   ├── odds_service.py
│   └── nav_service.py
├── db/
│   ├── models.py
│   └── seed.py
├── templates/
│   ├── base.html
│   ├── homepage.html
│   ├── bookmaker_review.html
│   ├── bonus_review.html
│   ├── comparison.html
│   ├── guide.html
│   ├── news.html
│   ├── odds.html
│   └── components/
│       ├── bookmaker_card.html
│       ├── bonus_card.html
│       ├── comparison_table.html
│       ├── star_rating.html
│       ├── pros_cons.html
│       ├── faq_accordion.html
│       ├── cta_button.html
│       ├── expert_verdict.html
│       └── responsible_gambling_bar.html
└── static/
    ├── css/
    │   ├── site.css
    │   ├── components.css
    │   └── mobile.css
    ├── js/
    │   └── site.js
    └── img/
        └── logos/
```

---

## Postgres Schema

### bookmakers
```sql
CREATE TABLE bookmakers (
  id                  SERIAL PRIMARY KEY,
  name                TEXT NOT NULL,
  slug                TEXT UNIQUE NOT NULL,
  logo_url            TEXT,
  affiliate_link      TEXT,
  rating              NUMERIC(3,1),
  founded             INTEGER,
  licence             TEXT,
  min_deposit_naira   INTEGER,
  payment_methods     TEXT[],
  withdrawal_time     TEXT,
  available_nigeria   BOOLEAN DEFAULT TRUE,
  active              BOOLEAN DEFAULT TRUE,
  last_verified       TIMESTAMP,
  data_source         TEXT,
  created_at          TIMESTAMP DEFAULT NOW()
);
```

### bonuses
```sql
CREATE TABLE bonuses (
  id                    SERIAL PRIMARY KEY,
  bookmaker_id          INTEGER REFERENCES bookmakers(id),
  bonus_type            TEXT,
  bonus_value           TEXT,
  wagering_requirement  TEXT,
  min_deposit_naira     INTEGER,
  promo_code            TEXT,
  expiry_days           INTEGER,
  last_verified         TIMESTAMP,
  data_source           TEXT,
  confidence            TEXT,
  active                BOOLEAN DEFAULT TRUE
);
```

### pages
```sql
CREATE TABLE pages (
  id              SERIAL PRIMARY KEY,
  site_id         TEXT NOT NULL,
  slug            TEXT NOT NULL,
  url_prefix      TEXT,
  title           TEXT,
  meta_description TEXT,
  content         TEXT,
  template        TEXT,
  word_count      INTEGER,
  target_kw       TEXT,
  pipeline_run_id TEXT,
  published_at    TIMESTAMP,
  updated_at      TIMESTAMP DEFAULT NOW(),
  active          BOOLEAN DEFAULT TRUE
);
```

### odds_snapshots
```sql
CREATE TABLE odds_snapshots (
  id            SERIAL PRIMARY KEY,
  bookmaker_id  INTEGER REFERENCES bookmakers(id),
  event_name    TEXT,
  market        TEXT,
  odds_value    NUMERIC(6,2),
  captured_at   TIMESTAMP DEFAULT NOW()
);
```

### content_references
```sql
CREATE TABLE content_references (
  id            SERIAL PRIMARY KEY,
  bookmaker_id  INTEGER REFERENCES bookmakers(id),
  entity_type   TEXT,
  fact          TEXT,
  value         TEXT,
  source        TEXT,
  confidence    TEXT,
  last_updated  TIMESTAMP DEFAULT NOW()
);
```

### site_config
```sql
CREATE TABLE site_config (
  id            SERIAL PRIMARY KEY,
  site_id       TEXT UNIQUE NOT NULL,
  top_picks     INTEGER[],
  featured_bonus INTEGER REFERENCES bonuses(id),
  nav_structure JSONB,
  updated_at    TIMESTAMP DEFAULT NOW()
);
```

---

## Internal API

All endpoints require `X-Internal-Key` header. Reject without it.

### Content Publishing
```
POST /api/publish
  body: {
    "site_id": "nigeriawager.com",
    "slug": "best-sports-betting-sites-nigeria",
    "url_prefix": "/sports-betting/",
    "title": "Best Sports Betting Sites in Nigeria",
    "content": "<article>...</article>",
    "meta_description": "...",
    "template": "comparison",
    "target_kw": "best sports betting sites Nigeria",
    "pipeline_run_id": "abc123",
    "word_count": 2400
  }
  returns: { "success": true, "data": { "page_id": 12, "url": "..." } }
```

### Bookmaker Data (Read)
```
GET /api/bookmakers
  returns: all active bookmakers with bonuses, sorted by rating

GET /api/bookmakers/{slug}
  returns: single bookmaker with full data

GET /api/content-references?bookmaker_id=1
  returns: content references for a bookmaker
```

### Bookmaker Data (Write — Brand Data Agent)
```
POST /api/bookmakers
  body: {
    "name": "22Bet",
    "slug": "22bet",
    "rating": 4.2,
    "licence": "NLRC",
    "min_deposit_naira": 100,
    "payment_methods": ["bank transfer", "OPay", "PalmPay"],
    "withdrawal_time": "1-3 days",
    "data_source": "bettingsites.ng",
    "last_verified": "2026-03-30T17:00:00"
  }
  returns: { "success": true, "data": { "id": 6, "slug": "22bet" } }

PUT /api/bookmakers/{id}
  body: fields to update (partial update allowed)
  returns: { "success": true, "data": { updated bookmaker } }

POST /api/bonuses
  body: {
    "bookmaker_id": 6,
    "bonus_type": "welcome",
    "bonus_value": "₦50,000",
    "wagering_requirement": "5x",
    "min_deposit_naira": 100,
    "confidence": "high",
    "data_source": "bettingsites.ng",
    "last_verified": "2026-03-30T17:00:00"
  }
  returns: { "success": true, "data": { "id": 8 } }

PUT /api/bonuses/{id}
  body: fields to update
  returns: { "success": true, "data": { updated bonus } }

POST /api/content-references
  body: {
    "bookmaker_id": 6,
    "entity_type": "payment",
    "fact": "supports OPay deposits",
    "value": "true",
    "source": "bettingsites.ng",
    "confidence": "high"
  }
  returns: { "success": true, "data": { "id": 12 } }
```

---

## Response Format
```json
{ "success": true, "data": { ... } }
{ "success": false, "error": "Human readable message" }
```

Never return 500. All failures caught and returned as success:false.

---

## The Six Page Templates

### 1. Homepage
- Hero + tagline
- Top picks comparison table (from site_config.top_picks)
- Featured bonus card
- Latest published guides
- Category nav cards
- Responsible gambling bar

### 2. Bookmaker Review
- Star rating + quick verdict
- Pros/cons table
- Welcome bonus card + CTA
- Detailed breakdown sections
- Expert verdict box
- Alternatives (3 bookmakers)
- FAQ accordion
- Responsible gambling section

### 3. Bonus Review
- Bonus value hero (₦ large type)
- Step-by-step claim guide
- Wagering requirements breakdown
- Pros/cons
- CTA button
- T&Cs + expiry

### 4. Evergreen Comparison
- Intro with target KW
- Ranked comparison table
- Per-bookmaker sections
- Expert commentary
- FAQ accordion
- CTAs throughout

### 5. News Doorway
- Clean article layout
- Author byline + last updated
- Related bookmaker CTAs
- Related articles
- Breadcrumb

### 6. Odds Comparison
- Event/market selector
- Odds table (bookmaker logos + values)
- Best odds highlighted green
- Last updated timestamp
- Placeholder until odds API integrated

---

## On-Page Conversion Components

### Comparison Table
- Columns: Rank, Bookmaker, Bonus, Rating, Min Deposit, CTA
- Mobile: condensed to 3 columns, horizontal scroll
- CTA: "Visit [Name] →" green button
- T&Cs below

### Bonus Card
- Bookmaker logo
- Bonus value (large, prominent)
- Key terms (wagering, min deposit)
- "Claim Bonus →" CTA
- Last verified date
- T&Cs small print

### CTA Button
- Green background, white text
- Always opens affiliate link
- 18+ and T&Cs note below

### Expert Verdict Box
- Star rating
- One paragraph verdict
- "Bottom line:" bold
- Recommended for: [audience]

### Responsible Gambling Bar
- Fixed footer ALL pages
- "18+ | Gamble Responsibly | NLRC Licensed"
- Never dismissable

---

## Design Spec

### Colours (nigeriawager.com)
```css
--bg-primary:     #ffffff
--bg-secondary:   #f8f9fa
--bg-dark:        #1a1a2e
--accent-green:   #008751    /* Nigerian flag green */
--accent-gold:    #f5a623    /* CTA buttons */
--text-primary:   #1a1a1a
--text-secondary: #666666
--border:         #e0e0e0
--rating-star:    #ffc107
```

### Typography
```css
--font-heading: 'Inter', sans-serif
--font-body:    'Inter', sans-serif
--font-size-base: 16px
```

### Mobile First
- All layouts mobile-first
- Tables scroll horizontally on mobile
- CTA buttons full width on mobile
- Touch targets minimum 44px

---

## Nigerian Market Config
```
Site:        nigeriawager.com
Currency:    ₦ (Naira)
Regulatory:  NLRC
Bookmakers:  Bet9ja, SportyBet, 1xBet Nigeria, Betking, Parimatch Nigeria (+ growing)
Mobile:      Primary device
Payment:     OPay, PalmPay, bank transfer, USSD
```

---

## Environment Variables (.env)
```
DATABASE_URL=postgresql://affiliateuser:newpassword123@68.183.44.120/affiliatesite
FLASK_PORT=5002
FLASK_DEBUG=false
SITE_ID=nigeriawager.com
INTERNAL_API_KEY=
```

---

## .gitignore
```
.env
__pycache__/
*.pyc
.venv/
```

---

## Key Rules for Claude Code
- All DB access through SQLAlchemy models only — no raw SQL in routes
- Routes delegate to services — no DB calls in routes
- Templates render only — no logic in Jinja2
- All write endpoints require X-Internal-Key header
- All bookmaker affiliate links tracked — never hardcode untracked URLs
- Responsible gambling bar on every page — non-negotiable
- Brand Data Agent writes go through api/brands.py only
- Never delete bookmakers — set active=False only
- Confidence field required on all Brand Data Agent writes
- Low confidence data flagged, never auto-published to live pages
- Mobile-first CSS — test every component at 375px