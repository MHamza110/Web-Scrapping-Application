# Architecture

## Goal & Scope

This project implements a **full-stack web scraping application** with three scrapers:

1. **E-commerce Products** — scrapes product listings (title, price, availability, rating, URL).
2. **Job Listings** — scrapes job postings (title, company, location, tags, URL, posted date).
3. **Scholarships & Internships** — extracts scholarship, internship, grant, and fellowship opportunities from any public website using keyword filtering.

The user pastes any **public (no-login)** website URL, previews the available data (count, fields, sample rows), then sets a **limit** and scrapes — with hard guarantees that no full-site crawl occurs.

Key constraints from the planning session:
- No login or JavaScript interaction required on target sites.
- Preview must be side-effect free (no CSV write, no DB insert).
- Scrapers must **not follow pagination** — first page only, capped at `limit`.
- CSV files named after the website domain, stored in `backend/data/`.
- SQLite (`backend/app.db`) tracks task history.
- Keyword filtering for scholarships reduces false positives.

## Planning Summary

The project was planned iteratively with the following key decisions:

| Decision | Rationale |
|----------|-----------|
| **FastAPI + React** (not Next.js) | User confirmed full-stack separation: FastAPI backend + React frontend. Clean API boundary, independent dev servers. |
| **SQLite** | Zero-setup file-based DB for task history. No external service needed. |
| **Local CSV per site** | User requirement: one CSV per scraping task, named by domain, stored locally for export. |
| **URL input box** | User pastes any public site URL — no need to visit the site manually. "secure aur string" clarified as "secure + robust backend." |
| **Preview-first + Limit** | Transparency before scraping + hard cap prevents accidental full-site crawl. |
| **Tailwind CSS** | Modern UI without heavy component libraries. No pre-built React component framework needed. |
| **Python backend language** | Project directory confirmed as a Python/FastAPI learning workspace. |

### Clarifications from Planning

- **"secure aur string"** → user confirmed this means **"secure + robust backend"**: input validation, safe filenames, CORS, ORM (no injection), request timeouts.
- **Target sites** → `books.toscrape.com` (e-commerce, fully functional) and `arbeitnow.com/api` (jobs. *Note: the arbeitnow.com API has since been discontinued — see Risks.)
- **Frontend port** → `localhost:5173` (Vite default). **Backend port** → `localhost:8000`.
- **Scheduling** → out of scope. Manual trigger only.
- **Login** → not supported. Only public (non-auth) scraping.

## Decisions & Why

### FastAPI (backend)
- **ASGI-first**: async scrapers use `httpx.AsyncClient` for concurrent fetch capability.
- **Auto-generated OpenAPI docs** at `/docs` and `/redoc`.
- **Uvicorn** as the ASGI server (standard for FastAPI).

### SQLAlchemy + SQLite
- **ORM-only access** — no raw SQL strings anywhere, preventing SQL injection by design.
- `check_same_thread=False` for async compatibility.
- Stores `Task` records with duration, count, limit, filename, timestamps.

### Pydantic
- **Request validation**: `PreviewRequest` validates URL scheme (http/https only). `ScrapeRequest` clamps `limit` to `[1, 200]` (default 20).
- **Response serialization**: all endpoint responses use Pydantic models, ensuring clean JSON output.

### httpx (async HTTP client)
- **Timeout**: 15s per request (`REQUEST_TIMEOUT`).
- **Browser User-Agent**: avoids simple bot blocks.
- **Politeness delay**: 0.5s between requests (`REQUEST_DELAY`).

### BeautifulSoup4
- HTML parsing for e-commerce product listings.
- Robust CSS selector-based extraction.

### React + Vite + TypeScript + Tailwind
- **Vite**: fast HMR dev server, optimized production build.
- **TypeScript**: compile-time type safety for API contracts.
- **Tailwind**: utility-first styling — modern UI without component library bloat.

## Stack & Libraries

### Backend

| Library | Version | Purpose |
|---------|---------|---------|
| FastAPI | >=0.110 | Web framework, ASGI, auto OpenAPI |
| Uvicorn | >=0.29 | ASGI server |
| SQLAlchemy | >=2.0 | ORM → SQLite, parameterized queries |
| Pydantic | >=2.6 | Request/response validation |
| httpx | >=0.27 | Async HTTP client with timeout |
| BeautifulSoup4 | >=4.12 | HTML parsing |
| charset-normalizer | (dep) | Encoding detection for HTTP responses |

### Frontend

| Library | Version | Purpose |
|---------|---------|---------|
| React | ^18.3 | UI framework |
| Vite | ^5.3 | Dev server + build tool |
| TypeScript | ^5.4 | Type safety |
| Tailwind CSS | ^3.4 | Styling |
| React Icons | ^5.2 | Icon components |

## Complete Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        React UI (localhost:5173)                │
│                                                                  │
│  HomeCards          UrlForm           PreviewPanel      ResultsPanel │
│  (3 cards)          (URL + Preview    (count + fields   (duration, table,
│                     + Limit + Scrape   + 3 sample rows)   CSV download)     │
│                     + keyword filters)                              │
│         │                  │                   │                │       │
│         └──────────────────┼───────────────────┼────────────────┘       │
│                            │                   │                        │
│                            ▼                   ▼                        │
│                    POST /api/preview/{type}  POST /api/scrape/{type}  │
│                              │                    │                     │
│                              ▼                    ▼                     │
├─────────────────────────────────────────────────────────────────────────┤
│                     FastAPI Backend (localhost:8000)                     │
│                                                                      │
│  routers/scrape.py                                              │
│    ├─ POST /api/preview/{type}  →  pure inspection (no save)       │
│    ├─ POST /api/scrape/{type}   →  fetch → parse → CSV → DB → JSON  │
│    └─ POST /api/scrape/scholarships/advanced  →  keyword filtering  │
│                                                                      │
│  routers/download.py                                             │
│    ├─ GET /api/tasks          →  SQLite task history            │
│    └─ GET /api/download/{file} →  stream CSV from data/          │
│                                                                      │
│  scrapers/                                                        │
│    ├─ base.py  →  httpx fetch (UA, timeout, delay)               │
│    │             BeautifulSoup/lxml parse • limit enforcement    │
│    │             CSV write • duration measurement • DB save       │
│    ├─ ecommerce.py →  product parser (article.product_pod)        │
│    ├─ jobs.py →  JSON parser (arbeitnow format) + HTML fallback │
│    ├─ scholarship.py →  scholarship/internship parser            │
│    ├─ filters.py  →  keyword filtering engine                    │
│    └─ browser.py  →  Playwright JS-rendering support            │
│                                                                      │
│  security.py  →  URL validation, domain extraction, filename      │
│                   sanitization, path traversal prevention          │
│                                                                      │
│  models.py    →  Task, EcommerceProduct, JobListing, Scholarship   │
│  schemas.py   →  PreviewRequest, ScrapeRequest, PreviewResult,     │
│                   ScrapeResult, TaskOut, ScholarshipRequest (Pydantic)│
└─────────────────────────────────────────────────────────────────────────┘
│                                                                      │
│  Storage:                                                    │
│    • SQLite:  backend/app.db  (task history)                   │
│    • CSV:     backend/data/<domain>_<timestamp>.csv  (scraped data)│
│                                                                      │
└─────────────────────────────────────────────────────────────────────────┘
```

### Request Flow: Preview

```
1. User enters URL in UrlForm, clicks "Preview"
2. Frontend → POST /api/preview/{type} { "url": "..." }
3. Router validates URL via security.validate_url() (http/https only)
4. Scraper fetches first page ONLY (httpx, browser UA, 15s timeout, 0.5s delay)
5. Parser extracts ALL records from first page (no pagination follow)
6. Returns { domain, estimated_count, fields, sample[3] } — NO CSV, NO DB write
7. Frontend renders PreviewPanel
```

### Request Flow: Scrape

```
1. User sets Limit, clicks "Scrape & Save"
2. Frontend → POST /api/scrape/{type} { "url": "...", "limit": N }
3. Pydantic clamps limit to [1, 200] (default 20)
4. Scraper fetches first page, parses, truncates to limit (NO pagination follow)
5. Writes CSV: data/<sanitized_domain>_<YYYYMMDD_HHMMSS>.csv
6. Inserts Task row into SQLite (type, url, domain, filename, count, limit, duration)
7. Returns { task_id, type, url, domain, count, duration, csv_filename, data[] }
8. Frontend renders ResultsPanel with table + Download button
```

### Request Flow: Download

```
1. User clicks "Download CSV"
2. Frontend → GET /api/download/{filename}
3. Router validates filename: no path separators, no "..", must end in .csv
4. Resolves path within data/ directory (path traversal check)
5. Returns FileResponse (streams CSV to browser)
```

## Data Models (SQLite)

### Task
| Column | Type | Description |
|--------|------|-------------|
| id | Integer (PK) | Auto-increment primary key |
| type | String | "ecommerce" or "jobs" |
| url | String | Target website URL |
| domain | String | Extracted domain |
| csv_filename | String | CSV filename in data/ |
| count | Integer | Records scraped |
| limit | Integer | Requested limit |
| duration_seconds | Float | Scrape duration |
| created_at | DateTime | Task timestamp |

### EcommerceProduct
| Column | Type | Description |
|--------|------|-------------|
| id | Integer (PK) | Primary key |
| task_id | Integer (FK→Task) | Linked task |
| title | String | Product title |
| price | String | Price with currency |
| availability | String | Stock status |
| rating | String | Star rating (e.g., "Three") |
| url | String | Product page URL |

### JobListing
| Column | Type | Description |
|--------|------|-------------|
| id | Integer (PK) | Primary key |
| task_id | Integer (FK→Task) | Linked task |
| title | String | Job title |
| company | String | Company name |
| location | String | Job location |
| tags | String | Comma-separated tags |
| url | String | Job posting URL |
| posted | String | Posted date |

### Scholarship
| Column | Type | Description |
|--------|------|-------------|
| id | Integer (PK) | Primary key |
| task_id | Integer (FK→Task) | Linked task |
| title | String | Scholarship/internship title |
| organization | String | Providing organization |
| deadline | String | Application deadline |
| eligibility | String | Eligibility criteria |
| amount | String | Award amount |
| description | String | Description (up to 500 chars) |
| url | String | Detail page URL |
| country | String | Country/location |
| tags | String | Matched keywords/tags |
| posted_date | String | Posted date |

## File-by-File Breakdown

### Backend

| File | Responsibility |
|------|---------------|
| `app/config.py` | Centralized config: `DATA_DIR`, `DB_PATH`, `CORS_ORIGIN`, `DEFAULT_LIMIT`, `MAX_LIMIT`, `REQUEST_TIMEOUT`, `REQUEST_DELAY`, `BROWSER_UA`, `USE_PLAYWRIGHT`, `PLAYWRIGHT_HEADLESS`, `PLAYWRIGHT_TIMEOUT` |
| `app/db.py` | SQLAlchemy `engine`, `SessionLocal`, `Base` |
| `app/models.py` | ORM models: `Task`, `EcommerceProduct`, `JobListing`, `Scholarship` |
| `app/schemas.py` | Pydantic schemas: `PreviewRequest`, `ScrapeRequest`, `PreviewResult`, `ScrapeResult`, `TaskOut`, `ScholarshipRequest` |
| `app/security.py` | `validate_url()` (scheme check), `domain_from_url()`, `safe_filename()` (sanitize to `[A-Za-z0-9._-]`), `is_safe_data_filename()` (traversal check) |
| `app/scrapers/base.py` | `BaseScraper`: async httpx client, `fetch()`, abstract `parse()`, `preview()` (no-save inspection), `scrape()` (parse → limit → CSV → DB → result), `resolve()` (safe file path resolution) |
| `app/scrapers/ecommerce.py` | `EcommerceScraper`: BeautifulSoup parser for `article.product_pod` |
| `app/scrapers/jobs.py` | `JobsScraper`: JSON parser (arbeitnow format) + HTML fallback (`.job-card` selectors) |
| `app/scrapers/scholarship.py` | `ScholarshipScraper`: extracts scholarships/internships with keyword filtering |
| `app/scrapers/filters.py` | `filter_records()`, `score_item()`, `is_scholarship_or_internship()` — keyword filtering engine |
| `app/scrapers/browser.py` | `PlaywrightScraper`: optional JS-rendering support via Playwright |
| `app/routers/scrape.py` | Endpoints: `POST /api/preview/{type}`, `POST /api/scrape/{type}`, `POST /api/scrape/scholarships/advanced` |
| `app/routers/download.py` | Endpoints: `GET /api/tasks`, `GET /api/download/{filename}` |
| `app/main.py` | FastAPI app factory: CORS middleware, router registration, `Base.metadata.create_all()` |
| `requirements.txt` | Python dependencies |

### Frontend

| File | Responsibility |
|------|---------------|
| `src/App.tsx` | App shell: state management (home → preview → results flow), type selection, keyword/minScore state |
| `src/api.ts` | API client functions + TypeScript interfaces for all response models |
| `src/components/HomeCards.tsx` | Three selection cards (E-commerce / Jobs / Scholarships) with icons |
| `src/components/UrlForm.tsx` | URL input, Preview button, Limit input, Scrape button, keyword filters (scholarships), loading states |
| `src/components/PreviewPanel.tsx` | Estimated count, fields badges, 3 sample rows table |
| `src/components/ResultsPanel.tsx` | Duration badge, summary, data table, CSV download card |
| `src/components/DataTable.tsx` | Reusable data table with URL link rendering |
| `src/components/TaskHistory.tsx` | Past tasks from `/api/tasks` with CSV download links |

## Security Measures

1. **URL Validation**: `validate_url()` restricts to `http`/`https` schemes, rejects malformed URLs.
2. **Safe Filenames**: `safe_filename()` strips all characters except `[A-Za-z0-9._-]`, preventing shell injection and weird filenames.
3. **Path Traversal Prevention**: `is_safe_data_filename()` rejects filenames with `/`, `\`, or `..`. `resolve()` uses `Path.resolve()` and verifies the result is within `DATA_DIR`.
4. **CORS**: restricted to `http://localhost:5173` only.
5. **ORM (no raw SQL)**: all database operations use SQLAlchemy ORM — parameterized queries automatically.
6. **HTTP Timeouts**: 15s timeout on all outgoing requests.
7. **Pydantic Validation**: URL and limit are validated at the framework level before reaching scraper code.

## Risks & Future Extensions

### Risks
- **Arbitrary site parsing**: preset parsers are optimized for books.toscrape.com (e-commerce) and JSON job APIs (jobs). Other sites with different HTML structure yield empty or partial results. **Custom CSS selector configuration** is a future extension.
- **Preview estimate**: `estimated_count` is first-page only (intentional — avoids full-site crawl). Users should understand this is an estimate.
- **Arbeitnow API discontinuation**: the `arbeitnow.com/api` endpoint (planned preset) is no longer available. The jobs scraper supports any JSON or HTML job listing URL. See Note below.
- **Site blocks**: some sites block scrapers. The browser UA + short delay mitigates simple blocks. **Playwright** (JS rendering) is an optional future fallback.
- **Rate limiting**: no rate-limiting or proxy rotation. Production use would need these.

### Future Extensions
- **Custom selectors**: let users specify CSS selectors for title, price, etc.
- **Scheduling**: periodic scraping (APScheduler/Celery beat) — explicitly out of scope now.
- **Authentication**: support authenticated scraping (cookies, headers).
- **Proxy rotation**: rotate IP addresses for large-scale scraping.
- **Streaming results**: return records as a stream for large limits.
- **Multi-page scraping**: optional pagination following with depth limit.

### Note on arbeitnow.com

The `arbeitnow.com/api` endpoint was the planned default for the jobs scraper. As of 2026, the endpoint redirects to the main website (a JS-rendered SPA with no server-side job data and no public JSON API). The jobs scraper is designed to work with **any** public JSON job API (e.g., returns `{"data": [...jobs...]}`) or HTML job boards (with `.job-card` elements). Users can paste any such URL.
