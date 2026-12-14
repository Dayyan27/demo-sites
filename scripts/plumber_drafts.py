"""Build a private, personalized copy of the premium trade site (plumber-site/) for each trade lead
(plumber, electrician, hvac, roofer, landscaper; the trade picks the copy and photos via `niche`).

Output: drafts/<slug>/ (opens straight from disk, no server needed) and drafts/_template/ (AquaFlow demo).
Then regenerates clients/index.html for all trade leads.

    python scripts/plumber_drafts.py            # all non-rejected trade leads with a public email
    python scripts/plumber_drafts.py --all      # every non-rejected trade lead
"""
import argparse
import json
import os
import re
import shutil

from jinja2 import Environment, FileSystemLoader, select_autoescape

from build_sites import build_client_index, lead_context, outreach
from common import TRADES, BUSINESS_NAME, CLIENTS_DIR, DRAFTS_DIR, ROOT, TEMPLATES_DIR, log, read_leads, write_leads

DIST = os.path.join(ROOT, "plumber-site", "dist")
CA = {"AB", "BC", "MB", "NB", "NL", "NS", "NT", "NU", "ON", "PE", "QC", "SK", "YT"}
DAYS = {"Mo": "Mon", "Tu": "Tue", "We": "Wed", "Th": "Thu", "Fr": "Fri", "Sa": "Sat", "Su": "Sun"}


def single_file_html():
    """Inline the bundled JS/CSS so the page works from file:// (module scripts are blocked there)."""
    html = open(os.path.join(DIST, "index.html"), encoding="utf-8").read()

    def js(m):
        code = open(os.path.join(DIST, m.group(1)), encoding="utf-8").read().replace("</script", "<\\/script")
        return f'<script type="module">{code}</script>'

    def css(m):
        return "<style>" + open(os.path.join(DIST, m.group(1)), encoding="utf-8").read() + "</style>"

    html = re.sub(r'<script type="module" crossorigin src="\./([^"]+)"></script>', js, html)
    html = re.sub(r'<link rel="stylesheet" crossorigin href="\./([^"]+)">', css, html)
    if "assets/" in html:
        raise SystemExit("could not inline dist assets; run `npm run build` in plumber-site first")
    return html


def fmt_phone(p):
    d = re.sub(r"\D", "", p or "")
    d = d[1:] if len(d) == 11 and d.startswith("1") else d
    return f"({d[:3]}) {d[3:6]}-{d[6:]}" if len(d) == 10 else (p or "")


def fmt_time(t):
    h, m = map(int, t.split(":"))
    return f"{(h % 12) or 12}:{m:02d} {'AM' if h < 12 else 'PM'}"


def parse_hours(s):
    """OSM opening_hours like 'Mo-Fr 09:00-17:00; Sa 09:00-12:00' -> [[days, times], ...]."""
    out = []
    for part in filter(None, (x.strip() for x in (s or "").split(";"))):
        m = re.fullmatch(r"([A-Z][a-z](?:[-,][A-Z][a-z])*)\s+(\d{1,2}:\d{2})-(\d{1,2}:\d{2})", part)
        if not m:
            return []
        days = re.sub(r"[A-Z][a-z]", lambda d: DAYS.get(d.group(0), d.group(0)), m.group(1)).replace("-", " - ")
        out.append([days, f"{fmt_time(m.group(2))} - {fmt_time(m.group(3))}"])
    return out


def config_for(r):
    m = re.match(r"^(.+?)\s+((?:Plumbing|Electric|Electrical|Heating|HVAC|Air|Mechanical|Roofing|Landscaping|Lawn|Exteriors)\b.*)$", r["name"].strip())
    if m and re.search(r"(\band|&)$", m.group(1)):
        m = None
    name, tagline = (m.group(1), m.group(2)) if m else (r["name"].strip(), "")
    return {
        "niche": r["category"].lower(),
        "name": name,
        "tagline": tagline,
        "phone": fmt_phone(r["phone"]),
        "email": r["email"],
        "city": r["town"],
        "region": r["state"],
        "country": "CA" if r["state"] in CA else "US",
        "address": r["address"],
        "serviceAreas": [r["town"]],
        "hours": parse_hours(r["hours"]) or [["Hours", "Call for current hours"]],
        "emergencyLine": "Call or message today",
        "stats": [],  # never invent years/job counts for a real business
        "facebook": r["facebook"],
        "instagram": "",
        "google": "",
        "credit": f"Demo design preview by {BUSINESS_NAME}",
    }


def write_site(out_dir, html, cfg):
    shutil.rmtree(out_dir, ignore_errors=True)
    shutil.copytree(os.path.join(DIST, "images"), os.path.join(out_dir, "images"))
    shutil.copy(os.path.join(DIST, "favicon.svg"), out_dir)
    if cfg is None:
        shutil.copy(os.path.join(DIST, "config.js"), out_dir)
    else:
        with open(os.path.join(out_dir, "config.js"), "w", encoding="utf-8") as f:
            f.write("// Edit to change business details; no rebuild needed.\nwindow.SITE_CONFIG = "
                    + json.dumps(cfg, indent=2, ensure_ascii=False) + ";\n")
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="include trade leads without a public email")
    a = ap.parse_args()

    html = single_file_html()
    write_site(os.path.join(DRAFTS_DIR, "_template"), html, None)
    rows = read_leads()
    plumbers = [r for r in rows if r["category"].lower() in TRADES and r["slug"]
                and r["status"] != "rejected" and (a.all or r["email"].strip())]
    for r in plumbers:
        write_site(os.path.join(DRAFTS_DIR, r["slug"]), html, config_for(r))
        if r["status"] in ("verified", "candidate"):
            r["status"] = "demo_built"
        log(f"preview built: {r['slug']}")
    write_leads(rows)

    env = Environment(loader=FileSystemLoader(TEMPLATES_DIR), autoescape=select_autoescape(["html", "j2"]))
    card_t = env.get_template("client.html.j2")
    for r in plumbers:
        b = lead_context(r)["b"]
        email, messenger, followup, script = outreach(r, r["demo_url"] or "[demo link - not hosted yet]", b["phone_fmt"])
        local = os.path.join(DRAFTS_DIR, r["slug"], "index.html")
        with open(os.path.join(CLIENTS_DIR, f"{r['slug']}.html"), "w", encoding="utf-8") as f:
            f.write(card_t.render(r=r, b=b, demo_url=r["demo_url"], style=f"Premium {r['category'].lower()} template",
                                  local_file="file:///" + local.replace("\\", "/").replace(" ", "%20"),
                                  email=email, messenger=messenger, followup=followup, script=script,
                                  ca=r["state"] in CA, agency=BUSINESS_NAME))
    build_client_index(env, plumbers)
    print(f"built {len(plumbers)} trade previews + drafts/_template; updated clients/index.html")


if __name__ == "__main__":
    main()
