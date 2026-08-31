import asyncio
import csv
import json
import time
from typing import Any, Dict, List, Protocol, Tuple
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup

from ..config import DATA_DIR, REQUEST_DELAY, REQUEST_TIMEOUT, BROWSER_UA
from ..security import domain_from_url, is_safe_data_filename, safe_filename
from ..schemas import ScrapeResult


class ParsedRecord(Protocol):
    fields: dict


class BaseScraper:
    scraper_type: str = "base"
    fields: List[str] = []

    def __init__(self, stealth: bool = False) -> None:
        self._stealth = stealth
        from .stealth import get_random_headers
        headers = get_random_headers() if stealth else {"User-Agent": BROWSER_UA}
        self.client = httpx.AsyncClient(
            timeout=REQUEST_TIMEOUT,
            headers=headers,
        )

    async def close(self) -> None:
        await self.client.aclose()

    async def __aenter__(self) -> "BaseScraper":
        return self

    async def __aexit__(self, *exc) -> None:
        await self.close()

    async def fetch(self, url: str, use_browser: bool = False) -> httpx.Response:
        await asyncio.sleep(REQUEST_DELAY)
        if use_browser:
            try:
                from .browser import browser_fetch
                content = await browser_fetch(url)
                if content:
                    import httpx as httpx_mod
                    return httpx_mod.Response(
                        200,
                        content=content.encode("utf-8"),
                        headers={"content-type": "text/html; charset=utf-8"},
                    )
            except Exception:
                pass
        try:
            response = await self.client.get(url, follow_redirects=True)
        except httpx.RequestError as exc:
            raise RuntimeError(f"Fetch failed: {exc}") from exc
        response.raise_for_status()
        if response.encoding is None:
            try:
                from charset_normalizer import from_bytes
                detected = from_bytes(response.content).best()
                if detected and detected.encoding:
                    response.encoding = detected.encoding
            except Exception:
                pass
        return response

    def parse(self, content: str, content_type: str = "text/html") -> List[dict]:
        raise NotImplementedError

    def _apply_limit(self, records: List[dict], limit: int) -> List[dict]:
        return records[:limit]

    def parse_with_selectors(self, soup: BeautifulSoup, selectors: Dict[str, Any]) -> List[dict]:
        items = soup.select(selectors.get("item", ""))[:300]
        records: List[dict] = []
        field_names = [k for k in selectors if k != "item" and selectors[k]]
        for item in items:
            record: Dict[str, str] = {}
            for field in field_names:
                selector = selectors[field]
                if "@" in selector:
                    tag_name, attr = selector.split("@", 1)
                    element = item.select_one(tag_name)
                    record[field] = element.get(attr, "") if element else ""
                else:
                    element = item.select_one(selector)
                    record[field] = element.get_text(strip=True) if element else ""
            if any(record.values()):
                records.append(record)
        return records

    def _extract_jsonld(self, soup: BeautifulSoup) -> List[dict]:
        records: List[dict] = []
        for tag in soup.find_all("script", type="application/ld+json"):
            try:
                data = json.loads(tag.string or "")
            except Exception:
                continue
            items = data if isinstance(data, list) else [data]
            if isinstance(data, dict) and "@graph" in data and isinstance(data["@graph"], list):
                items = data["@graph"]
            for item in items:
                if not isinstance(item, dict):
                    continue
                atype = item.get("@type")
                if isinstance(atype, list):
                    atype = atype[0] if atype else ""
                if atype in {"Product", "Item", "ListItem"} or "name" in item:
                    records.append({
                        "title": item.get("name", ""),
                        "price": str(item.get("offers", {}).get("price", "")) if isinstance(item.get("offers"), dict) else "",
                        "availability": item.get("availability", ""),
                        "rating": str(item.get("aggregateRating", {}).get("ratingValue", "")) if isinstance(item.get("aggregateRating"), dict) else "",
                        "url": item.get("url", ""),
                        "company": item.get("brand", {}).get("name", "") if isinstance(item.get("brand"), dict) else "",
                        "location": item.get("address", {}).get("addressLocality", "") if isinstance(item.get("address"), dict) else "",
                        "tags": ", ".join(item.get("category", []) if isinstance(item.get("category"), list) else [item.get("category", "")]),
                        "posted": item.get("datePosted", ""),
                    })
                elif atype in {"JobPosting", "Vacancy"}:
                    records.append({
                        "title": item.get("title", ""),
                        "company": item.get("hiringOrganization", {}).get("name", "") if isinstance(item.get("hiringOrganization"), dict) else "",
                        "location": item.get("jobLocation", {}).get("address", {}).get("addressLocality", "") if isinstance(item.get("jobLocation"), dict) else "",
                        "tags": ", ".join(item.get("employmentType", []) if isinstance(item.get("employmentType"), list) else [item.get("employmentType", "")]),
                        "url": item.get("url", ""),
                        "posted": item.get("datePosted", ""),
                    })
                elif atype in {"DiscussionForumPosting", "SocialMediaPosting", "Article", "BlogPosting", "WebSite", "Organization"}:
                    record: Dict[str, str] = {}
                    if atype == "Organization":
                        record["title"] = item.get("name", "")
                        record["company"] = item.get("name", "")
                        record["url"] = item.get("url", "")
                        record["location"] = item.get("address", {}).get("addressLocality", "") if isinstance(item.get("address"), dict) else ""
                        record["posted"] = item.get("foundingDate", "") or item.get("datePosted", "")
                    else:
                        record["title"] = item.get("headline", "") or item.get("name", "") or item.get("title", "")
                        record["url"] = item.get("url", "") or item.get("mainEntityOfPage", "")
                        record["posted"] = item.get("datePublished", "") or item.get("datePosted", "")
                        record["company"] = item.get("author", {}).get("name", "") if isinstance(item.get("author"), dict) else ""
                        record["location"] = item.get("articleSection", "") or ""
                        record["tags"] = ", ".join(item.get("about", []) if isinstance(item.get("about"), list) else [item.get("articleSection", "")])
                    text = item.get("text", "") or item.get("articleBody", "") or item.get("description", "")
                    if text:
                        record["availability"] = text[:200]
                    if any(record.values()):
                        records.append(record)
        return records

    def _extract_inline_json(self, soup: BeautifulSoup) -> List[dict]:
        records: List[dict] = []
        for tag in soup.find_all("script"):
            text = (tag.string or "").strip()
            if not text.startswith("{") and not text.startswith("["):
                continue
            try:
                data = json.loads(text)
            except Exception:
                continue
            items: List[dict] = []
            if isinstance(data, dict):
                for key in ("posts", "feed", "updates", "activities", "entities", "data", "results", "items", "comments", "articles", "jobs"):
                    val = data.get(key)
                    if isinstance(val, list) and len(val) > 0:
                        items = val
                        break
                if not items and "@graph" in data and isinstance(data["@graph"], list):
                    items = data["@graph"]
                if not items:
                    items = [data]
            elif isinstance(data, list):
                items = data
            for item in items[:100]:
                if not isinstance(item, dict):
                    continue
                record: Dict[str, str] = {}
                record["title"] = item.get("title", "") or item.get("headline", "") or item.get("name", "") or item.get("text", "") or item.get("content", "")
                record["company"] = item.get("company", "") or item.get("authorName", "") or item.get("author", {}).get("name", "") if isinstance(item.get("author"), dict) else ""
                record["location"] = item.get("location", "") or item.get("city", "") or item.get("region", "")
                record["tags"] = ", ".join(item.get("tags", []) if isinstance(item.get("tags"), list) else [item.get("category", "") or item.get("type", "")])
                record["url"] = item.get("url", "") or item.get("link", "") or item.get("permalink", "") or item.get("activityUrl", "")
                record["posted"] = item.get("published", "") or item.get("datePosted", "") or item.get("createdAt", "") or item.get("time", "")
                text = item.get("text", "") or item.get("content", "") or item.get("body", "") or item.get("description", "")
                if text:
                    record["availability"] = text[:300]
                if any(record.values()):
                    records.append(record)
            if len(records) > 0:
                break
        return records

    def _extract_meta(self, soup: BeautifulSoup) -> List[dict]:
        records: List[dict] = []
        og: Dict[str, str] = {}
        for tag in soup.find_all("meta"):
            prop = tag.get("property", "") or tag.get("name", "")
            content = tag.get("content", "")
            if prop and content:
                og[prop] = content

        title = og.get("og:title") or (soup.title.string.strip() if soup.title else "")
        if title:
            record: Dict[str, str] = {"title": title}
            record["price"] = og.get("product:price:amount") or og.get("og:price:amount") or ""
            record["availability"] = og.get("og:description") or og.get("description") or ""
            record["rating"] = og.get("og:rating") or ""
            record["url"] = og.get("og:url") or ""
            record["company"] = og.get("og:site_name") or ""
            record["location"] = og.get("og:locale") or ""
            record["tags"] = og.get("og:type") or ""
            record["posted"] = og.get("article:published_time") or og.get("published_time") or ""
            if any(record.values()):
                records.append(record)
        return records

    def _extract_common_tables(self, soup: BeautifulSoup) -> List[dict]:
        records: List[dict] = []
        tables = soup.find_all("table")[:10]
        for table in tables:
            headers = [th.get_text(strip=True) for th in table.find_all("th")]
            if not headers:
                continue
            for tr in table.find_all("tr")[:50]:
                cells = [td.get_text(strip=True) for td in tr.find_all("td")]
                if len(cells) == len(headers):
                    records.append(dict(zip(headers, cells)))
        return records

    def _extract_common_cards(self, soup: BeautifulSoup) -> List[dict]:
        records: List[dict] = []
        card_selectors = [
            "[class*='card']",
            "[class*='item']",
            "[class*='product']",
            "[class*='listing']",
            "[class*='job']",
            "[class*='result']",
            "[class*='entry']",
            "[class*='post']",
            "[class*='feed-item']",
            "[class*='update']",
            "[class*='activity']",
            "[class*='news']",
            "[class*='article']",
        ]
        for selector in card_selectors:
            cards = soup.select(selector)
            if len(cards) >= 2:
                records = []
                for card in cards[:100]:
                    record: Dict[str, str] = {}
                    for field, hint in [
                        ("title", "[class*='title'], h1, h2, h3, h4, .name, [class*='headline']"),
                        ("price", "[class*='price'], .cost, .amount"),
                        ("company", "[class*='company'], [class*='brand'], .employer, [class*='author']"),
                        ("location", "[class*='location'], [class*='address'], .city"),
                        ("tags", "[class*='tag'], [class*='type'], [class*='category']"),
                        ("url", "a[href]"),
                        ("posted", "[class*='date'], [class*='time'], .posted, [class*='published']"),
                    ]:
                        el = card.select_one(hint)
                        if el:
                            if field == "url":
                                record[field] = el.get("href", "") or el.get_text(strip=True)
                            else:
                                record[field] = el.get_text(strip=True)
                    text_el = card.select_one("[class*='text'], [class*='body'], [class*='description'], p")
                    if text_el:
                        record["availability"] = text_el.get_text(strip=True)[:300]
                    if any(record.values()):
                        records.append(record)
                if len(records) >= 1:
                    break
        return records

    async def preview(self, url: str, selectors: Dict[str, Any] | None = None, use_browser: bool = False) -> dict:
        response = await self.fetch(url, use_browser=use_browser)
        content_type = response.headers.get("content-type", "text/html")
        text = response.text
        domain = domain_from_url(url)

        if selectors:
            soup = BeautifulSoup(text, "html.parser")
            records = self.parse_with_selectors(soup, selectors)
            fields = [k for k in selectors if k != "item" and selectors[k]]
        else:
            soup = BeautifulSoup(text, "html.parser")
            records = self._auto_extract(soup)
            fields = list(dict.fromkeys([k for r in records for k in r.keys()]))

        sample = self._apply_limit(records, 3)
        return {
            "domain": domain,
            "estimated_count": len(records),
            "fields": fields,
            "sample": sample,
        }

    async def scrape(self, url: str, limit: int, db_session=None, selectors: Dict[str, Any] | None = None, use_browser: bool = False) -> ScrapeResult:
        start = time.perf_counter()
        response = await self.fetch(url, use_browser=use_browser)
        content_type = response.headers.get("content-type", "text/html")

        if selectors:
            soup = BeautifulSoup(response.text, "html.parser")
            records = self.parse_with_selectors(soup, selectors)
            fields = [k for k in selectors if k != "item" and selectors[k]]
        else:
            soup = BeautifulSoup(response.text, "html.parser")
            records = self._auto_extract(soup)
            fields = list(dict.fromkeys([k for r in records for k in r.keys()]))

        records = self._apply_limit(records, limit)
        duration = round(time.perf_counter() - start, 3)

        domain = domain_from_url(url)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"{safe_filename(domain)}_{timestamp}.csv"
        filepath = DATA_DIR / filename
        self._write_csv(filepath, records, fields)

        task_id = None
        if db_session is not None:
            task_id = self._save_task(
                db_session, domain, url, filename, len(records), limit, duration
            )

        return ScrapeResult(
            task_id=task_id,
            type=self.scraper_type,
            url=url,
            domain=domain,
            count=len(records),
            duration_seconds=duration,
            csv_filename=filename,
            data=records,
        )

    def _auto_extract(self, soup: BeautifulSoup) -> List[dict]:
        records: List[dict] = []
        try:
            records.extend(self._extract_jsonld(soup))
        except Exception:
            pass
        try:
            records.extend(self._extract_inline_json(soup))
        except Exception:
            pass
        try:
            records.extend(self._extract_meta(soup))
        except Exception:
            pass
        try:
            records.extend(self._extract_common_tables(soup))
        except Exception:
            pass
        try:
            records.extend(self._extract_common_cards(soup))
        except Exception:
            pass
        if not records:
            try:
                records.extend(self.parse("", content_type="text/html"))
            except Exception:
                pass
        unique: List[dict] = []
        seen = set()
        for r in records:
            key = json.dumps(r, sort_keys=True)
            if key not in seen:
                seen.add(key)
                unique.append(r)
        return unique[:300]

    def _write_csv(self, filepath, records: List[dict], fieldnames: List[str]) -> None:
        with open(filepath, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            for record in records:
                writer.writerow(record)

    def _save_task(self, db_session, domain, url, filename, count, limit, duration):
        from .. import models as models_mod

        task = models_mod.Task(
            type=self.scraper_type,
            url=url,
            domain=domain,
            csv_filename=filename,
            count=count,
            limit=limit,
            duration_seconds=duration,
        )
        db_session.add(task)
        db_session.commit()
        db_session.refresh(task)
        return task.id

    @staticmethod
    def resolve(filename: str) -> str:
        if not is_safe_data_filename(filename):
            raise ValueError("Invalid filename")
        filepath = DATA_DIR / filename
        resolved = filepath.resolve()
        data_root = DATA_DIR.resolve()
        if data_root not in resolved.parents and resolved != data_root:
            raise ValueError("Path traversal detected")
        if not resolved.is_file():
            raise FileNotFoundError(filename)
        return str(resolved)
