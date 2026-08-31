import json
from typing import List
from bs4 import BeautifulSoup

from .base import BaseScraper


class JobsScraper(BaseScraper):
    scraper_type = "jobs"
    fields = ["title", "company", "location", "tags", "url", "posted"]

    def parse(self, content: str, content_type: str = "application/json") -> List[dict]:
        text = content if isinstance(content, str) else content.decode("utf-8", errors="replace")

        if "json" in content_type or text.lstrip().startswith("{") or text.lstrip().startswith("["):
            try:
                data = json.loads(text)
                return self._parse_json(data)
            except (json.JSONDecodeError, ValueError):
                pass

        soup = BeautifulSoup(content, "html.parser")
        return self._parse_html(soup)

    def _parse_json(self, data) -> List[dict]:
        records: List[dict] = []
        items = []
        if isinstance(data, dict):
            for key in ("jobs", "data", "items", "results"):
                val = data.get(key)
                if isinstance(val, list):
                    items = val
                    break
            if not items:
                items = [data]
        elif isinstance(data, list):
            items = data

        for item in items[:300]:
            record = {
                "title": item.get("title", ""),
                "company": item.get("company", "") or item.get("employer_name", ""),
                "location": item.get("location", "") or item.get("city", ""),
                "tags": ", ".join(item.get("tags") or item.get("job_types") or []),
                "url": item.get("url", "") or item.get("url_link", ""),
                "posted": item.get("posted_at", "") or item.get("date", "") or item.get("created_at", ""),
            }
            if any(record.values()):
                records.append(record)

        return records

    def _parse_html(self, soup: BeautifulSoup) -> List[dict]:
        records: List[dict] = []
        for card in soup.select(".job-card, .job-listing, .job-item")[:300]:
            title_tag = card.select_one("h2, h3, .title a") or card.select_one("h2, h3, .title")
            title = title_tag.get_text(strip=True) if title_tag else ""
            company_tag = card.select_one(".company")
            company = company_tag.get_text(strip=True) if company_tag else ""
            location_tag = card.select_one(".location")
            location = location_tag.get_text(strip=True) if location_tag else ""
            tags_tag = card.select_one(".tags")
            tags = ", ".join(t.get_text(strip=True) for t in tags_tag.find_all("a")) if tags_tag else ""
            link_tag = card.select_one("a")
            url = link_tag.get("href", "") if link_tag else ""
            records.append({
                "title": title,
                "company": company,
                "location": location,
                "tags": tags,
                "url": url,
                "posted": "",
            })
        return records
