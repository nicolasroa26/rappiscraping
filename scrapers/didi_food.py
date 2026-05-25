import logging
import re
from typing import Dict, List, Optional

from playwright.async_api import Page

from .base import BaseScraper
from .demo_data import generate_demo_records

logger = logging.getLogger(__name__)

CANDIDATE_URLS = [
    "https://www.didi-food.com/es-MX/",
    "https://www.didi-food.com/",
    "https://food.didiglobal.com/mx",
    "https://www.didi.com.mx/food",
    "https://food.didiglobal.com",
]


class DidiScraper(BaseScraper):
    PLATFORM = "didi_food"
    PLATFORM_DISPLAY = "DiDi Food"

    async def scrape_address(self, address_info: dict) -> List[dict]:
        if self.demo_mode:
            return generate_demo_records(self.PLATFORM, address_info)

        ctx = await self.new_context()
        page = await ctx.new_page()

        shots = []
        try:
            logger.info(f"[DiDi] {address_info['zone']}: navigating…")

            loaded = False
            for url in CANDIDATE_URLS:
                try:
                    await page.goto(url, wait_until="domcontentloaded", timeout=20000)
                    loaded = True
                    break
                except Exception:
                    continue

            if not loaded:
                logger.warning(f"[DiDi] Could not reach DiDi Food for {address_info['zone']}")
                return generate_demo_records(self.PLATFORM, address_info)

            await self.delay(2, 4)
            s = await self.screenshot(page, f"didi_{address_info['id']}_1_home")
            if s:
                shots.append(s)

            if not await self._set_address(page, address_info["address"]):
                logger.warning(f"[DiDi] Could not set address for {address_info['zone']}")
                return generate_demo_records(self.PLATFORM, address_info)

            await self.delay(2, 4)
            s = await self.screenshot(page, f"didi_{address_info['id']}_2_feed")
            if s:
                shots.append(s)

            store_info = await self._open_mcdonalds(page)
            if not store_info:
                return generate_demo_records(self.PLATFORM, address_info)

            await self.delay(1.5, 3)
            prices = await self._scrape_prices(page)
            s = await self.screenshot(page, f"didi_{address_info['id']}_3_menu")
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
            logger.error(f"[DiDi] Error for {address_info['zone']}: {exc}", exc_info=True)
            return generate_demo_records(self.PLATFORM, address_info)
        finally:
            await ctx.close()

    async def _set_address(self, page: Page, address: str) -> bool:
        for cta in [
            'button:has-text("Ingresa tu ubicaci")',
            'button:has-text("Pedir ahora")',
            'input[placeholder*="direcci"]',
            'input[placeholder*="Ingresa"]',
        ]:
            if await self.try_click(page, cta, 4000):
                await self.delay(0.5, 1)
                break

        inp = None
        for sel in [
            'input[placeholder*="direcci"]',
            'input[placeholder*="ubicaci"]',
            'input[type="text"]',
        ]:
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
        await inp.type(address[:40], delay=45)
        await self.delay(1.5, 2.5)

        for sel in ['[role="option"]:first-child', 'li[role="option"]:first-child',
                    '[class*="suggestion"]:first-child']:
            try:
                await page.click(sel, timeout=4000)
                await self.delay(2, 3)
                return True
            except Exception:
                pass

        await inp.press("Enter")
        await self.delay(2, 3)
        return True

    async def _open_mcdonalds(self, page: Page) -> Optional[dict]:
        for sel in ['input[placeholder*="busca"]', 'input[type="search"]', '[placeholder*="Busca"]']:
            try:
                s = await page.wait_for_selector(sel, timeout=4000)
                if s:
                    await s.fill("McDonald's")
                    await self.delay(1.5, 2.5)
                    break
            except Exception:
                pass

        for sel in ['a[href*="mcdonald"]', 'span:has-text("McDonald")', 'div:has-text("McDonald\'s")']:
            try:
                await page.click(sel, timeout=6000)
                await self.delay(2, 3)
                return await self._parse_store_header(page)
            except Exception:
                pass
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
            logger.debug(f"[DiDi] parse_store_header error: {e}")
        return info

    async def _scrape_prices(self, page: Page) -> dict:
        prices: dict = {}
        targets = [
            ("Big Mac", ["big mac", "bigmac"]),
            ("Combo Big Mac", ["combo big mac", "big mac combo"]),
            ("Coca-Cola 500ml", ["coca-cola 500", "coca cola 500"]),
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
            logger.debug(f"[DiDi] scrape_prices error: {e}")
        return prices
