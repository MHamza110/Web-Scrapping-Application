import time
from typing import List
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from ..config import DATA_DIR
from ..schemas import ScrapeResult
from ..security import domain_from_url, safe_filename
from .base import BaseScraper
from .filters import filter_records, SCHOLARSHIP_KEYWORDS


class ScholarshipScraper(BaseScraper):
    scraper_type = "scholarships"
    fields = [
        "title",
        "organization",
        "deadline",
        "eligibility",
        "amount",
        "description",
        "url",
        "country",
        "tags",
        "posted_date",
    ]

    def parse(self, content: str, base_url: str = "", content_type: str = "text/html") -> List[dict]:
        soup = BeautifulSoup(content, "html.parser")
        records: List[dict] = []

        # Try multiple card selectors to find scholarship/internship items
        card_selectors = [
            "[class*='scholarship']",
            "[class*='internship']",
            "[class*='program']",
            "[class*='opportunity']",
            "[class*='award']",
            "[class*='fellowship']",
            "[class*='grant']",
            "[class*='course']",
            "article",
            ".card",
            ".item",
            ".listing",
            ".entry",
            ".post",
            "tr",
        ]

        cards = []
        for selector in card_selectors:
            cards = soup.select(selector)
            if len(cards) >= 2:
                break

        for card in cards[:300]:
            title_tag = card.select_one("h1, h2, h3, h4, h5, .title, [class*='title'], .name, [class*='headline'], a")
            title = title_tag.get_text(strip=True) if title_tag else ""
            if not title or len(title) < 5:
                continue

            # Extract URL - try multiple sources
            url_tag = card.select_one("a[href]")
            url = ""
            if url_tag:
                href = url_tag.get("href", "")
                url = urljoin(base_url, href) if base_url else href

            org_tag = card.select_one(
                "[class*='org'], [class*='institution'], [class*='university'], "
                "[class*='company'], [class*='school'], [class*='provider'], "
                "[class*='author'], [class*='source']"
            )
            organization = org_tag.get_text(strip=True) if org_tag else ""

            deadline_tag = card.select_one(
                "[class*='deadline'], [class*='due'], [class*='date'], "
                "[class*='closing'], [class*='expires'], time"
            )
            deadline = deadline_tag.get_text(strip=True) if deadline_tag else ""
            if not deadline and deadline_tag:
                deadline = deadline_tag.get("datetime", "")

            eligibility_tag = card.select_one(
                "[class*='eligib'], [class*='require'], [class*='qualif'], "
                "[class*='criteria'], [class*='condition']"
            )
            eligibility = eligibility_tag.get_text(strip=True) if eligibility_tag else ""

            amount_tag = card.select_one(
                "[class*='amount'], [class*='value'], [class*='money'], "
                "[class*='sum'], [class*='award'], [class*='benefit'], "
                "[class*='salary'], [class*='stipend'], [class*='fee']"
            )
            amount = amount_tag.get_text(strip=True) if amount_tag else ""

            desc_tag = card.select_one(
                "[class*='desc'], [class*='summary'], [class*='detail'], "
                "[class*='info'], [class*='content'], [class*='body'], p"
            )
            description = desc_tag.get_text(strip=True)[:500] if desc_tag else ""

            country_tag = card.select_one(
                "[class*='country'], [class*='location'], [class*='region'], "
                "[class*='place'], [class*='area'], [class*='city']"
            )
            country = country_tag.get_text(strip=True) if country_tag else ""

            tags_tag = card.select_one("[class*='tag'], [class*='category'], [class*='type'], [class*='label']")
            tags = tags_tag.get_text(strip=True) if tags_tag else ""

            posted_tag = card.select_one(
                "[class*='posted'], [class*='published'], [class*='date'], "
                "[class*='time'], [class*='updated']"
            )
            posted_date = posted_tag.get_text(strip=True) if posted_tag else ""

            record = {
                "title": title,
                "organization": organization,
                "deadline": deadline,
                "eligibility": eligibility,
                "amount": amount,
                "description": description,
                "url": url,
                "country": country,
                "tags": tags,
                "posted_date": posted_date,
            }
            if any(record.values()):
                records.append(record)

        return records

    def _extract_scholarship_fields(self, record: dict, base_url: str = "") -> dict:
        text = " ".join(str(v) for v in record.values() if v).lower()

        title = record.get("title", "") or record.get("headline", "") or record.get("name", "")
        organization = (
            record.get("company", "")
            or record.get("organization", "")
            or record.get("brand", "")
            or record.get("author", "")
            or record.get("site_name", "")
        )
        deadline = record.get("deadline", "") or record.get("expires", "") or record.get("due_date", "")
        eligibility = record.get("eligibility", "") or record.get("requirements", "") or record.get("qualifications", "")
        amount = (
            record.get("amount", "")
            or record.get("price", "")
            or record.get("value", "")
            or record.get("award", "")
        )
        description = (
            record.get("description", "")
            or record.get("availability", "")
            or record.get("summary", "")
            or record.get("content", "")
            or record.get("text", "")
        )
        url = record.get("url", "") or record.get("link", "") or record.get("permalink", "")
        if url and base_url and not url.startswith(("http://", "https://")):
            url = urljoin(base_url, url)
        country = (
            record.get("location", "")
            or record.get("country", "")
            or record.get("address", "")
            or record.get("region", "")
        )
        tags = record.get("tags", "") or record.get("category", "") or record.get("type", "")
        posted_date = (
            record.get("posted", "")
            or record.get("posted_date", "")
            or record.get("datePosted", "")
            or record.get("published", "")
            or record.get("date", "")
        )

        # Auto-generate tags from matched keywords
        if not tags:
            matched = [kw for kw in SCHOLARSHIP_KEYWORDS if kw in text]
            tags = ", ".join(matched[:5])

        return {
            "title": title[:200],
            "organization": organization[:200],
            "deadline": deadline[:100],
            "eligibility": eligibility[:300],
            "amount": amount[:100],
            "description": description[:500],
            "url": url[:300],
            "country": country[:100],
            "tags": tags[:200],
            "posted_date": posted_date[:100],
        }

    async def scrape(
        self,
        url: str,
        limit: int,
        db_session=None,
        selectors: dict | None = None,
        keywords: str | None = None,
        min_score: int = 1,
        use_browser: bool = False,
    ) -> ScrapeResult:
        start = time.perf_counter()
        response = await self.fetch(url, use_browser=use_browser)

        soup = BeautifulSoup(response.text, "html.parser")
        auto_records = self._auto_extract(soup)

        # Parse with base_url for proper URL resolution
        parsed_records = self.parse(response.text, base_url=url)
        auto_records.extend(parsed_records)

        seen = set()
        unique_records = []
        for r in auto_records:
            key = r.get("title", "") + r.get("url", "")
            if key and key not in seen:
                seen.add(key)
                unique_records.append(r)

        extra_keywords = None
        if keywords:
            extra_keywords = [kw.strip() for kw in keywords.split(",") if kw.strip()]

        filtered = filter_records(unique_records, extra_keywords, min_score)

        mapped = [self._extract_scholarship_fields(r, base_url=url) for r in filtered]
        mapped = self._apply_limit(mapped, limit)

        duration = round(time.perf_counter() - start, 3)

        domain = domain_from_url(url)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"{safe_filename(domain)}_{timestamp}.csv"
        filepath = DATA_DIR / filename
        self._write_csv(filepath, mapped, self.fields)

        task_id = None
        if db_session is not None:
            task_id = self._save_task(
                db_session, domain, url, filename, len(mapped), limit, duration
            )
            self._save_scholarships(db_session, task_id, mapped)

        return ScrapeResult(
            task_id=task_id,
            type=self.scraper_type,
            url=url,
            domain=domain,
            count=len(mapped),
            duration_seconds=duration,
            csv_filename=filename,
            data=mapped,
        )

    def _save_scholarships(self, db_session, task_id: int, records: List[dict]) -> None:
        from .. import models as models_mod

        for record in records:
            item = models_mod.Scholarship(
                task_id=task_id,
                title=record.get("title", "")[:200],
                organization=record.get("organization", "")[:200],
                deadline=record.get("deadline", "")[:100],
                eligibility=record.get("eligibility", "")[:300],
                amount=record.get("amount", "")[:100],
                description=record.get("description", "")[:500],
                url=record.get("url", "")[:300],
                country=record.get("country", "")[:100],
                tags=record.get("tags", "")[:200],
                posted_date=record.get("posted_date", "")[:100],
            )
            db_session.add(item)
        db_session.commit()

    async def preview(
        self,
        url: str,
        selectors: dict | None = None,
        keywords: str | None = None,
        min_score: int = 1,
        use_browser: bool = False,
    ) -> dict:
        response = await self.fetch(url, use_browser=use_browser)
        domain = domain_from_url(url)

        soup = BeautifulSoup(response.text, "html.parser")
        auto_records = self._auto_extract(soup)

        parsed_records = self.parse(response.text, base_url=url)
        auto_records.extend(parsed_records)

        seen = set()
        unique_records = []
        for r in auto_records:
            key = r.get("title", "") + r.get("url", "")
            if key and key not in seen:
                seen.add(key)
                unique_records.append(r)

        extra_keywords = None
        if keywords:
            extra_keywords = [kw.strip() for kw in keywords.split(",") if kw.strip()]

        filtered = filter_records(unique_records, extra_keywords, min_score)
        mapped = [self._extract_scholarship_fields(r, base_url=url) for r in filtered]

        sample = self._apply_limit(mapped, 3)
        return {
            "domain": domain,
            "estimated_count": len(mapped),
            "fields": self.fields,
            "sample": sample,
        }
