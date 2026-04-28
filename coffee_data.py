"""Shared coffee shop data access and filtering helpers."""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request


ATLANTA_CENTER = {"lat": 33.7490, "lon": -84.3880}
DEFAULT_RADIUS_METERS = 25_000
OVERPASS_URL = "https://overpass-api.de/api/interpreter"

FALLBACK_SHOPS = [
    {
        "name": "East Pole Coffee Co.",
        "lat": 33.8061,
        "lon": -84.3616,
        "address": "255 Ottley Dr NE, Atlanta, GA",
        "website": "https://eastpole.coffee",
        "neighborhood": "Buckhead",
        "roaster": True,
        "source": "fallback",
    },
    {
        "name": "Brash Coffee",
        "lat": 33.8417,
        "lon": -84.3798,
        "address": "1168 Howell Mill Rd NW, Atlanta, GA",
        "website": "https://brash.coffee",
        "neighborhood": "West Midtown",
        "roaster": True,
        "source": "fallback",
    },
    {
        "name": "Chrome Yellow Trading Co.",
        "lat": 33.7833,
        "lon": -84.3790,
        "address": "501 Edgewood Ave SE, Atlanta, GA",
        "website": "https://chromeyellow.coffee",
        "neighborhood": "Old Fourth Ward",
        "roaster": False,
        "source": "fallback",
    },
    {
        "name": "Dancing Goats Coffee Bar",
        "lat": 33.7727,
        "lon": -84.3521,
        "address": "650 North Ave NE, Atlanta, GA",
        "website": "https://dancinggoats.com",
        "neighborhood": "Poncey-Highland",
        "roaster": True,
        "source": "fallback",
    },
    {
        "name": "Rev Coffee",
        "lat": 33.8835,
        "lon": -84.4720,
        "address": "1680 Spring Rd SE, Smyrna, GA",
        "website": "https://revcoffee.com",
        "neighborhood": "Smyrna",
        "roaster": True,
        "source": "fallback",
    },
    {
        "name": "Academy Coffee",
        "lat": 33.7577,
        "lon": -84.3651,
        "address": "622 McDonough Blvd SE, Atlanta, GA",
        "website": "https://www.academycoffeeatl.com",
        "neighborhood": "Peoplestown",
        "roaster": False,
        "source": "fallback",
    },
]


def build_overpass_query(lat: float, lon: float, radius_meters: int) -> str:
    return (
        f"[out:json][timeout:25];"
        f"("
        f'node["amenity"="cafe"](around:{radius_meters},{lat},{lon});'
        f'way["amenity"="cafe"](around:{radius_meters},{lat},{lon});'
        f'relation["amenity"="cafe"](around:{radius_meters},{lat},{lon});'
        f'node["shop"="coffee"](around:{radius_meters},{lat},{lon});'
        f'way["shop"="coffee"](around:{radius_meters},{lat},{lon});'
        f'relation["shop"="coffee"](around:{radius_meters},{lat},{lon});'
        f");"
        f"out center tags;"
    )


def infer_neighborhood(shop: dict) -> str:
    address = (shop.get("address") or "").lower()
    name = shop["name"].lower()

    rules = [
        ("midtown", "Midtown"),
        ("buckhead", "Buckhead"),
        ("virginia-highland", "Virginia-Highland"),
        ("ponce", "Poncey-Highland"),
        ("decatur", "Decatur"),
        ("smyrna", "Smyrna"),
        ("old fourth ward", "Old Fourth Ward"),
        ("west midtown", "West Midtown"),
        ("inman park", "Inman Park"),
        ("grant park", "Grant Park"),
    ]
    for needle, label in rules:
        if needle in address or needle in name:
            return label
    return "Atlanta Area"


def fetch_coffee_shops(lat: float, lon: float, radius_meters: int) -> list[dict]:
    query = build_overpass_query(lat, lon, radius_meters)
    payload = urllib.parse.urlencode({"data": query}).encode("utf-8")
    request = urllib.request.Request(
        OVERPASS_URL,
        data=payload,
        headers={"User-Agent": "atlanta-coffee-map/1.0"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Unable to fetch data from Overpass: {exc}") from exc

    shops = []
    seen = set()
    for element in data.get("elements", []):
        tags = element.get("tags", {})
        name = tags.get("name")
        if not name:
            continue

        shop_lat = element.get("lat", element.get("center", {}).get("lat"))
        shop_lon = element.get("lon", element.get("center", {}).get("lon"))
        if shop_lat is None or shop_lon is None:
            continue

        dedupe_key = (name.strip().lower(), round(shop_lat, 5), round(shop_lon, 5))
        if dedupe_key in seen:
            continue
        seen.add(dedupe_key)

        address_parts = [
            tags.get("addr:housenumber"),
            tags.get("addr:street"),
            tags.get("addr:city"),
        ]
        address = ", ".join(part for part in address_parts if part)

        shop = {
            "name": name.strip(),
            "lat": shop_lat,
            "lon": shop_lon,
            "address": address,
            "website": tags.get("website", ""),
            "neighborhood": "",
            "roaster": "roastery" in tags.get("name", "").lower()
            or tags.get("microbrewery") == "yes",
            "source": "openstreetmap",
        }
        shop["neighborhood"] = infer_neighborhood(shop)
        shops.append(shop)

    return sorted(shops, key=lambda shop: shop["name"].lower())


def load_shops(radius_meters: int = DEFAULT_RADIUS_METERS) -> tuple[list[dict], str]:
    try:
        shops = fetch_coffee_shops(
            ATLANTA_CENTER["lat"],
            ATLANTA_CENTER["lon"],
            radius_meters,
        )
        if not shops:
            raise RuntimeError("No shops were returned from Overpass.")
        return shops, "Live OpenStreetMap cafe and coffee-shop data"
    except RuntimeError as exc:
        return FALLBACK_SHOPS, f"Curated starter data because live fetch failed ({exc})"


def available_neighborhoods(shops: list[dict]) -> list[str]:
    return sorted({shop.get("neighborhood") or "Atlanta Area" for shop in shops})


def filter_shops(
    shops: list[dict],
    search: str = "",
    neighborhood: str = "",
    roaster_only: bool = False,
    has_website: bool = False,
) -> list[dict]:
    search_lower = search.strip().lower()

    filtered = []
    for shop in shops:
        if search_lower:
            haystack = " ".join(
                [
                    shop.get("name", ""),
                    shop.get("address", ""),
                    shop.get("neighborhood", ""),
                ]
            ).lower()
            if search_lower not in haystack:
                continue

        if neighborhood and (shop.get("neighborhood") or "Atlanta Area") != neighborhood:
            continue

        if roaster_only and not shop.get("roaster"):
            continue

        if has_website and not shop.get("website"):
            continue

        filtered.append(shop)

    return filtered
