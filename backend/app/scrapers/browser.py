from ..config import (
    USE_PLAYWRIGHT,
    PLAYWRIGHT_HEADLESS,
    PLAYWRIGHT_TIMEOUT,
)


class PlaywrightScraper:
    def __init__(
        self,
        headless: bool | None = None,
        timeout: int | None = None,
    ):
        self._headless = headless if headless is not None else PLAYWRIGHT_HEADLESS
        self._timeout = timeout if timeout is not None else PLAYWRIGHT_TIMEOUT

    @staticmethod
    def is_available() -> bool:
        return USE_PLAYWRIGHT

    async def fetch(self, url: str) -> str:
        from playwright.async_api import async_playwright

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self._headless)
            context = await browser.new_context(
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
                ),
                viewport={"width": 1920, "height": 1080},
                locale="en-US",
            )
            page = await context.new_page()
            await page.goto(url, wait_until="networkidle", timeout=self._timeout)
            await page.wait_for_timeout(2000)
            content = await page.content()
            await browser.close()
            return content


async def browser_fetch(url: str) -> str | None:
    if not USE_PLAYWRIGHT:
        return None
    try:
        scraper = PlaywrightScraper()
        return await scraper.fetch(url)
    except Exception:
        return None
