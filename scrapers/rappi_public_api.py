import asyncio
import json
import logging
from typing import Dict, List, Optional
import aiohttp

logger = logging.getLogger(__name__)

RAPPI_PUBLIC_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json",
    "Accept-Language": "es-MX,es;q=0.9",
    "Origin": "https://www.rappi.com.mx",
    "Referer": "https://www.rappi.com.mx/",
}

ADDRESS_COORDS = {
    "cdmx_polanco":      (19.4330, -99.1943),
    "cdmx_condesa":      (19.4112, -99.1727),
    "cdmx_roma":         (19.4167, -99.1608),
    "cdmx_iztapalapa":   (19.3553, -99.0627),
    "cdmx_tepito":       (19.4400, -99.1250),
    "cdmx_santa_fe":     (19.3638, -99.2611),
    "cdmx_coyoacan":     (19.3500, -99.1622),
    "gdl_centro":        (20.6597, -103.3496),
    "mty_centro":        (25.6866, -100.3161),
    "mty_san_pedro":     (25.6564, -100.4020),
}


async def fetch_rappi_restaurants(lat: float, lng: float,
                                  session: aiohttp.ClientSession) -> Optional[dict]:
    """
    Hit Rappi's public restaurant-listing endpoint.
    Returns raw JSON or None if blocked/unavailable.

    What this CAN return without login:
      - Restaurant name, logo, rating
      - Estimated delivery time
      - Delivery fee (when shown publicly)
      - Whether restaurant is open/closed
      - Menu categories (sometimes)

    What this CANNOT return without login:
      - Service fee (only at checkout)
      - Final order total
      - Personalized promotions tied to account
    """
    url = (
        f"https://services.rappi.com.mx/api/prime/restaurants/all"
        f"?lat={lat}&lng={lng}&limit=50&offset=0"
    )
    try:
        async with session.get(url, headers=RAPPI_PUBLIC_HEADERS, timeout=aiohttp.ClientTimeout(total=15)) as resp:
            if resp.status == 200:
                return await resp.json()
            logger.warning(f"Rappi public API returned {resp.status} for ({lat},{lng})")
            return None
    except Exception as e:
        logger.debug(f"Rappi public API error: {e}")
        return None


async def fetch_rappi_menu(store_id: str,
                           session: aiohttp.ClientSession) -> Optional[dict]:
    url = f"https://services.rappi.com.mx/api/prime/restaurants/{store_id}/menu"
    try:
        async with session.get(url, headers=RAPPI_PUBLIC_HEADERS, timeout=aiohttp.ClientTimeout(total=15)) as resp:
            if resp.status == 200:
                return await resp.json()
            return None
    except Exception as e:
        logger.debug(f"Rappi menu API error for {store_id}: {e}")
        return None


def parse_restaurant_info(data: dict) -> List[dict]:
    restaurants = []
    items = data.get("data", {}).get("restaurants", []) or data.get("results", [])
    for r in items:
        name = r.get("name", "")
        restaurants.append({
            "name": name,
            "store_id": r.get("id") or r.get("storeId"),
            "delivery_time_min": r.get("deliveryTime") or r.get("eta", {}).get("min"),
            "delivery_time_max": r.get("deliveryTimeMax") or r.get("eta", {}).get("max"),
            "delivery_fee": r.get("deliveryFee") or r.get("shippingCost"),
            "is_open": r.get("isOpen", True),
            "rating": r.get("rating") or r.get("score"),
        })
    return restaurants


async def probe_public_api(address_id: str) -> dict:
    coords = ADDRESS_COORDS.get(address_id)
    if not coords:
        return {"error": f"No coordinates for {address_id}"}

    lat, lng = coords
    result = {
        "address_id": address_id,
        "coords": coords,
        "public_api_accessible": False,
        "restaurants_found": 0,
        "mcdonalds_found": False,
        "delivery_time_available": False,
        "delivery_fee_available": False,
        "product_prices_available": False,
        "service_fee_available": False, 
        "note": "service_fee requires checkout (login)",
    }

    async with aiohttp.ClientSession() as session:
        data = await fetch_rappi_restaurants(lat, lng, session)
        if data is None:
            result["note"] = "Public API blocked or unavailable — using Playwright scraper instead"
            return result

        result["public_api_accessible"] = True
        restaurants = parse_restaurant_info(data)
        result["restaurants_found"] = len(restaurants)

        mcdonalds = next((r for r in restaurants if "mcdonald" in r["name"].lower()), None)
        if mcdonalds:
            result["mcdonalds_found"] = True
            result["delivery_time_available"] = mcdonalds["delivery_time_min"] is not None
            result["delivery_fee_available"] = mcdonalds["delivery_fee"] is not None
            result["store_id"] = mcdonalds["store_id"]

            if mcdonalds["store_id"]:
                menu = await fetch_rappi_menu(str(mcdonalds["store_id"]), session)
                result["product_prices_available"] = menu is not None

    return result
