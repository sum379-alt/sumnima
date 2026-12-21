"""Collects real station data from OpenStreetMap. Prices are demonstration data."""
import json
import os
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import config

MODE = "live"


def demo_price(fuel, number):
    base = {"Gasoline": 1600, "Diesel": 1480, "LPG": 1000}[fuel]
    return float(base + number % 20 * 5)


def fetch_stations(region, fuel):
    query = urlencode({"q": "fuel in " + config.REGIONS[region], "format": "jsonv2",
                       "extratags": 1, "limit": 40})
    request = Request(config.API_URL + "?" + query,
                      headers={"User-Agent": config.USER_AGENT})
    global MODE
    try:
        with urlopen(request, timeout=config.TIMEOUT) as reply:
            rows = json.loads(reply.read().decode("utf-8"))
        MODE = "live"
    except Exception:
        # Use a saved file, for example Seongnam.json
        path = os.path.join(config.BASE_DIR, region + ".json")
        if not os.path.exists(path):
            path += ".txt"  # Windows sometimes adds .txt
        if not os.path.exists(path):
            raise ValueError("no file " + region + ".json")
        with open(path, encoding="utf-8-sig") as saved:
            rows = json.load(saved)
        MODE = "saved file"

    stations = []
    for r in rows:
        name = r.get("name") or "Unnamed station"
        if r.get("type") != "fuel" or "CNG" in name:
            continue
        tags = r.get("extratags") or {}
        details = "Operating hours: %s\nPhone: %s" % (
            tags.get("opening_hours", "not listed"), tags.get("phone", "not listed"))
        stations.append({"id": str(r["osm_id"]), "name": name,
                         "address": r.get("display_name", ""),
                         "price": demo_price(fuel, r["osm_id"]), "brand": details,
                         "x": float(r["lon"]), "y": float(r["lat"]),
                         "source": "OSM"})
    if not stations:
        raise ValueError("No stations found")
    return stations


def demo_stations(region, fuel):
    areas = ["Central", "North", "South", "East", "West", "River"]
    spots = [(50, 50), (45, 85), (55, 12), (88, 55), (10, 40), (65, 68)]
    return [{"id": "DEMO-%s-%d" % (region, i), "name": "Demo %s Station" % area,
             "address": "%s, %s district (sample address)" % (region, area),
             "price": demo_price(fuel, i * 7), "brand": "DEMO",
             "x": spots[i][0], "y": spots[i][1], "source": "DEMO"}
            for i, area in enumerate(areas)]
