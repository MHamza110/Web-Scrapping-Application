from .ecommerce import EcommerceScraper
from .jobs import JobsScraper
from .scholarship import ScholarshipScraper
from .base import BaseScraper

SCRAPERS = {
    "ecommerce": EcommerceScraper,
    "jobs": JobsScraper,
    "scholarships": ScholarshipScraper,
}


def get_scraper(scraper_type: str, stealth: bool = False) -> BaseScraper:
    cls = SCRAPERS.get(scraper_type)
    if cls is None:
        raise ValueError(f"Unknown scraper type: {scraper_type}")
    return cls(stealth=stealth)
