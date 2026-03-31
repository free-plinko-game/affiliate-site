# CLAUDE.md — affiliate-site

## Architectural Principles (Non-Negotiable)
This codebase follows SOLID principles and strict separation of concerns.

- **Single responsibility** — every module, class and function does one thing only
- **Routes** — handle HTTP only, no business logic
- **Business logic** — lives in services/ only
- **Database logic** — lives only in db/ models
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
The actual affiliate website product that end users visit. Serves dynamic pages from Postgres data via Jinja2 templates. Exposes an internal API that the agent system publishes content through. This is the product — the other three codebases exist to build and improve it.

This repo does NOT contain any agent logic. It does NOT talk to affiliate-mcp directly. Content arrives via the internal publish API only.

---

## Stack
- Python
- Flask
- Jinja2 templates
- Postgres (bookmakers, bonuses, content, odds)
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
├── app.py                      ← Flask app entry point
├── api/
│   └── publish.py              ← internal API for agents to push content
├── routes/
│   ├── home.py                 ← homepage route
│   ├── reviews.py              ← bookmaker + bonus review routes
│   ├── comparison.py           ← comparison page routes
│   ├── guides.py               ← evergreen guide routes
│   ├── news.py                 ← news doorway routes
│   └── odds.py                 ← odds comparison routes
├── services/
│   ├── bookmaker_service.py    ← bookmaker data logic
│   ├── bonus_service.py        ← bonus data logic
│   ├── content_service.py      ← article/page data logic
│   ├── odds_service.py         ← odds data logic (API-fed later)
│   └── nav_service.py          ← navigation + site structure
├── db/
│   ├── models.py               ← SQLAlchemy models
│   └── seed.py                 ← seed Nigerian bookmaker data
├── templates/
│   ├── base.html               ← site shell (nav, footer, CSS)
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
    │   ├── site.css            ← global styles
    │   ├── components.css      ← component styles
    │   └── mobile.css          ← mobile overrides
    ├── js/
    │   └── site.js             ← minimal JS
    └── img/
        └── logos/              ← bookmaker logos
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
  created_at          TIMESTAMP DEFAULT NOW()
);
```

### bonuses
```sql
CREATE TABLE bonuses (
  id                    SERIAL PRIMARY KEY,
  bookmaker_id          INTEGER REFERENCES bookmakers(id),
  bonus_type            TEXT,  -- 'welcome', 'reload', 'free_bet', 'cashback'
  bonus_value           TEXT,  -- e.g. '₦100,000'
  wagering_requirement  TEXT,  -- e.g. '10x'
  min_deposit_naira     INTEGER,
  promo_code            TEXT,
  expiry_days           INTEGER,
  last_verified         TIMESTAMP,
  active                BOOLEAN DEFAULT TRUE
);
```

### pages
```sql
CREATE TABLE pages (
  id              SERIAL PRIMARY KEY,
  site_id         TEXT NOT NULL,  -- 'nigeriawager.com'
  slug            TEXT NOT NULL,
  url_prefix      TEXT,
  title           TEXT,
  meta_description TEXT,
  content         TEXT,           -- HTML content from Writer agent
  template        TEXT,           -- 'guide', 'review', 'comparison', 'news'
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
  entity_type   TEXT,   -- 'bonus', 'feature', 'payment', 'stat'
  fact          TEXT,
  value         TEXT,
  source        TEXT,
  last_updated  TIMESTAMP DEFAULT NOW()
);
```

### site_config
```sql
CREATE TABLE site_config (
  id            SERIAL PRIMARY KEY,
  site_id       TEXT UNIQUE NOT NULL,
  top_picks     INTEGER[],  -- array of bookmaker ids
  featured_bonus INTEGER REFERENCES bonuses(id),
  nav_structure JSONB,
  updated_at    TIMESTAMP DEFAULT NOW()
);
```

---

## The Six Page Templates

### 1. Homepage (`homepage.html`)
```
- Hero section with site tagline
- Top picks comparison table (from site_config.top_picks)
- Featured bonus card
- Latest published guides/articles
- Category navigation cards
- Responsible gambling bar
```

### 2. Bookmaker Review (`bookmaker_review.html`)
```
- Star rating + quick verdict
- Pros/cons table
- Welcome bonus card with CTA
- Detailed breakdown sections (sports, markets, app, payments)
- Expert verdict box
- Alternatives (3 other bookmakers)
- FAQ accordion
- Responsible gambling section
- T&Cs
```

### 3. Bonus Review (`bonus_review.html`)
```
- Bonus value hero (₦100,000 in large type)
- Step-by-step claim guide
- Wagering requirements breakdown
- Pros/cons
- CTA button
- Related bonuses
- T&Cs + expiry
```

### 4. Evergreen Comparison (`comparison.html`)
```
- Intro paragraph with target KW
- Ranked comparison table (filterable later)
- Per-bookmaker section with mini-review
- Expert commentary
- FAQ accordion
- CTA buttons throughout
```

### 5. News Doorway (`news.html`)
```
- Clean article layout
- Author byline + last updated
- Related bookmaker CTAs in sidebar
- Related articles
- Breadcrumb
```

### 6. Odds Comparison (`odds.html`)
```
- Event/market selector
- Live odds table (bookmaker logos + odds values)
- Best odds highlighted in green
- Last updated timestamp
- Link to bookmaker reviews
- Placeholder data until odds API integrated
```

---

## On-Page Conversion Components

### Comparison Table (`comparison_table.html`)
```
Columns: Rank, Bookmaker, Bonus, Rating, Min Deposit, CTA
- Sortable by rating or bonus value
- Mobile: condensed to 3 columns
- CTA: "Visit [Name] →" in green
- T&Cs below table
```

### Bonus Card (`bonus_card.html`)
```
- Bookmaker logo
- Bonus value (large, prominent)
- Key terms (wagering, min deposit)
- "Claim Bonus →" CTA button
- T&Cs in small print
- Last verified date
```

### CTA Button (`cta_button.html`)
```
- Green background, white text
- "Visit [Bookmaker] →" or "Claim Bonus →"
- Always opens affiliate link
- 18+ and T&Cs note below
```

### Expert Verdict Box (`expert_verdict.html`)
```
- Highlighted box with star rating
- One paragraph verdict
- "Bottom line:" in bold
- Recommended for: [audience type]
```

### Responsible Gambling Bar (`responsible_gambling_bar.html`)
```
- Fixed footer on all pages
- "18+ | Gamble Responsibly | NLRC Licensed"
- BeGambleAware equivalent for Nigeria
- Always visible, never dismissable
```

---

## Internal Publish API

Agents publish content through this API — not directly to the filesystem.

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
  returns: {
    "success": true,
    "data": {
      "page_id": 12,
      "url": "https://nigeriawager.com/sports-betting/best-sports-betting-sites-nigeria/",
      "status": "published"
    }
  }

GET /api/bookmakers
  returns: list of active bookmakers with bonuses
  (agents call this before writing to get accurate data)

GET /api/content-references?bookmaker_id=1
  returns: content_references for a bookmaker
  (Writer calls this to get verified facts)
```

---

## Design Spec

### Colour Palette (nigeriawager.com)
```css
--bg-primary:     #ffffff
--bg-secondary:   #f8f9fa
--bg-dark:        #1a1a2e
--accent-green:   #008751    /* Nigerian flag green */
--accent-gold:    #f5a623    /* CTA buttons */
--text-primary:   #1a1a1a
--text-secondary: #666666
--border:         #e0e0e0
--success:        #28a745
--rating-star:    #ffc107
```

### Typography
```css
--font-heading:  'Inter', sans-serif (bold, clear)
--font-body:     'Inter', sans-serif (readable)
--font-size-base: 16px (mobile-first)
```

### Mobile First
- All layouts mobile-first
- Comparison tables scroll horizontally on mobile
- CTA buttons full width on mobile
- Font size minimum 16px (Nigerian mobile users)
- Touch targets minimum 44px

---

## Nigerian Market Config

```
Site:        nigeriawager.com
Currency:    ₦ (Naira)
Regulatory:  NLRC
Language:    English (Nigerian)
Bookmakers:  Bet9ja, SportyBet, 1xBet Nigeria, Betking, Parimatch Nigeria
Mobile:      Primary device for Nigerian users
Payment:     OPay, PalmPay, bank transfer, USSD
```

---

## Environment Variables (.env)
```
DATABASE_URL=postgresql://user:pass@localhost/affiliatesite
FLASK_PORT=5002
FLASK_DEBUG=false
SITE_ID=nigeriawager.com
INTERNAL_API_KEY=          ← agents must include this header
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
- All database access through SQLAlchemy models only — no raw SQL in routes
- Routes delegate to services — no DB calls in routes
- Templates render only — no business logic in Jinja2 templates
- Internal publish API requires INTERNAL_API_KEY header — reject without it
- All bookmaker affiliate links tracked — never hardcode untracked URLs
- Responsible gambling bar present on every page — non-negotiable
- Content from agents stored as-is in pages table — templates wrap it
- Odds table shows placeholder data until real API integrated
- Mobile-first CSS always — test every component at 375px width
