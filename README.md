# Web Scraper — FastAPI + React

A secure, full-stack web scraping application built with **FastAPI** (backend) and **React + Vite** (frontend). Users paste any public (no-login) website URL, preview what data is available (count, fields, sample rows), then set a limit and scrape — all without a blind full-site crawl.

## Features

- **Three scrapers**: E-commerce Products, Job Listings, and Scholarships & Internships
- **URL input box** — paste any public website URL (no login required)
- **Preview-first**: see estimated count, data fields, and sample rows before scraping
- **Limit enforcement**: caps results (1–200, default 20) — never follows pagination
- **Keyword filtering** (scholarships): filter results by custom keywords with minimum match threshold
- **Per-site CSV export**: each task saves a CSV named after the website domain
- **SQLite history**: past tasks tracked with duration, count, and CSV filename
- **CSV download**: streamed download of any saved CSV file
- **Secure backend**: URL validation, safe filenames (traversal-proof), CORS, SQLAlchemy ORM (no raw SQL), httpx with timeout + browser UA + politeness delay
- **Optional Playwright**: JS-rendering support via env flag (`USE_PLAYWRIGHT=true`)

## Tech Stack

- **Backend**: FastAPI, Uvicorn, SQLAlchemy + SQLite, Pydantic, httpx, BeautifulSoup4
- **Frontend**: React, Vite, TypeScript, Tailwind CSS
- **Storage**: SQLite (`backend/app.db`) + CSV files (`backend/data/`)

## Setup

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload   # runs on http://localhost:8000
```

API docs are available at `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm install
npm run dev                     # runs on http://localhost:5173
```

## Usage Flow

1. **Home** — select *E-commerce Products*, *Job Listings*, or *Scholarships & Internships*
2. **UrlForm** — paste a URL (pre-filled with a preset), click **Preview**
3. **PreviewPanel** — see estimated count, fields, and 3 sample rows
4. Set a **Limit** (default 20, max 200) and click **Scrape & Save**
5. **ResultsPanel** — view duration badge, data table, and **Download CSV** button

### Scholarships Scraper

The scholarships scraper includes additional filtering options:
- **Keywords**: comma-separated list of terms to filter results (e.g., "fully funded, PhD, STEM"). Leave empty to use default scholarship/internship keywords.
- **Minimum matches**: minimum number of keyword matches required (1–10). Higher values return fewer but more relevant results.

## API Reference

| Method | Endpoint | Body | Response |
|--------|----------|------|----------|
| POST | `/api/preview/ecommerce` | `{ "url": "string" }` | `PreviewResult` |
| POST | `/api/preview/jobs` | `{ "url": "string" }` | `PreviewResult` |
| POST | `/api/preview/scholarships` | `{ "url": "string" }` | `PreviewResult` |
| POST | `/api/scrape/ecommerce` | `{ "url": "string", "limit": int }` | `ScrapeResult` |
| POST | `/api/scrape/jobs` | `{ "url": "string", "limit": int }` | `ScrapeResult` |
| POST | `/api/scrape/scholarships` | `{ "url": "string", "limit": int }` | `ScrapeResult` |
| POST | `/api/scrape/scholarships/advanced` | `{ "url": "string", "limit": int, "keywords": "string", "min_score": int }` | `ScrapeResult` |
| GET | `/api/tasks` | — | `TaskOut[]` |
| GET | `/api/download/{filename}` | — | CSV file stream |
| GET | `/health` | — | `{ "status": "ok" }` |

### Response Models

```json
PreviewResult: {
  "domain": "books.toscrape.com",
  "estimated_count": 20,
  "fields": ["title", "price", "availability", "rating", "url"],
  "sample": [{ "title": "...", "price": "...", ... }]
}

ScrapeResult: {
  "task_id": 1,
  "type": "ecommerce",
  "url": "http://books.toscrape.com/",
  "domain": "books.toscrape.com",
  "count": 5,
  "duration_seconds": 1.56,
  "csv_filename": "books.toscrape.com_20260829_115538.csv",
  "data": [{ "title": "...", "price": "...", ... }]
}

TaskOut: {
  "id": 1,
  "type": "ecommerce",
  "url": "http://books.toscrape.com/",
  "domain": "books.toscrape.com",
  "csv_filename": "books.toscrape.com_20260829_115538.csv",
  "count": 5,
  "limit": 20,
  "duration_seconds": 1.56,
  "created_at": "2024-01-15T12:00:00"
}
```

## Project Structure

```
scraping-task-project/
├── backend/
│   ├── app/
│   │   ├── config.py            # Paths, limits, timeout, CORS origin, Playwright settings
│   │   ├── db.py                # SQLite engine + session
│   │   ├── models.py            # Task, EcommerceProduct, JobListing, Scholarship
│   │   ├── schemas.py           # Pydantic request/response models
│   │   ├── security.py          # URL validation, domain, safe filenames
│   │   ├── scrapers/
│   │   │   ├── base.py          # Core fetch/parse/limit/CSV/duration logic
│   │   │   ├── ecommerce.py     # Product parser (HTML + BeautifulSoup)
│   │   │   ├── jobs.py          # Jobs parser (JSON + HTML fallback)
│   │   │   ├── scholarship.py   # Scholarships & internships parser with keyword filtering
│   │   │   ├── filters.py       # Keyword filtering engine
│   │   │   └── browser.py       # Playwright JS-rendering support
│   │   ├── routers/
│   │   │   ├── scrape.py        # POST /preview/{type}, POST /scrape/{type}, POST /scrape/scholarships/advanced
│   │   │   └── download.py      # GET /tasks, GET /download/{filename}
│   │   └── main.py              # FastAPI app, CORS, router registration
│   ├── data/                    # Generated CSV files (gitignored)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.tsx              # App shell + state flow
│   │   ├── api.ts               # API client + TypeScript interfaces
│   │   ├── index.css            # Tailwind directives
│   │   ├── main.tsx
│   │   └── components/
│   │       ├── HomeCards.tsx    # Type selection cards
│   │       ├── UrlForm.tsx      # URL + Preview + Limit + Scrape + keyword filters
│   │       ├── PreviewPanel.tsx # Count, fields, sample rows
│   │       ├── ResultsPanel.tsx # Duration, table, CSV download
│   │       ├── DataTable.tsx    # Reusable data table
│   │       └── TaskHistory.tsx  # Past tasks from SQLite
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   └── package.json
├── README.md
├── ARCHITECTURE.md
├── DEVELOPER_GUIDE.md
└── .gitignore
```

## Notes & Risks

- **Arbitrary-site parsing**: preset parsers work best on sites with similar HTML/JSON structure (e.g., books.toscrape.com for e-commerce). Custom selectors are a future extension.
- **Preview estimate**: `estimated_count` reflects items on the first page only — it is not a whole-site count (intentional, avoids full crawl).
- **No pagination following**: scrapers parse only the first page and stop at the limit.
- **Arbeitnow API**: the `arbeitnow.com/api` endpoint was listed as a preset but has since been discontinued (now a JS-rendered SPA). The jobs scraper supports any public JSON or HTML job listing URL.
- **Playwright fallback**: optional JS-rendering support enabled via `USE_PLAYWRIGHT=true` env var. Requires `pip install playwright` and `playwright install chromium`.
- **Scholarship keyword filtering**: the scholarships scraper uses keyword matching to filter results. Default keywords cover common scholarship/internship terms. Custom keywords can be provided for targeted scraping.
