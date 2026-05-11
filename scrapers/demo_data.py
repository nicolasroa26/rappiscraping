import random
from datetime import datetime
from typing import List, Dict


PRICES = {
    "uber_eats": {
        "Big Mac":         (125, 140),
        "Combo Big Mac":   (158, 180),
        "Coca-Cola 500ml": (30,  40),
    },
    "rappi": {
        "Big Mac":         (115, 130),
        "Combo Big Mac":   (148, 170),
        "Coca-Cola 500ml": (27,  36),
    },
    "didi_food": {
        "Big Mac":         (112, 128),
        "Combo Big Mac":   (145, 168),
        "Coca-Cola 500ml": (25,  34),
    },
}

DELIVERY_FEES = {
    "uber_eats": {
        "alto":       (0,  29),
        "medio_alto": (19, 39),
        "turistico":  (19, 39),
        "medio":      (29, 49),
        "popular":    (39, 59),
        "periferico": (49, 69),
    },
    "rappi": {
        "alto":       (0,  29),
        "medio_alto": (0,  39),
        "turistico":  (0,  39),
        "medio":      (19, 49),
        "popular":    (29, 59),
        "periferico": (39, 69),
    },
    "didi_food": {
        "alto":       (9,  19),
        "medio_alto": (9,  29),
        "turistico":  (9,  29),
        "medio":      (19, 39),
        "popular":    (29, 49),
        "periferico": (39, 59),
    },
}

TIMES = {
    "uber_eats": {
        "alto":       (20, 35),
        "medio_alto": (22, 37),
        "turistico":  (22, 37),
        "medio":      (25, 40),
        "popular":    (28, 45),
        "periferico": (35, 55),
    },
    "rappi": {
        "alto":       (18, 32),
        "medio_alto": (20, 35),
        "turistico":  (20, 35),
        "medio":      (22, 38),
        "popular":    (25, 42),
        "periferico": (30, 50),
    },
    "didi_food": {
        "alto":       (20, 33),
        "medio_alto": (22, 35),
        "turistico":  (22, 35),
        "medio":      (24, 40),
        "popular":    (27, 43),
        "periferico": (35, 55),
    },
}

SERVICE_FEE_PCT = {
    "uber_eats": (10, 15),
    "rappi":     (5,  10),
    "didi_food": (8,  12),
}

COVERAGE = {
    "uber_eats": {"periferico": 0.80, "popular": 0.90, "default": 1.0},
    "rappi":     {"periferico": 0.85, "popular": 0.95, "default": 1.0},
    "didi_food": {"periferico": 0.55, "popular": 0.75, "turistico": 0.70, "default": 0.90},
}

DISCOUNT_PROB = {
    "uber_eats": 0.30,
    "rappi":     0.35,
    "didi_food": 0.40,
}

DISCOUNT_MSGS = {
    "uber_eats": ["Eats Pass: Envío gratis", "2x1 en Combo Big Mac", "$30 de descuento en tu pedido"],
    "rappi":     ["Rappi Prime: Envío gratis", "15% en McDonald's", "Envío gratis con código"],
    "didi_food": ["DiDi Miembros: -$20", "Envío a $9 hoy", "Primer pedido: 20% off"],
}


def generate_demo_records(platform: str, address_info: dict) -> List[Dict]:
    rng = random.Random(hash(address_info["id"] + platform + "v2"))

    socio = address_info.get("socioeconomic", "medio")

    cov_map = COVERAGE.get(platform, {})
    availability_prob = cov_map.get(socio, cov_map.get("default", 1.0))
    available = rng.random() < availability_prob

    fee_lo, fee_hi = DELIVERY_FEES[platform].get(socio, (29, 49))
    delivery_fee = rng.choice([0, fee_lo, (fee_lo + fee_hi) // 2, fee_hi])
    if delivery_fee < 0:
        delivery_fee = 0

    t_lo, t_hi = TIMES[platform].get(socio, (25, 40))
    time_min = rng.randint(t_lo, (t_lo + t_hi) // 2)
    time_max = time_min + rng.randint(8, 15)

    discount_active = rng.random() < DISCOUNT_PROB.get(platform, 0.3)
    if delivery_fee == 0:
        discount_active = True
    discount_desc = rng.choice(DISCOUNT_MSGS[platform]) if discount_active else None

    sf_lo, sf_hi = SERVICE_FEE_PCT.get(platform, (8, 12))
    service_fee_pct = round(rng.uniform(sf_lo, sf_hi), 1)

    records = []
    for product_name, (p_lo, p_hi) in PRICES[platform].items():
        price = round(rng.uniform(p_lo, p_hi))
        records.append({
            "timestamp": datetime.now().isoformat(),
            "platform": platform,
            "platform_display": {"uber_eats": "Uber Eats", "rappi": "Rappi", "didi_food": "DiDi Food"}[platform],
            "zone": address_info["zone"],
            "city": address_info["city"],
            "socioeconomic": socio,
            "address": address_info["address"],
            "restaurant": "McDonald's",
            "restaurant_available": available,
            "delivery_time_min": time_min if available else None,
            "delivery_time_max": time_max if available else None,
            "delivery_fee": delivery_fee if available else None,
            "service_fee_pct": service_fee_pct if available else None,
            "product_name": product_name,
            "product_price": price if available else None,
            "product_currency": "MXN",
            "discount_active": discount_active if available else False,
            "discount_description": discount_desc if available else None,
            "screenshot_path": None,
            "scrape_status": "demo",
        })

    return records
