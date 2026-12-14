"""Phase 1: find small-town businesses with a phone number but no website (OpenStreetMap / Overpass).

Usage:
  python scripts/find_leads.py --state OH --min-pop 2000 --max-pop 25000
  python scripts/find_leads.py --state OH,PA,NC
"""
import argparse
import json
import math
import os
import re
import time

import requests

from common import CACHE_DIR, log, read_leads, slugify, write_leads

OVERPASS = ["https://overpass-api.de/api/interpreter",
            "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
            "https://overpass.private.coffee/api/interpreter"]
UA = {"User-Agent": "FrontPorchDigital-LeadFinder/1.0 (small business research)"}

# (osm key, regex of values, category label, value weight 1-4)
TYPES = [
    ("craft", "hvac", "HVAC", 4), ("shop", "hvac", "HVAC", 4),
    ("craft", "plumber", "Plumber", 4),
    ("craft", "electrician", "Electrician", 4),
    ("craft", "roofer", "Roofer", 4),
    ("amenity", "dentist", "Dentist", 4), ("healthcare", "dentist", "Dentist", 4),
    ("healthcare", "chiropractor", "Chiropractor", 4),
    ("office", "lawyer", "Law Office", 4),
    ("amenity", "veterinary", "Veterinarian", 3),
    ("craft", "gardener|landscaper", "Landscaper", 3),
    ("shop", "car_repair|tyres", "Auto Repair", 3),
    ("craft", "builder|carpenter|painter|stonemason|tiler", "Contractor", 3),
    ("office", "contractor", "Contractor", 3),
    ("shop", "funeral_directors", "Funeral Home", 3), ("amenity", "funeral_hall", "Funeral Home", 3),
    ("office", "accountant|tax_advisor", "Accounting Office", 3),
    ("shop", "hairdresser|beauty|barber", "Salon / Barber", 2),
    ("shop", "dry_cleaning|laundry", "Cleaners", 2), ("craft", "cleaning", "Cleaners", 2),
    ("leisure", "fitness_centre", "Gym", 2),
    ("amenity", "restaurant", "Restaurant", 2),
]

NO_SITE = '[!website][!"contact:website"][!url][!brand][!"brand:wikidata"]'


CHAINS = re.compile(r"tim hortons|canadian tire|shoppers drug|mr\.? ?lube|kal tire|ok tire|fountain tire|first choice haircutters|royal lepage|desjardins|a&w|boston pizza|pizza pizza|pizza hut|subway|dairy queen|mcdonald|edward jones|h ?& ?r block|jackson hewitt|liberty tax|state farm|allstate|farmers insurance|"
                    r"great clips|supercuts|sport clips|fantastic sams|cost cutters|smartstyle|regis|"
                    r"midas|meineke|jiffy lube|valvoline|firestone|goodyear|pep boys|monro|tire discounters|"
                    r"take 5|grease monkey|aspen dental|heartland dental|banfield|vca |petsmart|"
                    r"planet fitness|anytime fitness|snap fitness|curves|orangetheory|crunch|"
                    r"servpro|roto-rooter|mr\.? rooter|molly maid|merry maids|"
                    r"mcdonald|subway|wendy|burger king|taco bell|kfc|pizza hut|domino|little caesars|"
                    r"dairy queen|arby|sonic|hardee|bob evans|applebee|cracker barrel|dunkin|starbucks|"
                    r"tim horton|gold star chili|skyline chili|marco's|papa john|jimmy john|"
                    r"dollar general|walmart|cvs|walgreens|rite aid|autozone|advance auto|o'reilly|napa|"
                    r"\bjudge|\bcourt\b|clerk of|county |township|city of|village of|department",
                    re.I)


def overpass(query, cache_name, retries=4):
    path = os.path.join(CACHE_DIR, cache_name)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    for attempt in range(retries):
        url = OVERPASS[attempt % len(OVERPASS)]
        try:
            r = requests.post(url, data={"data": query}, headers=UA, timeout=200)
            if r.status_code == 200:
                data = r.json()
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(data, f)
                time.sleep(5)
                return data
            log(f"overpass {r.status_code} on {cache_name}, retrying")
        except requests.RequestException as e:
            log(f"overpass error on {cache_name}: {e}")
        time.sleep(20 * (attempt + 1))
    raise RuntimeError(f"Overpass failed for {cache_name}")


def to_int(v):
    try:
        return int(str(v).replace(",", "").split(";")[0].split(".")[0])
    except ValueError:
        return 0


def dist_km(a_lat, a_lon, b_lat, b_lon):
    p = math.pi / 180
    h = (math.sin((b_lat - a_lat) * p / 2) ** 2 +
         math.cos(a_lat * p) * math.cos(b_lat * p) * math.sin((b_lon - a_lon) * p / 2) ** 2)
    return 12742 * math.asin(math.sqrt(h))


def get_towns(state, country="US"):
    q = f"""[out:json][timeout:300];
area["ISO3166-2"="{country}-{state}"][admin_level=4]->.s;
node[place~"^(city|town|village|hamlet)$"][population](area.s);
out body;"""
    data = overpass(q, f"{state}_places.json" if country == "US" else f"{country}-{state}_places.json")
    towns = []
    for el in data.get("elements", []):
        t = el.get("tags", {})
        towns.append({"name": t.get("name", ""), "pop": to_int(t.get("population")),
                      "lat": el["lat"], "lon": el["lon"]})
    return towns


def get_businesses(state, towns, radius_km=5, batch=25, country="US"):
    keys = "|".join(sorted({k for k, _, _, _ in TYPES}))
    vals = "|".join(sorted({v for _, vs, _, _ in TYPES for v in vs.split("|")}))
    sel = f'[~"^({keys})$"~"^({vals})$"][~"^(phone|contact:phone)$"~"."]{NO_SITE}'
    towns = sorted(towns, key=lambda t: (round(t["lat"], 0), t["lon"]))
    elements = []
    for i in range(0, len(towns), batch):
        chunk = towns[i:i + batch]
        parts = []
        for t in chunk:
            dlat = radius_km / 111
            dlon = radius_km / (111 * math.cos(math.radians(t["lat"])))
            bbox = f"{t['lat']-dlat:.4f},{t['lon']-dlon:.4f},{t['lat']+dlat:.4f},{t['lon']+dlon:.4f}"
            parts.append(f"nwr{sel}({bbox});")
        q = f"[out:json][timeout:180];({''.join(parts)});out center tags;"
        try:
            data = overpass(q, (f"{state}" if country == "US" else f"{country}-{state}") + f"_biz_{i // batch:03d}.json")
        except RuntimeError as e:
            log(f"[{state}] batch {i // batch} skipped: {e}")
            continue
        elements.extend(data.get("elements", []))
        log(f"[{state}] batch {i // batch + 1}/{math.ceil(len(towns) / batch)}: {len(elements)} so far")
    seen, out = set(), []
    for el in elements:
        k = (el["type"], el["id"])
        if k not in seen:
            seen.add(k)
            out.append(el)
    return out


def classify(tags):
    for key, vals, label, weight in TYPES:
        if tags.get(key) and tags[key] in vals.split("|"):
            return label, weight
    return None, 0


def score(weight, tags, town_pop):
    s = weight                                      # income potential (max 4)
    s += 1 if tags.get("contact:facebook") or tags.get("facebook") else 2   # no web presence (max 2)
    complete = sum(bool(tags.get(k)) for k in ("addr:street", "opening_hours", "addr:housenumber"))
    s += 1 if complete >= 2 else 0                  # established listing
    s += 2 if 4000 <= town_pop <= 15000 else 1      # town size sweet spot
    return min(s, 9)                                # +1 reserved for verified reviews in Phase 2


def find(state, min_pop, max_pop, country="US"):
    log(f"[{state}] fetching towns")
    all_towns = get_towns(state, country)
    towns = [t for t in all_towns if min_pop <= t["pop"] <= max_pop]
    big = [t for t in all_towns if t["pop"] > max_pop]
    big_names = {t["name"].lower() for t in big}
    log(f"[{state}] {len(towns)} towns in range ({min_pop}-{max_pop}), {len(big)} larger")
    biz = get_businesses(state, towns, country=country)
    log(f"[{state}] {len(biz)} businesses with phone and no website")
    out = []
    for el in biz:
        tags = el.get("tags", {})
        name = tags.get("name")
        if not name:
            continue
        cat, weight = classify(tags)
        if not cat:
            continue
        lat = el.get("lat") or el.get("center", {}).get("lat")
        lon = el.get("lon") or el.get("center", {}).get("lon")
        if lat is None:
            continue
        if CHAINS.search(name):
            continue
        st = tags.get("addr:state") or tags.get("addr:province") or ""
        if len(st) == 2 and st.upper() != state:
            continue
        near = min(towns, key=lambda t: dist_km(lat, lon, t["lat"], t["lon"]), default=None)
        if not near or dist_km(lat, lon, near["lat"], near["lon"]) > 6:
            continue
        d_near = dist_km(lat, lon, near["lat"], near["lon"])
        # skip suburbs: a bigger place is closer, within 8 km of one, or within 15 km of a 50k+ city
        if any(dist_km(lat, lon, b["lat"], b["lon"]) < max(d_near, 8)
               or (b["pop"] >= 50000 and dist_km(lat, lon, b["lat"], b["lon"]) < 15) for b in big):
            continue
        city = tags.get("addr:city", "")
        if city and city.lower() in big_names:
            continue
        town = city or near["name"]
        addr = " ".join(x for x in (tags.get("addr:housenumber"), tags.get("addr:street")) if x)
        full_addr = ", ".join(x for x in (addr, town, f"{state} {tags.get('addr:postcode', '')}".strip()) if x)
        q = f"{name} {full_addr}".replace(" ", "+")
        out.append({
            "id": f"{el['type']}/{el['id']}",
            "name": name, "category": cat, "town": town, "state": state,
            "address": full_addr,
            "phone": tags.get("phone") or tags.get("contact:phone", ""),
            "email": tags.get("email") or tags.get("contact:email", ""),
            "facebook": tags.get("contact:facebook") or tags.get("facebook", ""),
            "maps_url": f"https://www.google.com/maps/search/?api=1&query={q}",
            "hours": tags.get("opening_hours", ""),
            "services": "",
            "score": score(weight, tags, near["pop"]),
            "status": "candidate", "demo_url": "", "notes": "",
            "town_pop": near["pop"], "lat": lat, "lon": lon,
        })
    log(f"[{state}] {len(out)} small-town candidates")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", required=True, help="2-letter state/province code(s), comma separated")
    ap.add_argument("--country", default="US", help="ISO country code, e.g. US or CA")
    ap.add_argument("--min-pop", type=int, default=2000)
    ap.add_argument("--max-pop", type=int, default=25000)
    a = ap.parse_args()

    existing = {r["id"]: r for r in read_leads()}
    slugs = {r["slug"] for r in existing.values()}
    added = 0
    for state in [s.strip().upper() for s in a.state.split(",") if s.strip()]:
        try:
            cands = find(state, a.min_pop, a.max_pop, a.country.upper())
        except RuntimeError as e:
            log(f"[{state}] skipped: {e}")
            continue
        found = {c["id"] for c in cands}
        # drop unworked candidates that no longer pass the filters
        for lid in [k for k, r in existing.items()
                    if r["state"] == state and r["status"] == "candidate" and k not in found]:
            del existing[lid]
        for c in cands:
            if c["id"] in existing:
                continue
            base = slugify(f"{c['name']} {c['town']}")
            slug, n = base, 2
            while slug in slugs:
                slug, n = f"{base}-{n}", n + 1
            c["slug"] = slug
            slugs.add(slug)
            existing[c["id"]] = c
            added += 1
        write_leads(list(existing.values()))
    log(f"done: {added} new candidates, {len(existing)} total in leads.csv")


if __name__ == "__main__":
    main()
