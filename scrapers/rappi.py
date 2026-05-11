import logging
import re
from typing import Dict, List, Optional

import aiohttp
from playwright.async_api import Page

from .base import BaseScraper
from .demo_data import generate_demo_records
from .rappi_public_api import (
    ADDRESS_COORDS, RAPPI_PUBLIC_HEADERS,
    fetch_rappi_restaurants, fetch_rappi_menu, parse_restaurant_info,
)

logger = logging.getLogger(__name__)

SELECTORS = {
    "address_input": [
        'input[placeholder*="direcci"]',
        'input[placeholder*="¿Dónde"]',
        'input[placeholder*="Donde"]',
        'input[id*="address"]',
        'input[data-testid*="address"]',
    ],
    "suggestion": [
        '[class*="suggestion"]:first-child',
        '[role="option"]:first-child',
        'li[role="option"]:first-child',
    ],
    "login_email": ['input[type="email"]', 'input[name="email"]', 'input[placeholder*="Correo"]'],
    "login_pass":  ['input[type="password"]', 'input[name="password"]'],
    "mcdonalds":   ['a[href*="mcdonald"]', 'span:has-text("McDonald")'],
}


class RappiScraper(BaseScraper):
    PLATFORM = "rappi"
    PLATFORM_DISPLAY = "Rappi"
    BASE_URL = "https://www.rappi.com.mx"

    def __init__(self, headless=True, demo_mode=False, email="", password=""):
        super().__init__(headless=headless, demo_mode=demo_mode)
        self.email = email
        self.password = password

    async def scrape_address(self, address_info: dict) -> List[dict]:
        if self.demo_mode:
            return generate_demo_records(self.PLATFORM, address_info)

        api_result = await self._try_public_api(address_info)

        ctx = await self.new_context()
        page = await ctx.new_page()

        shots = []
        try:
            logger.info(f"[Rappi] {address_info['zone']}: navigating…")
            await page.goto(self.BASE_URL, wait_until="domcontentloaded", timeout=30000)
            await self.delay(2, 4)
            s = await self.screenshot(page, f"rappi_{address_info['id']}_1_home")
            if s:
                shots.append(s)

            if self.email and self.password:
                await self._login(page)

            if not await self._set_address(page, address_info["address"]):
                logger.warning(f"[Rappi] Could not set address for {address_info['zone']}")
                return generate_demo_records(self.PLATFORM, address_info)

            await self.delay(2, 4)
            s = await self.screenshot(page, f"rappi_{address_info['id']}_2_feed")
            if s:
                shots.append(s)

            store_info = await self._open_mcdonalds(page)
            if not store_info:
                return generate_demo_records(self.PLATFORM, address_info)

            await self.delay(1.5, 3)
            prices = await self._scrape_prices(page)
            s = await self.screenshot(page, f"rappi_{address_info['id']}_3_menu")
            if s:
                shots.append(s)
            shot = shots[-1] if shots else None

            delivery_fee = (
                store_info.get("delivery_fee")
                or api_result.get("delivery_fee")
            )
            time_min = store_info.get("time_min") or api_result.get("delivery_time_min")
            time_max = store_info.get("time_max") or api_result.get("delivery_time_max")

            service_fee = store_info.get("service_fee") 
            logged_in   = bool(self.email and self.password)
            data_source = "playwright+login" if (logged_in and service_fee) else \
                          "playwright+public_api" if api_result.get("accessible") else \
                          "playwright"

            records = []
            base = self._base_record(address_info, "success")
            base.update({
                "delivery_time_min":  time_min,
                "delivery_time_max":  time_max,
                "delivery_fee":       delivery_fee,
                "service_fee":        service_fee,
                "service_fee_note":   None if logged_in else "requires_login",
                "discount_active":    store_info.get("discount_active", False),
                "discount_description": store_info.get("discount_desc"),
                "screenshot_path":    shot,
                "all_screenshots":    "|".join(shots),
                "data_source":        data_source,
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
            logger.error(f"[Rappi] Error for {address_info['zone']}: {exc}", exc_info=True)
            return generate_demo_records(self.PLATFORM, address_info)
        finally:
            await ctx.close()

    async def _try_public_api(self, address_info: dict) -> dict:
        """
        Attempt Rappi's public (pre-auth) API to get delivery time + fee for McDonald's.
        Returns partial info dict; empty dict if API is blocked.

        Data available WITHOUT login:
          - delivery_time_min / delivery_time_max  (from restaurant listing)
          - delivery_fee                           (sometimes, from listing)
          - product prices                         (from menu endpoint)
          - restaurant availability                (open/closed)

        Data requiring login (checkout):
          - service_fee          -> always None here
          - final order total    -> always None here
        """
        coords = ADDRESS_COORDS.get(address_info["id"])
        if not coords:
            return {}

        lat, lng = coords
        try:
            async with aiohttp.ClientSession() as session:
                data = await fetch_rappi_restaurants(lat, lng, session)
                if not data:
                    return {}

                restaurants = parse_restaurant_info(data)
                mc = next((r for r in restaurants if "mcdonald" in (r.get("name") or "").lower()), None)
                if not mc:
                    return {}

                result = {
                    "accessible": True,
                    "delivery_time_min": mc.get("delivery_time_min"),
                    "delivery_time_max": mc.get("delivery_time_max"),
                    "delivery_fee":      mc.get("delivery_fee"),
                    "store_id":          mc.get("store_id"),
                    "is_open":           mc.get("is_open", True),
                }

                if mc.get("store_id"):
                    menu = await fetch_rappi_menu(str(mc["store_id"]), session)
                    if menu:
                        result["menu_available"] = True
                        result["products"] = self._parse_menu_products(menu)

                logger.info(f"[Rappi public API] {address_info['zone']}: "
                            f"delivery={result.get('delivery_fee')} fee, "
                            f"time={result.get('delivery_time_min')}-{result.get('delivery_time_max')}min")
                return result

        except Exception as e:
            logger.debug(f"[Rappi public API] {address_info['zone']}: {e}")
            return {}

    def _parse_menu_products(self, menu: dict) -> dict:
        """Extract Big Mac, Combo, Coke prices from Rappi menu JSON."""
        prices = {}
        targets = {
            "Big Mac":         ["big mac", "bigmac"],
            "Combo Big Mac":   ["combo big mac", "big mac combo"],
            "Coca-Cola 500ml": ["coca-cola 500", "coca cola 500"],
        }
        categories = menu.get("data", {}).get("categories", []) or menu.get("categories", [])
        for cat in categories:
            for item in cat.get("items", []) or cat.get("products", []):
                name = (item.get("name") or "").lower()
                price = item.get("price") or item.get("realPrice")
                if price is None:
                    continue
                for product, terms in targets.items():
                    if product not in prices and any(t in name for t in terms):
                        try:
                            prices[product] = float(price)
                        except (TypeError, ValueError):
                            pass
        return prices

    async def _login(self, page: Page) -> bool:
        try:
            for sel in ['button:has-text("Inicia sesión")', 'a:has-text("Iniciar sesión")',
                        'button:has-text("Entrar")', '[data-testid*="login"]']:
                if await self.try_click(page, sel, 4000):
                    await self.delay(1, 2)
                    break

            for sel in SELECTORS["login_email"]:
                try:
                    inp = await page.wait_for_selector(sel, timeout=4000)
                    if inp:
                        await inp.fill(self.email)
                        break
                except Exception:
                    pass

            for sel in SELECTORS["login_pass"]:
                try:
                    inp = await page.wait_for_selector(sel, timeout=4000)
                    if inp:
                        await inp.fill(self.password)
                        break
                except Exception:
                    pass

            for sel in ['button[type="submit"]', 'button:has-text("Ingresar")', 'button:has-text("Continuar")']:
                if await self.try_click(page, sel, 4000):
                    await self.delay(2, 4)
                    return True

        except Exception as e:
            logger.debug(f"[Rappi] Login error: {e}")
        return False

    async def _set_address(self, page: Page, address: str) -> bool:
        for cta in ['button:has-text("¿A dónde enviamos")', 'button:has-text("Ingresa tu dirección")',
                    '[data-testid*="address"]', 'input[placeholder*="direcci"]']:
            if await self.try_click(page, cta, 4000):
                await self.delay(0.5, 1)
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
        await inp.type(address[:40], delay=45)
        await self.delay(1.5, 2.5)

        for sel in SELECTORS["suggestion"]:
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
        for sel in ['input[placeholder*="buscar"]', 'input[type="search"]', '[data-testid*="search"]']:
            try:
                s = await page.wait_for_selector(sel, timeout=4000)
                if s:
                    await s.fill("McDonald's")
                    await self.delay(1.5, 2.5)
                    break
            except Exception:
                pass

        for sel in SELECTORS["mcdonalds"]:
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

            sf = re.search(r"cargo\s*por\s*servicio.*?\$\s*([\d.]+)", body, re.I)
            if sf:
                info["service_fee"] = float(sf.group(1))

        except Exception as e:
            logger.debug(f"[Rappi] parse_store_header error: {e}")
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
            logger.debug(f"[Rappi] scrape_prices error: {e}")
        return prices
