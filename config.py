import os
from dotenv import load_dotenv

load_dotenv()

ADDRESSES = [
    {"id": "cdmx_polanco",       "zone": "Polanco",        "city": "CDMX",           "socioeconomic": "alto",       "address": "Presidente Masaryk 61, Polanco, 11560 CDMX, Mexico"},
    {"id": "cdmx_santa_fe",      "zone": "Santa Fe",       "city": "CDMX",           "socioeconomic": "alto",       "address": "Av. Santa Fe 505, Santa Fe, 05348 CDMX, Mexico"},
    {"id": "cdmx_condesa",       "zone": "Condesa",        "city": "CDMX",           "socioeconomic": "medio_alto", "address": "Av. Amsterdam 317, Condesa, 06140 CDMX, Mexico"},
    {"id": "cdmx_roma",          "zone": "Roma Norte",     "city": "CDMX",           "socioeconomic": "medio_alto", "address": "Alvaro Obregon 171, Roma Norte, 06700 CDMX, Mexico"},
    {"id": "cdmx_napoles",       "zone": "Napoles",        "city": "CDMX",           "socioeconomic": "medio_alto", "address": "Insurgentes Sur 1602, Credito Constructor, 03940 CDMX, Mexico"},
    {"id": "cdmx_coyoacan",      "zone": "Coyoacan",       "city": "CDMX",           "socioeconomic": "medio",      "address": "Av. Universidad 1953, Copilco, Coyoacan, 04360 CDMX, Mexico"},
    {"id": "cdmx_tlalpan",       "zone": "Tlalpan",        "city": "CDMX",           "socioeconomic": "medio",      "address": "Calzada de Tlalpan 3800, Villa Coapa, Tlalpan, 14390 CDMX, Mexico"},
    {"id": "cdmx_azcapotzalco",  "zone": "Azcapotzalco",  "city": "CDMX",           "socioeconomic": "medio",      "address": "Av. Azcapotzalco 486, Azcapotzalco, 02000 CDMX, Mexico"},
    {"id": "cdmx_iztapalapa",    "zone": "Iztapalapa",     "city": "CDMX",           "socioeconomic": "popular",    "address": "Ermita Iztapalapa 3493, Iztapalapa, 09840 CDMX, Mexico"},
    {"id": "cdmx_tepito",        "zone": "Tepito",         "city": "CDMX",           "socioeconomic": "popular",    "address": "Eje 1 Norte Mosqueta 14, Tepito, 06900 CDMX, Mexico"},
    {"id": "cdmx_xochimilco",    "zone": "Xochimilco",     "city": "CDMX",           "socioeconomic": "periferico", "address": "Division del Norte 100, Xochimilco, 16050 CDMX, Mexico"},
    {"id": "zmvm_ecatepec",      "zone": "Ecatepec",       "city": "ZMVM",           "socioeconomic": "periferico", "address": "Av. Central 28, Nueva York, Ecatepec, 55040 Estado de Mexico"},
    {"id": "zmvm_naucalpan",     "zone": "Naucalpan",      "city": "ZMVM",           "socioeconomic": "medio",      "address": "Blvd. Manuel Avila Camacho 2900, Naucalpan, 53370 Estado de Mexico"},
    {"id": "gdl_centro",         "zone": "Centro",         "city": "Guadalajara",    "socioeconomic": "medio",      "address": "Av. Juarez 975, Centro, Guadalajara, 44100 Jalisco, Mexico"},
    {"id": "gdl_zapopan",        "zone": "Zapopan",        "city": "Guadalajara",    "socioeconomic": "alto",       "address": "Av. Patria 1501, Zapopan, 45040 Jalisco, Mexico"},
    {"id": "mty_centro",         "zone": "Centro",         "city": "Monterrey",      "socioeconomic": "medio",      "address": "Av. Juarez 1000, Centro, Monterrey, 64000 NL, Mexico"},
    {"id": "mty_san_pedro",      "zone": "San Pedro",      "city": "Monterrey",      "socioeconomic": "alto",       "address": "Vasconcelos 150, San Pedro Garza Garcia, 66220 NL, Mexico"},
    {"id": "pue_centro",         "zone": "Centro",         "city": "Puebla",         "socioeconomic": "medio",      "address": "Reforma 105, Centro Historico, Puebla, 72000 Puebla, Mexico"},
    {"id": "can_zona_hotelera",  "zone": "Zona Hotelera",  "city": "Cancun",         "socioeconomic": "turistico",  "address": "Blvd. Kukulcan Km 9, Zona Hotelera, 77500 Cancun, QRoo, Mexico"},
    {"id": "tij_centro",         "zone": "Centro",         "city": "Tijuana",        "socioeconomic": "medio",      "address": "Av. Revolucion 987, Centro, Tijuana, 22000 BC, Mexico"},
]

REFERENCE_PRODUCTS = [
    {"name": "Big Mac",         "search_terms": ["big mac", "bigmac", "Big Mac"]},
    {"name": "Combo Big Mac",   "search_terms": ["combo big mac", "big mac combo", "Combo Big Mac", "Big Mac Combo"]},
    {"name": "Coca-Cola 500ml", "search_terms": ["coca-cola 500", "coca cola 500", "coke 500", "Coca-Cola 500"]},
]

PLATFORMS = {
    "rappi": {
        "display_name": "Rappi",
        "base_url": "https://www.rappi.com.mx",
        "color": "#FF441F",
        "email": os.getenv("RAPPI_EMAIL", ""),
        "password": os.getenv("RAPPI_PASSWORD", ""),
    },
    "uber_eats": {
        "display_name": "Uber Eats",
        "base_url": "https://www.ubereats.com/mx",
        "color": "#06C167",
        "email": os.getenv("UBER_EATS_EMAIL", ""),
        "password": os.getenv("UBER_EATS_PASSWORD", ""),
    },
    "didi_food": {
        "display_name": "DiDi Food",
        "base_url": "https://food.didiglobal.com",
        "color": "#FF6B35",
        "email": os.getenv("DIDI_EMAIL", ""),
        "password": os.getenv("DIDI_PASSWORD", ""),
    },
}

SCRAPER_CONFIG = {
    "headless": True,
    "min_delay": 1.5,
    "max_delay": 4.0,
    "timeout": 30000,
    "screenshot": True,
    "retry_attempts": 2,
}
