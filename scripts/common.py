import csv
import datetime
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEADS_DIR = os.path.join(ROOT, "leads")
CACHE_DIR = os.path.join(LEADS_DIR, "cache")
CLIENTS_DIR = os.path.join(ROOT, "clients")
DOCS_DIR = os.path.join(ROOT, "docs")
DRAFTS_DIR = os.path.join(ROOT, "drafts")  # private demos, never published
TEMPLATES_DIR = os.path.join(ROOT, "templates")
LEADS_CSV = os.path.join(LEADS_DIR, "leads.csv")
LOG_FILE = os.path.join(LEADS_DIR, "run.log")

BUSINESS_NAME = "Front Porch Digital"
OWNER_NAME = "Dayyan Saleem"
# Trades handled by the premium template (plumber-site/src/niches.js); leads.csv category values.
TRADES = ("plumber", "electrician", "hvac", "roofer", "landscaper")
# Physical mailing address required in every cold email (CAN-SPAM / CASL). A PO box or virtual mailbox is fine.
MAILING_ADDRESS = "House 83A, Street No 3, Green Avenue Housing Society, DHA Phase 8, Lahore 54000, Pakistan"
GITHUB_USER = "Dayyan27"
REPO = "demo-sites"
PAGES_BASE = f"https://{GITHUB_USER.lower()}.github.io/{REPO}"

COLUMNS = ["id", "slug", "name", "category", "town", "state", "address", "phone", "email",
           "facebook", "maps_url", "hours", "services", "score", "status", "demo_url", "notes",
           "town_pop", "lat", "lon"]

for d in (LEADS_DIR, CACHE_DIR, CLIENTS_DIR, DOCS_DIR, DRAFTS_DIR):
    os.makedirs(d, exist_ok=True)


def log(msg):
    line = f"{datetime.datetime.now().isoformat(timespec='seconds')} {msg}"
    print(line, flush=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def slugify(text):
    text = text.lower().replace("&", " and ").replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")[:60]


def read_leads():
    if not os.path.exists(LEADS_CSV):
        return []
    with open(LEADS_CSV, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_leads(rows):
    rows = sorted(rows, key=lambda r: (-float(r.get("score") or 0), r.get("name", "")))
    tmp = LEADS_CSV + ".tmp"
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in COLUMNS})
    os.replace(tmp, LEADS_CSV)
