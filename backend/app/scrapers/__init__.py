from .ecommerce import EcommerceScraper
from .jobs import JobsScraper
from .base import BaseScraper

SCRAPERS = {
    "ecommerce": EcommerceScraper,
    "jobs": JobsScraper,
}


def get_scraper(scraper_type: str) -> BaseScraper:
    cls = SCRAPERS.get(scraper_type)
    if cls is None:
        raise ValueError(f"Unknown scraper type: {scraper_type}")
    return cls()
