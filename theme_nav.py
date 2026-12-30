"""Theme: what the Navigation page asks the server for, besides Mate's own routes.

places(q) finds up to five candidates for what was typed, the ones near the car first; mine() lists the places
already known: the ones with their own price, then the ones visited most.
"""
import math
import re
import unicodedata
import urllib.parse

import db_reader
import geocode

_NOISE = {"a", "al", "avenida", "avda", "calle", "camino", "carretera", "corso", "d", "de", "del", "dell", "della", "di", "e", "el",
          "en", "la", "las", "los", "paseo", "piazza", "plaza", "road", "rue", "street", "the", "via", "viale", "y"}


def _words(text):
    plain = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode().lower()
    return {w for w in re.findall(r"[a-z]+", plain) if w not in _NOISE}


def _metres(a, b):
    x = math.radians(b[1] - a[1]) * math.cos(math.radians((a[0] + b[0]) / 2))
    return 6371000 * math.hypot(math.radians(b[0] - a[0]), x)


def _car():
    status = db_reader.get_latest_status() or {}
    lat, lon = status.get("latitude"), status.get("longitude")
    return (lat, lon) if lat and lon else None


def _candidate(feature, asked, home):
    p = feature["properties"]
    lon, lat = feature["geometry"]["coordinates"][:2]
    name, town = p.get("name") or "", p.get("city") or p.get("town") or p.get("village") or ""
    street = " ".join(x for x in (p.get("street"), p.get("housenumber")) if x)
    # someone who typed a street gets the street, not each of the shops at that number
    if name and p.get("street") and _words(p["street"]) & asked and not (_words(name) - _words(p["street"]) - _words(town)) & asked:
        name = ""
    title = name or street or town
    if not title:
        return None
    area = p.get("county") or p.get("state") or ""
    if town and town.lower() in area.lower():      # "Madrid, Comunidad de Madrid"
        area = ""
    if not town:
        area = ", ".join(dict.fromkeys(x for x in (p.get("county"), p.get("state")) if x and x != title))
    line = [street if name else "", " ".join(x for x in (p.get("postcode"), town) if x and x != title) if town else "", area]
    if p.get("countrycode") != home or not (town or area):
        line.append(p.get("country") or "")
    return {"name": title, "address": ", ".join(x for x in line if x), "lat": lat, "lon": lon}


def _split(label):
    """A keyed provider answers with one text: its first part is the title, a number on its own joined to its street."""
    parts = [x.strip() for x in label.split(",") if x.strip()]
    if len(parts) > 1 and re.fullmatch(r"\d+\s?[a-zA-Z]?", parts[0]):
        parts[:2] = [f"{parts[1]} {parts[0]}"]
    elif len(parts) > 1 and re.fullmatch(r"\d+\s?[a-zA-Z]?", parts[1]):
        parts[:2] = [f"{parts[0]} {parts[1]}"]
    return parts[0] if parts else label, ", ".join(parts[1:])


def places(q):
    """Up to five candidates; [] when nothing matches. A network failure is raised."""
    q = " ".join((q or "").split())[:120]
    if not q:
        return []
    provider, key = db_reader.get_setting("geocoder_provider", ""), db_reader.get_secret("geocoder_key", "") or None
    if provider and key:
        found = geocode.geocode(q, "", provider, key)
        if not found:
            return []
        name, address = _split(found["label"])
        return [{"name": name, "address": address, "lat": found["lat"], "lon": found["lon"]}]
    ask, car = {"q": q, "limit": 15}, _car()
    if car:                                          # about a kilometre: enough to put the near ones first
        ask.update(lat=round(car[0], 2), lon=round(car[1], 2))
    features = geocode._get("https://photon.komoot.io/api/?" + urllib.parse.urlencode(ask)).get("features", [])
    home = features[0]["properties"].get("countrycode") if features else None    # the country is said of those in another one
    asked, seen, out = _words(q), set(), []
    for f in features:
        one = _candidate(f, asked, home)
        if not one or (one["name"], one["address"]) in seen:
            continue
        seen.add((one["name"], one["address"]))
        out.append(one)
    return out[:5]


def mine(limit=4):
    """Places known by name, without the one the car is at now and without the same one twice."""
    car, out = _car(), []
    try:
        known = [(p["name"], p["latitude"], p["longitude"]) for p in db_reader.charging_places_context()["charging_places"]]
        known += [(p.get("name"), p["latitude"], p["longitude"]) for p in db_reader.get_frequent_places()]
    except Exception:  # noqa: BLE001 — a shortcut: without it the page still searches
        return out
    for label, lat, lon in known:
        if not label or lat is None or lon is None or (car and _metres(car, (lat, lon)) < 150):
            continue
        if any(_metres((o["lat"], o["lon"]), (lat, lon)) < 150 for o in out):
            continue
        name, address = _split(label)
        out.append({"name": name, "address": address, "lat": lat, "lon": lon})
    return out[:limit]
