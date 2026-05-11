import asyncio
import logging
import random
import re
from datetime import datetime
from pathlib import Path
from typing import Optional

from playwright.async_api import async_playwright, Page, BrowserContext

logger = logging.getLogger(__name__)


class BaseScraper:
    PLATFORM = "base"
    PLATFORM_DISPLAY = "Base"

    def __init__(self, headless: bool = True, demo_mode: bool = False):
        self.headless = headless
        self.demo_mode = demo_mode
        self._playwright = None
        self._browser = None

    async def __aenter__(self):
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(
            headless=self.headless,
            args=[
                "--no-sandbox",
                "--disable-blink-features=AutomationControlled",
                "--disable-dev-shm-usage",
                "--disable-extensions",
                "--lang=es-MX",
            ],
        )
        return self

    async def __aexit__(self, *_):
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()

    async def new_context(self) -> BrowserContext:
        return await self._browser.new_context(
            viewport={"width": 1366, "height": 768},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            locale="es-MX",
            timezone_id="America/Mexico_City",
            extra_http_headers={"Accept-Language": "es-MX,es;q=0.9"},
        )

    async def delay(self, lo: float = 1.5, hi: float = 3.5):
        await asyncio.sleep(random.uniform(lo, hi))

    async def try_click(self, page: Page, selector: str, timeout: int = 6000) -> bool:
        try:
            await page.wait_for_selector(selector, timeout=timeout)
            await page.click(selector)
            return True
        except Exception:
            return False

    async def get_text(self, page: Page, selector: str, default: str = "") -> str:
        try:
            el = await page.wait_for_selector(selector, timeout=4000)
            return (await el.text_content() or "").strip()
        except Exception:
            return default

    async def screenshot(self, page: Page, name: str) -> Optional[str]:
        try:
            Path("data/screenshots").mkdir(parents=True, exist_ok=True)
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            path = f"data/screenshots/{name}_{ts}.png"
            await page.screenshot(path=path, full_page=False)
            return path
        except Exception:
            return None

    @staticmethod
    def parse_minutes(text: str):
        m = re.search(r"(\d+)\s*[-–]\s*(\d+)\s*min", text)
        if m:
            return int(m.group(1)), int(m.group(2))
        m = re.search(r"(\d+)\s*min", text)
        if m:
            v = int(m.group(1))
            return v, v + 10
        return None, None

    @staticmethod
    def parse_price(text: str) -> Optional[float]:
        m = re.search(r"\$\s*([\d,]+(?:\.\d{1,2})?)", text.replace(",", ""))
        if m:
            try:
                v = float(m.group(1).replace(",", ""))
                if 5 <= v <= 2000:
                    return v
            except ValueError:
                pass
        return None

    def _base_record(self, address_info: dict, status: str = "success") -> dict:
        return {
            "timestamp": datetime.now().isoformat(),
            "platform": self.PLATFORM,
            "platform_display": self.PLATFORM_DISPLAY,
            "zone": address_info["zone"],
            "city": address_info["city"],
            "socioeconomic": address_info.get("socioeconomic", "N/A"),
            "address": address_info["address"],
            "restaurant": "McDonald's",
            "restaurant_available": True,
            "delivery_time_min": None,
            "delivery_time_max": None,
            "delivery_fee": None,
            "service_fee": None,
            "product_name": None,
            "product_price": None,
            "product_currency": "MXN",
            "discount_active": False,
            "discount_description": None,
            "screenshot_path": None,
            "scrape_status": status,
        }
