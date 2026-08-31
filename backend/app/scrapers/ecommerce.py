from typing import List
from bs4 import BeautifulSoup

from .base import BaseScraper


class EcommerceScraper(BaseScraper):
    scraper_type = "ecommerce"
    fields = ["title", "price", "availability", "rating", "url"]

    def parse(self, content: str, content_type: str = "text/html") -> List[dict]:
        soup = BeautifulSoup(content, "html.parser")
        records: List[dict] = []

        for article in soup.select("article.product_pod")[:300]:
            title_tag = article.select_one("h3 a")
            if title_tag is None:
                continue
            title = (title_tag.get("title") or title_tag.get_text()).strip()

            price_tag = article.select_one(".product_price .price_color")
            price = price_tag.get_text(strip=True) if price_tag else ""

            stock_tag = article.select_one(".availability")
            availability = stock_tag.get_text(strip=True) if stock_tag else ""

            rating_cls = article.select_one(".star-rating")
            rating = ""
            if rating_cls is not None:
                classes = rating_cls.get("class", [])
                rating = " ".join(c for c in classes if c != "star-rating").strip()

            rel_url = title_tag.get("href", "")
            product_url = rel_url

            records.append({
                "title": title,
                "price": price,
                "availability": availability,
                "rating": rating,
                "url": product_url,
            })

        return records
