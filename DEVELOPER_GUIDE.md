# Developer Guide

## Table of Contents

- [Getting Started](#getting-started)
- [Project Structure](#project-structure)
- [Development Workflow](#development-workflow)
- [Adding a New Scraper](#adding-a-new-scraper)
- [Environment Variables](#environment-variables)
- [Database Schema](#database-schema)
- [API Endpoints](#api-endpoints)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- npm or yarn

### Initial Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd scraping-task-project
   ```

2. **Set up the backend**
   ```bash
   cd backend
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   source .venv/bin/activate  # macOS/Linux
   pip install -r requirements.txt
   ```

3. **Set up the frontend**
   ```bash
   cd frontend
   npm install
   ```

4. **Run the application**
   ```bash
   # Terminal 1 - Backend
   cd backend
   uvicorn app.main:app --reload

   # Terminal 2 - Frontend
   cd frontend
   npm run dev
   ```

5. **Access the application**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## Project Structure

```
scraping-task-project/
├── backend/
│   ├── app/
│   │   ├── config.py            # Configuration & environment variables
│   │   ├── db.py                # Database engine & session
│   │   ├── models.py            # SQLAlchemy ORM models
│   │   ├── schemas.py           # Pydantic request/response models
│   │   ├── security.py          # URL validation & filename sanitization
│   │   ├── scrapers/            # Scraper implementations
│   │   │   ├── base.py          # Base scraper with common functionality
│   │   │   ├── ecommerce.py     # E-commerce product scraper
│   │   │   ├── jobs.py          # Job listings scraper
│   │   │   ├── scholarship.py   # Scholarships & internships scraper
│   │   │   ├── filters.py       # Keyword filtering engine
│   │   │   └── browser.py       # Playwright JS-rendering support
│   │   ├── routers/             # API route handlers
│   │   │   ├── scrape.py        # Preview & scrape endpoints
│   │   │   └── download.py      # Task history & CSV download
│   │   └── main.py              # FastAPI application factory
│   ├── data/                    # Generated CSV files
│   └── requirements.txt         # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── App.tsx              # Main application component
│   │   ├── api.ts               # API client & TypeScript interfaces
│   │   ├── components/          # React components
│   │   │   ├── HomeCards.tsx    # Scraper type selection
│   │   │   ├── UrlForm.tsx      # URL input & scrape controls
│   │   │   ├── PreviewPanel.tsx # Preview results display
│   │   │   ├── ResultsPanel.tsx # Scrape results display
│   │   │   ├── DataTable.tsx    # Reusable data table
│   │   │   └── TaskHistory.tsx  # Past tasks list
│   │   ├── index.css            # Tailwind CSS directives
│   │   └── main.tsx             # React entry point
│   ├── vite.config.ts           # Vite configuration
│   ├── tailwind.config.js       # Tailwind configuration
│   └── package.json             # Node dependencies
├── README.md
├── ARCHITECTURE.md
├── DEVELOPER_GUIDE.md
└── .gitignore
```

## Development Workflow

### Backend Development

1. **Create a virtual environment** (if not already done)
   ```bash
   cd backend
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the development server**
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

4. **Run tests** (when available)
   ```bash
   pytest
   ```

### Frontend Development

1. **Install dependencies** (if not already done)
   ```bash
   cd frontend
   npm install
   ```

2. **Run the development server**
   ```bash
   npm run dev
   ```

3. **Build for production**
   ```bash
   npm run build
   ```

4. **Preview production build**
   ```bash
   npm run preview
   ```

5. **Run linter**
   ```bash
   npm run lint
   ```

## Adding a New Scraper

To add a new scraper type (e.g., "realestate"):

### 1. Create the Scraper Class

Create `backend/app/scrapers/realestate.py`:

```python
from typing import List
from bs4 import BeautifulSoup
from .base import BaseScraper

class RealEstateScraper(BaseScraper):
    scraper_type = "realestate"
    fields = ["title", "price", "location", "bedrooms", "url"]

    def parse(self, content: str, content_type: str = "text/html") -> List[dict]:
        soup = BeautifulSoup(content, "html.parser")
        records = []
        # Your parsing logic here
        for card in soup.select(".property-card"):
            records.append({
                "title": card.select_one(".title").get_text(strip=True),
                "price": card.select_one(".price").get_text(strip=True),
                # ... other fields
            })
        return records
```

### 2. Register the Scraper

Update `backend/app/scrapers/__init__.py`:

```python
from .realestate import RealEstateScraper

SCRAPERS = {
    "ecommerce": EcommerceScraper,
    "jobs": JobsScraper,
    "scholarships": ScholarshipScraper,
    "realestate": RealEstateScraper,  # Add this line
}
```

### 3. Add Database Model (Optional)

Update `backend/app/models.py`:

```python
class RealEstateListing(Base):
    __tablename__ = "realestate_listings"
    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    title = Column(String, nullable=False)
    price = Column(String, nullable=True)
    location = Column(String, nullable=True)
    bedrooms = Column(String, nullable=True)
    url = Column(String, nullable=True)
```

### 4. Update Frontend

Update `frontend/src/App.tsx`:

```typescript
export type ScraperType = "ecommerce" | "jobs" | "scholarships" | "realestate";

const PRESET_URLS: Record<ScraperType, string> = {
  ecommerce: "http://books.toscrape.com/",
  jobs: "https://arbeitnow.com/api/",
  scholarships: "https://www.scholarshipportal.com/",
  realestate: "https://example-realestate.com/",
};
```

Update `frontend/src/components/HomeCards.tsx` to add a new card.

## Environment Variables

### Backend

| Variable | Default | Description |
|----------|---------|-------------|
| `CORS_ORIGIN` | `http://localhost:5173` | Allowed CORS origin |
| `USE_PLAYWRIGHT` | `false` | Enable Playwright JS rendering |
| `PLAYWRIGHT_HEADLESS` | `true` | Run browser in headless mode |
| `PLAYWRIGHT_TIMEOUT` | `30000` | Browser timeout in milliseconds |

### Frontend

| Variable | Default | Description |
|----------|---------|-------------|
| `VITE_API_URL` | `http://localhost:8000` | Backend API URL |

## Database Schema

### Tables

- **tasks** — Stores scraping task history
- **ecommerce_products** — Stores scraped product data
- **job_listings** — Stores scraped job data
- **scholarships** — Stores scraped scholarship/internship data

### Migrations

This project uses `Base.metadata.create_all()` for automatic table creation. On first run, all tables are created automatically.

## API Endpoints

### Preview Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/preview/{type}` | POST | Preview data without saving |

### Scrape Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/scrape/{type}` | POST | Scrape and save data |
| `/api/scrape/scholarships/advanced` | POST | Scrape with keyword filtering |

### Data Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/tasks` | GET | List all tasks |
| `/api/download/{filename}` | GET | Download CSV file |
| `/health` | GET | Health check |

## Testing

### Backend Tests

```bash
cd backend
python -m pytest
```

### Manual Testing

1. Start both servers
2. Open http://localhost:5173
3. Select a scraper type
4. Enter a test URL (e.g., http://books.toscrape.com/)
5. Click Preview to verify data extraction
6. Set a limit and click Scrape & Save
7. Verify CSV download works

### Test URLs

| Scraper | Test URL |
|---------|----------|
| E-commerce | http://books.toscrape.com/ |
| Jobs | Any public job board API or HTML page |
| Scholarships | https://www.scholarshipportal.com/ |

## Troubleshooting

### Common Issues

**Backend won't start**
- Check Python version (3.10+ required)
- Verify all dependencies installed: `pip install -r requirements.txt`
- Check if port 8000 is available

**Frontend won't start**
- Check Node.js version (18+ required)
- Verify all dependencies installed: `npm install`
- Check if port 5173 is available

**CORS errors**
- Verify `CORS_ORIGIN` in backend matches frontend URL
- Check that both servers are running

**Empty scrape results**
- The target site may block scrapers
- Try enabling Playwright: `USE_PLAYWRIGHT=true`
- Check if the site requires JavaScript rendering

**Database errors**
- Delete `backend/app.db` to reset the database
- Tables will be recreated on next startup

### Playwright Setup

To enable JavaScript rendering:

```bash
pip install playwright
playwright install chromium
```

Then set `USE_PLAYWRIGHT=true` in your environment.

### Debug Mode

Enable detailed logging by setting the log level:

```bash
uvicorn app.main:app --reload --log-level debug
```
