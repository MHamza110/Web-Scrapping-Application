# Scholarship & Internship Scraper - Implementation Plan

## Goal
Add a single new scraper type that takes ANY public URL and extracts ONLY scholarship/internship-related content using keyword filtering, Playwright/Puppeteer for advanced rendering, and smart content detection. No separate blog/news scrapers.

---

## Clarified Requirements

### What to Scrape
- **ONLY** scholarship and internship related content
- From ANY website (blogs, news, university sites, company pages, etc.)
- Content types: fully funded, partial funded, paid internship, free internship, grants, fellowships, etc.

### What NOT to Scrape
- Blog posts/news articles as separate content types
- General website content unless it matches scholarship/internship keywords

### Keywords to Match
- scholarship, fully funded, partially funded, partial funded, full funding
- internship, paid internship, unpaid internship, free internship
- grant, fellowship, stipend, tuition waiver, financial aid
- exchange program, research assistant, teaching assistant
- opportunity, sponsorship, award, funding
- study abroad, summer program, volunteer program
- trainee, apprentice, placement

---

## Current State

- Backend: FastAPI + SQLAlchemy + httpx + BeautifulSoup4
- Frontend: React + Vite + TypeScript + Tailwind
- Existing scrapers: Ecommerce, Jobs
- Storage: SQLite + CSV
- Auto-extraction: JSON-LD, inline JSON, meta tags, tables, common cards

---

## Phase 1: Scholarship/Internship Scraper (Backend)

### 1.1 New Scraper File
**File**: `backend/app/scrapers/scholarship.py`

**Fields**:
- title (string)
- organization (string)
- deadline (string)
- eligibility (string)
- amount (string)
- description (text)
- url (string)
- country (string)
- tags (string)
- posted_date (string)

**Logic**:
1. Use existing `BaseScraper` auto-extraction to get all content from page
2. Apply keyword filtering to identify scholarship/internship items
3. Extract structured fields from matched items
4. Fallback to heuristic extraction if auto-extract returns empty

### 1.2 Keyword Filtering Engine
Create `backend/app/scrapers/filters.py`:

```python
SCHOLARSHIP_KEYWORDS = [
    "scholarship", "fully funded", "partially funded", "partial funded",
    "paid internship", "unpaid internship", "free internship", "internship",
    "grant", "fellowship", "stipend", "tuition waiver", "financial aid",
    "exchange program", "research assistant", "teaching assistant",
    "opportunity", "sponsorship", "award", "funding", "study abroad",
    "summer program", "volunteer program", "trainee", "apprentice"
]

def is_scholarship_or_internship(text: str) -> bool:
    text_lower = text.lower()
    return any(keyword in text_lower for keyword in SCHOLARSHIP_KEYWORDS)

def score_item(text: str) -> int:
    return sum(1 for kw in SCHOLARSHIP_KEYWORDS if kw in text.lower())
```

### 1.3 Update BaseScraper
Add method to `backend/app/scrapers/base.py`:
- `filter_records(records, keywords)` - filter by keyword relevance
- `extract_scholarship_fields(record)` - map generic fields to scholarship fields

### 1.4 Update Schemas
Update `backend/app/schemas.py`:
```python
class ScholarshipRequest(BaseModel):
    url: str
    limit: int = DEFAULT_LIMIT
    selectors: SelectorsConfig | None = None
    keywords: str | None = None  # Extra custom keywords
    min_score: int = 1  # Minimum keyword matches required
    include_full_content: bool = True
```

### 1.5 Update Router
Update `backend/app/routers/scrape.py`:
- Add `/preview/scholarships` endpoint
- Add `/scrape/scholarships` endpoint
- Both use `ScholarshipScraper`

### 1.6 Register Scraper
Update `backend/app/scrapers/__init__.py`:
```python
SCRAPERS = {
    "ecommerce": EcommerceScraper,
    "jobs": JobsScraper,
    "scholarships": ScholarshipScraper,
}
```

---

## Phase 2: Playwright/Puppeteer Integration

### 2.1 Browser Scraper
**File**: `backend/app/scrapers/browser.py`

**Playwright Implementation**:
```python
from playwright.async_api import async_playwright

class PlaywrightScraper:
    async def fetch(self, url: str, headless: bool = True) -> str:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=headless)
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64)...",
                viewport={"width": 1920, "height": 1080},
                locale="en-US",
            )
            page = await context.new_page()
            await page.goto(url, wait_until="networkidle", timeout=30000)
            await page.wait_for_timeout(2000)
            content = await page.content()
            await browser.close()
            return content
```

**Puppeteer Implementation** (optional alternative):
```python
from pyppeteer import launch

class PuppeteerScraper:
    async def fetch(self, url: str, headless: bool = True) -> str:
        browser = await launch(headless=headless)
        page = await browser.newPage()
        await page.setUserAgent("Mozilla/5.0...")
        await page.goto(url, {"waitUntil": "networkidle2"})
        content = await page.content()
        await browser.close()
        return content
```

### 2.2 Config Updates
Update `backend/app/config.py`:
```python
USE_PLAYWRIGHT = os.environ.get("USE_PLAYWRIGHT", "false").lower() == "true"
PLAYWRIGHT_HEADLESS = os.environ.get("PLAYWRIGHT_HEADLESS", "true").lower() == "true"
PLAYWRIGHT_TIMEOUT = int(os.environ.get("PLAYWRIGHT_TIMEOUT", "30000"))

USE_PUPPETEER = os.environ.get("USE_PUPPETEER", "false").lower() == "true"
```

### 2.3 Update BaseScraper.fetch()
- Add `use_browser` parameter
- If True, use Playwright/Puppeteer instead of httpx
- Fallback to httpx if browser mode fails

---

## Phase 3: Proxy & Stealth Support

### 3.1 Stealth Module
**File**: `backend/app/scrapers/stealth.py`

Features:
- Rotating user agents via `fake-useragent`
- Free proxy list rotation
- Request delay randomization
- Header randomization

### 3.2 Integration
- Update `BaseScraper` to support proxy and stealth mode
- Add config flags for proxy rotation

---

## Phase 4: Frontend Updates

### 4.1 New Home Card
Update `frontend/src/components/HomeCards.tsx`:
- Add "Scholarships & Internships" card (purple theme, graduation cap icon)
- Remove Blogs and News cards
- Keep Ecommerce and Jobs cards

### 4.2 Updated URL Form
Update `frontend/src/components/UrlForm.tsx`:
- Add keyword filter section (pre-filled with scholarship keywords)
- Show matched keyword count
- Add "Minimum matches" slider
- Keep URL input and limit

### 4.3 API Types
Update `frontend/src/api.ts`:
```typescript
export interface ScholarshipRequest {
  url: string;
  limit: number;
  keywords?: string;
  min_score?: number;
}

export interface ScholarshipResult extends ScrapeResult {
  data: Array<{
    title: string;
    organization: string;
    deadline: string;
    eligibility: string;
    amount: string;
    description: string;
    url: string;
    country: string;
    tags: string;
    posted_date: string;
  }>;
}
```

### 4.4 App.tsx Updates
- Add "scholarships" to `ScraperType`
- Add preset URL for scholarships (e.g., `https://www.scholarshipportal.com`)
- Pass new props to `UrlForm`

---

## Phase 5: Database Updates

### 5.1 New Models
Add to `backend/app/models.py`:
```python
class Scholarship(Base):
    __tablename__ = "scholarships"
    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    title = Column(String, nullable=False)
    organization = Column(String)
    deadline = Column(String)
    eligibility = Column(String)
    amount = Column(String)
    description = Column(String)
    url = Column(String)
    country = Column(String)
    tags = Column(String)
    posted_date = Column(String)
```

### 5.2 Migration
- SQLAlchemy `create_all()` will auto-create new table
- No data migration needed

---

## Phase 6: Documentation Updates

### 6.1 .gitignore Rewrite
```
# Python
__pycache__/
*.pyc
*.pyo
.venv/
venv/
env/
*.db
backend/data/*.csv
*.log

# Node
node_modules/
dist/
.vite/

# IDE
.vscode/
.idea/
*.swp

# OS
.DS_Store
Thumbs.db

# Env
.env
.env.local
.env.*.local

# Playwright
playwright-browsers/
```

### 6.2 README.md Update
- New feature: Scholarships & Internships scraper
- Installation: Playwright setup (`playwright install chromium`)
- Usage: URL + keyword filtering
- Supported sites: Any public website

### 6.3 ARCHITECTURE.md Update
- Add scholarship scraper flow
- Add Playwright integration diagram
- Update API reference

### 6.4 Developer Guide (NEW)
**File**: `DEVELOPER_GUIDE.md`

Sections:
1. Project overview
2. Architecture diagram
3. How scholarship extraction works
4. Keyword filtering system
5. Playwright integration
6. Database schema
7. API endpoints
8. Frontend structure
9. Adding new keywords
10. Troubleshooting

---

## Phase 7: Testing & Validation

### 7.1 Backend Tests
- Unit test keyword filtering
- Test scholarship field extraction
- Test Playwright mode
- Test API endpoints

### 7.2 Frontend Tests
- Component tests for new card
- Filter UI tests
- API integration

### 7.3 End-to-End Tests
- Test on university websites
- Test on scholarship portals
- Test on news sites (should extract only scholarship items)
- Test Playwright vs httpx comparison

---

## Implementation Order

1. **Step 1**: Create `scholarship.py` scraper with keyword filtering
2. **Step 2**: Update schemas, router, and register scraper
3. **Step 3**: Add Playwright integration (`browser.py`)
4. **Step 4**: Update frontend (HomeCards, UrlForm, api.ts, App.tsx)
5. **Step 5**: Add database model for scholarships
6. **Step 6**: Update documentation (.gitignore, README, ARCHITECTURE, DEVELOPER_GUIDE)
7. **Step 7**: Testing and bug fixes

---

## Keyword List (Built-in)

Core keywords (always included):
- scholarship, fully funded, partially funded, partial funded
- internship, paid internship, unpaid internship, free internship
- grant, fellowship, stipend, tuition waiver, financial aid
- opportunity, sponsorship, award, funding
- study abroad, exchange program
- research assistant, teaching assistant
- trainee, apprentice, placement program
- summer program, volunteer program (with context)

---

## Edge Cases & Solutions

| Edge Case | Solution |
|-----------|----------|
| Page has no scholarship content | Return empty with message "No scholarships/internships found" |
| Too many false positives | Raise `min_score` threshold, add negative keywords |
| JavaScript-heavy site | Auto-fallback to Playwright mode |
| Date formats vary | Use dateutil parser with multiple format support |
| Duplicate items | Deduplicate by URL + title |
| Very long descriptions | Truncate to 500 chars, save full to CSV |

---

## Validation Checklist

- [ ] Backend starts without errors
- [ ] Frontend builds successfully
- [ ] Scholarship scraper extracts from university website
- [ ] Scholarship scraper extracts from news article about scholarships
- [ ] Keyword filtering works correctly
- [ ] Playwright mode works on SPA site
- [ ] CSV export includes all fields
- [ ] Database stores scholarship records
- [ ] Documentation is complete
- [ ] Lint + typecheck + build pass
