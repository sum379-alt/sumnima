"""Processes data, saves it in SQLite and analyses it."""
import sqlite3

import collector
import config

COLUMNS = ["id", "name", "address", "price", "brand", "x", "y", "source"]


def run(sql, rows=((),)):
    db = sqlite3.connect(config.DB_PATH)
    db.row_factory = sqlite3.Row
    try:
        with db:
            result = []
            for values in rows:
                result = [dict(r) for r in db.execute(sql, values)]
            return result
    finally:
        db.close()


def setup():
    run("CREATE TABLE IF NOT EXISTS stations (region TEXT, fuel TEXT, id TEXT,"
        " name TEXT, address TEXT, price REAL, brand TEXT, x REAL, y REAL,"
        " source TEXT, PRIMARY KEY (region, fuel, id))")


def save(region, fuel, stations):
    run("DELETE FROM stations WHERE region=? AND fuel=?", [(region, fuel)])
    run("INSERT OR REPLACE INTO stations VALUES (?,?,?,?,?,?,?,?,?,?)",
        [[region, fuel] + [s[c] for c in COLUMNS] for s in stations])


def load(region, fuel, text="", order="price"):
    order = order if order in ("price", "name") else "price"
    return run("SELECT * FROM stations WHERE region=? AND fuel=? AND "
               "(address LIKE ? OR name LIKE ?) ORDER BY " + order,
               [(region, fuel, "%" + text + "%", "%" + text + "%")])


def refresh(region, fuel):
    """Try the API. On failure keep saved data, or create demo data."""
    try:
        save(region, fuel, collector.fetch_stations(region, fuel))
        return "Real stations from OpenStreetMap. PRICES ARE DEMO, not real."
    except Exception as error:
        if not load(region, fuel):
            save(region, fuel, collector.demo_stations(region, fuel))
        rows = load(region, fuel)
        kind = "DEMONSTRATION data (not real)" if rows[0]["source"] == "DEMO" else "saved OpenStreetMap stations with DEMO prices"
        return "API unavailable (%s). Showing %s." % (str(error)[:60], kind)


def summary(stations):
    if not stations:
        return "No stations found"
    best = min(stations, key=lambda s: s["price"])
    average = sum(s["price"] for s in stations) / len(stations)
    return "Cheapest (demo price): %s, %.0f won   |   Average: %.0f won   |   Stations: %d" % (
        best["name"], best["price"], average, len(stations))
