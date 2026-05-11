import asyncio
import json
import logging
import re
from typing import Dict, List, Optional

from playwright.async_api import Page

from .base import BaseScraper
from .demo_data import generate_demo_records

logger = logging.getLogger(__name__)

SELECTORS = {
    "address_input": [
        '[data-testid="location-typeahead-home-input"]',
        'input[placeholder*="direcci"]',
        'input[placeholder*="Ingresa"]',
        'input[placeholder*="ingresa"]',
        '#location-typeahead-home-input',
    ],
    "address_suggestion": [
        '[data-testid="location-typeahead-option"]:first-child',
        'li[data-testid*="location"]:first-child',
        '[role="option"]:first-child',
        'li[role="option"]:first-child',
    ],
    "search_bar": [
        'input[placeholder*="busca"]',
        'input[placeholder*="Busca"]',
        '[data-testid="search-input"]',
        'input[type="search"]',
        'input[placeholder*="restaur"]',
    ],
    "mcdonalds_link": [
        'a[href*="mcdonalds"]',
        'a[href*="mcdonald"]',
        '[data-testid*="store"]:has-text("McDonald")',
        'h3:has-text("McDonald"):first-of-type',
    ],
    "delivery_info": [
        '[data-testid="store-header-delivery-info"]',
        '[data-testid="delivery-time"]',
        'div[class*="delivery"]:has-text("min")',
    ],
}


class UberEatsScraper(BaseScraper):
    PLATFORM = "uber_eats"
    PLATFORM_DISPLAY = "Uber Eats"
    BASE_URL = "https://www.ubereats.com/mx"

    async def scrape_address(self, address_info: dict) -> List[dict]:
        if self.demo_mode:
            return generate_demo_records(self.PLATFORM, address_info)

        ctx = await self.new_context()
        page = await ctx.new_page()
        intercepted: Dict[str, dict] = {}

        async def on_response(response):
            for key in ("getFeedV1", "getActiveMenuItems", "getStoreV1"):
                if key in response.url:
                    try:
                        intercepted[key] = await response.json()
                    except Exception:
                        pass

        page.on("response", on_response)

        shots = []
        try:
            logger.info(f"[UberEats] {address_info['zone']}: navigating…")
            await page.goto(self.BASE_URL, wait_until="domcontentloaded", timeout=30000)
            await self.delay(2, 4)
            s = await self.screenshot(page, f"uber_eats_{address_info['id']}_1_home")
            if s:
                shots.append(s)

            if not await self._set_address(page, address_info["address"]):
                logger.warning(f"[UberEats] Could not set address for {address_info['zone']}")
                return generate_demo_records(self.PLATFORM, address_info)

            await self.delay(2, 4)
            s = await self.screenshot(page, f"uber_eats_{address_info['id']}_2_feed")
            if s:
                shots.append(s)

            store_info = await self._open_mcdonalds(page, intercepted)
            if not store_info:
                logger.warning(f"[UberEats] McDonald's not found in {address_info['zone']}")
                return generate_demo_records(self.PLATFORM, address_info)

            await self.delay(1.5, 3)
            prices = await self._scrape_prices(page)
            s = await self.screenshot(page, f"uber_eats_{address_info['id']}_3_menu")
            if s:
                shots.append(s)
            shot = shots[-1] if shots else None

            records = []
            base = self._base_record(address_info, "success")
            base.update({
                "delivery_time_min": store_info.get("time_min"),
                "delivery_time_max": store_info.get("time_max"),
                "delivery_fee": store_info.get("delivery_fee"),
                "discount_active": store_info.get("discount_active", False),
                "discount_description": store_info.get("discount_desc"),
                "screenshot_path": shot,
                "all_screenshots": "|".join(shots),
            })

            if prices:
                for pname, pprice in prices.items():
                    r = dict(base)
                    r["product_name"] = pname
                    r["product_price"] = pprice
                    records.append(r)
            else:
                records.append(base)

            return records

        except Exception as exc:
            logger.error(f"[UberEats] Error for {address_info['zone']}: {exc}", exc_info=True)
            return generate_demo_records(self.PLATFORM, address_info)
        finally:
            await ctx.close()

    async def _set_address(self, page: Page, address: str) -> bool:
        for cta in ['button:has-text("Ingresa tu direcci")', 'button:has-text("Pedir ahora")']:
            if await self.try_click(page, cta, 3000):
                await self.delay(1, 2)
                break

        inp = None
        for sel in SELECTORS["address_input"]:
            try:
                inp = await page.wait_for_selector(sel, timeout=4000)
                if inp:
                    break
            except Exception:
                pass

        if not inp:
            return False

        await inp.click()
        await inp.fill("")
        await self.delay(0.3, 0.6)
        await inp.type(address[:40], delay=40)
        await self.delay(1.5, 2.5)

        for sel in SELECTORS["address_suggestion"]:
            try:
                await page.click(sel, timeout=4000)
                await self.delay(2, 3)
                return True
            except Exception:
                pass

        await inp.press("Enter")
        await self.delay(2, 3)
        return True

    async def _open_mcdonalds(self, page: Page, intercepted: dict) -> Optional[dict]:
        for sel in SELECTORS["search_bar"]:
            try:
                s = await page.wait_for_selector(sel, timeout=4000)
                if s:
                    await s.click()
                    await s.fill("McDonald's")
                    await self.delay(1.5, 2.5)
                    break
            except Exception:
                pass

        for sel in SELECTORS["mcdonalds_link"]:
            try:
                await page.click(sel, timeout=6000)
                await self.delay(2, 3)
                return await self._parse_store_header(page)
            except Exception:
                pass

        if "getFeedV1" in intercepted:
            return self._parse_feed_data(intercepted["getFeedV1"])

        return None

    async def _parse_store_header(self, page: Page) -> dict:
        info: dict = {}
        try:
            body = await page.text_content("body") or ""
            t_min, t_max = self.parse_minutes(body)
            if t_min:
                info["time_min"] = t_min
                info["time_max"] = t_max

            if re.search(r"env[íi]o\s*gratis", body, re.I):
                info["delivery_fee"] = 0.0
                info["discount_active"] = True
                info["discount_desc"] = "Envío gratis"
            else:
                m = re.search(r"\$\s*(\d+(?:\.\d+)?)\s*de?\s*env[íi]o", body, re.I)
                if m:
                    info["delivery_fee"] = float(m.group(1))

        except Exception as e:
            logger.debug(f"[UberEats] parse_store_header error: {e}")
        return info

    def _parse_feed_data(self, feed: dict) -> Optional[dict]:
        try:
            stores = (
                feed.get("data", {})
                .get("feedItems", [])
            )
            for item in stores:
                title = item.get("store", {}).get("title", {}).get("text", "")
                if "mcdonald" in title.lower():
                    fd = item.get("store", {}).get("fareInfo", {})
                    etd = item.get("store", {}).get("etaRange", {})
                    return {
                        "time_min": etd.get("min"),
                        "time_max": etd.get("max"),
                        "delivery_fee": fd.get("deliveryFee"),
                    }
        except Exception:
            pass
        return None

    async def _scrape_prices(self, page: Page) -> dict:
        prices: dict = {}
        targets = [
            ("Big Mac", ["big mac", "bigmac"]),
            ("Combo Big Mac", ["combo big mac", "big mac combo"]),
            ("Coca-Cola 500ml", ["coca-cola 500", "coca cola 500", "coke 500ml"]),
        ]
        try:
            body = await page.text_content("body") or ""
            for pname, terms in targets:
                for term in terms:
                    pattern = rf"{re.escape(term)}.{{0,80}}\$\s*([\d,]+(?:\.\d{{1,2}})?)"
                    m = re.search(pattern, body, re.I)
                    if m:
                        try:
                            price = float(m.group(1).replace(",", ""))
                            if 20 <= price <= 500:
                                prices[pname] = price
                                break
                        except ValueError:
                            pass
        except Exception as e:
            logger.debug(f"[UberEats] scrape_prices error: {e}")
        return prices
