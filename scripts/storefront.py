"""Storefront previews for newly opened businesses and people asking for a website (cafes, salons, shops...).

    python scripts/storefront.py merge     # leads/cache/new_biz/*.json -> leads.csv (+ meta.json for extra fields)
    python scripts/storefront.py build     # write docs/<slug>/index.html for every unsent storefront lead, set demo_url
    python scripts/storefront.py email <slug>   # print the email that would be sent

The page has no stock photos (a new cafe should not be shown someone else's food); a panel invites their own photos.
"""
import glob
import html
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(__file__))
from build_sites import country_of, short_name
from common import (BUSINESS_NAME, CACHE_DIR, DOCS_DIR, MAILING_ADDRESS, OWNER_NAME, PAGES_BASE, ROOT, log,
                    read_leads, slugify, write_leads)

STOREFRONT = ("restaurant", "cafe", "bakery", "salon", "barber", "beauty", "fitness", "retail", "pets", "auto", "other")
NEW_DIR = os.path.join(CACHE_DIR, "new_biz")
META = os.path.join(NEW_DIR, "meta.json")
ASSETS = os.path.join(DOCS_DIR, "_shared", "storefront")
REVIEW = os.path.join(ROOT, "review", "hallmark-plumber")

HUE = {"restaurant": 32, "cafe": 55, "bakery": 70, "salon": 350, "barber": 250, "beauty": 330, "fitness": 150,
       "retail": 285, "pets": 165, "auto": 230, "other": 188}
NOUN = {"restaurant": "restaurant", "cafe": "cafe", "bakery": "bakery", "salon": "salon", "barber": "barbershop",
        "beauty": "studio", "fitness": "gym", "retail": "shop", "pets": "shop", "auto": "shop", "other": "business"}
OFFER_HEAD = {"restaurant": "On the menu.", "cafe": "On the menu.", "bakery": "Fresh from the oven.",
              "salon": "What we do.", "barber": "What we do.", "beauty": "What we do.", "fitness": "Ways to train.",
              "retail": "On the shelves.", "pets": "What we offer.", "auto": "What we fix.", "other": "What we offer."}


def load_meta():
    return json.load(open(META, encoding="utf-8")) if os.path.exists(META) else {}


def is_storefront(r):
    """Only leads merged by this script (present in meta.json), never older directory leads with similar categories."""
    global _META
    if _META is None:
        _META = load_meta()
    return r["category"].lower() in STOREFRONT and r["slug"] in _META


_META = None


def digits(p):
    return re.sub(r"\D", "", p or "")[-10:]


def fmt_phone(p):
    d = digits(p)
    return (f"{d[:3]}-{d[3:6]}-{d[6:]}", f"+1{d}") if len(d) == 10 else (p or "", "")


def merge():
    rows = read_leads()
    cols = list(rows[0].keys())
    meta = load_meta()
    phones = {digits(r["phone"]) for r in rows if digits(r["phone"])}
    emails = {r["email"].lower() for r in rows if r["email"]}
    slugs = {r["slug"] for r in rows}
    added = 0
    files = glob.glob(os.path.join(NEW_DIR, "*_new_*.json")) + glob.glob(os.path.join(NEW_DIR, "asking_*.json"))
    for f in sorted(files):
        for b in json.load(open(f, encoding="utf-8-sig")):
            email = (b.get("email") or "").strip()
            if not email or "@" not in email:
                print("skip no email:", b["name"]); continue
            if (digits(b.get("phone")) and digits(b.get("phone")) in phones) or email.lower() in emails:
                print("skip dup:", b["name"]); continue
            slug = slugify(f"{b['name']} {b['town']}")
            if slug in slugs:
                print("skip slug dup:", slug); continue
            cat = b.get("category", "other").lower()
            if cat not in STOREFRONT:
                cat = "other"
            kind = "asking" if b.get("asked_for") else "new"
            r = {c: "" for c in cols}
            r.update(id=f"manual/{slug}", slug=slug, name=b["name"], category=cat, town=b["town"], state=b["state"],
                     address=b.get("address", ""), phone=b.get("phone", ""), email=email,
                     facebook=b.get("facebook", ""), hours=b.get("hours", ""), score="70", status="verified",
                     notes=f"[{kind}-biz] source: {b.get('email_source') or b.get('post_url', '')}; {b.get('evidence', '')}")
            rows.append(r); added += 1
            meta[slug] = {k: b.get(k, "") for k in ("opened", "offerings", "about", "asked_for", "post_url", "hours")}
            meta[slug]["kind"] = kind
            phones.add(digits(b.get("phone"))); emails.add(email.lower()); slugs.add(slug)
    write_leads(rows)
    json.dump(meta, open(META, "w", encoding="utf-8"), indent=1)
    print("added", added)


def page(r, m):
    e = html.escape
    cat = r["category"]
    short = short_name(r["name"])
    phone, tel = fmt_phone(r["phone"])
    hue = HUE.get(cat, 188)
    place = f"{r['town']}, {r['state']}"
    h1 = f"Now open in {e(r['town'])}." if m.get("kind") == "new" else f"{e(short)}, {e(r['town'])}."
    about = e(m.get("about") or f"{r['name']} is a local {NOUN.get(cat, 'business')} in {place}.")
    offers = [o for o in (m.get("offerings") or []) if o][:6]
    actions = []
    if tel:
        actions.append(f'<a class="btn btn--primary" href="tel:{tel}">Call {e(phone)}</a>')
    actions.append(f'<a class="btn" href="mailto:{e(r["email"])}">Email us</a>')
    if r.get("facebook"):
        actions.append(f'<a class="btn" href="{e(r["facebook"])}" rel="noopener">Facebook</a>')
    offer_html = ""
    if offers:
        lis = "\n".join(f"        <li><b>{e(o[:1].upper() + o[1:])}</b></li>" for o in offers)
        offer_html = f"""
  <section class="fix" id="offer">
    <div class="container fix__grid">
      <div class="fix__head"><h2>{OFFER_HEAD.get(cat, "What we offer.")}</h2><p>Stop in or call to ask what's on today.</p></div>
      <ul class="ruled list list--plain">
{lis}
      </ul>
    </div>
  </section>"""
    vis = []
    if tel:
        vis.append(f'<div><dt>Phone</dt><dd><a href="tel:{tel}">{e(phone)}</a></dd></div>')
    vis.append(f'<div><dt>Email</dt><dd><a href="mailto:{e(r["email"])}">{e(r["email"])}</a></dd></div>')
    addr = ", ".join(x for x in (r.get("address", ""), place) if x)
    vis.append(f"<div><dt>Find us</dt><dd>{e(addr)}</dd></div>")
    hours = m.get("hours") or r.get("hours")
    if hours:
        vis.append(f"<div><dt>Hours</dt><dd>{e(hours)}</dd></div>")
    nav_offer = '<a href="#offer">' + ("Menu" if cat in ("restaurant", "cafe", "bakery") else "What we offer") + "</a>" if offers else ""
    call_btn = f'<a class="btn btn--primary btn--sm" href="tel:{tel}">Call</a>' if tel else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{e(r['name'])}, {e(place)}</title>
<meta name="description" content="{about}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Epilogue:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../_shared/storefront/style.css">
<style>:root {{ --color-accent: oklch(52% 0.12 {hue}); --color-focus: oklch(52% 0.12 {hue}); --color-accent-soft: oklch(93% 0.045 {hue}); --color-accent-soft-ink: oklch(30% 0.06 {hue}); }}</style>
</head>
<body>
<header class="mast">
  <div class="container mast__row">
    <a class="mast__name" href="#top">{e(short)}</a>
    <nav class="mast__nav" aria-label="Main">{nav_offer}<a href="#visit">Find us</a>{call_btn}</nav>
  </div>
</header>
<main id="top">
  <section class="hero">
    <div class="container hero__grid">
      <div class="hero__text">
        <p class="kicker">{e(r['name'])}</p>
        <h1>{h1}</h1>
        <p class="lead">{about}</p>
        <div class="actions">{''.join(actions)}</div>
      </div>
      <div class="hero__photo slot"><span>Your photos go here</span><small>Send a few pictures of the place and they replace this panel.</small></div>
    </div>
  </section>{offer_html}
  <section class="visit" id="visit">
    <div class="container visit__grid">
      <h2>Come see us.</h2>
      <dl class="ruled visit__list">
        {''.join(vis)}
      </dl>
    </div>
  </section>
</main>
<footer class="foot">
  <div class="container foot__grid">
    <div><p class="foot__name">{e(r['name'])}</p><p class="foot__small">{e(place)}</p></div>
    <p class="foot__small foot__credit">Free preview made by {BUSINESS_NAME}. Details from public listings; the owner can change anything.</p>
  </div>
</footer>
</body>
</html>
"""


EXTRA_CSS = """
/* storefront additions */
.kicker { font-weight: 600; color: var(--color-accent); }
.slot { aspect-ratio: 4 / 3; border-radius: var(--radius-card); background: var(--color-accent-soft); color: var(--color-accent-soft-ink);
  display: grid; place-content: center; text-align: center; gap: var(--space-xs); padding: var(--space-xl); }
.slot span { font-size: var(--text-display-s); font-weight: 700; letter-spacing: var(--tracking-display); line-height: 1; }
.slot small { font-size: var(--text-sm); max-width: 30ch; margin-inline: auto; }
.list--plain li { grid-template-columns: minmax(0, 1fr); }
.visit { padding-top: var(--section-gap-s); }
"""


def build_assets():
    os.makedirs(ASSETS, exist_ok=True)
    for f in ("tokens.css", "base.css"):
        shutil.copy(os.path.join(REVIEW, f), ASSETS)
    css = open(os.path.join(REVIEW, "style.css"), encoding="utf-8").read()
    open(os.path.join(ASSETS, "style.css"), "w", encoding="utf-8").write(css + EXTRA_CSS)


def build():
    build_assets()
    rows, meta = read_leads(), load_meta()
    n = 0
    for r in rows:
        if is_storefront(r) and r["email"].strip() and r["status"] in ("verified", "demo_built") and r["slug"] in meta:
            out = os.path.join(DOCS_DIR, r["slug"])
            os.makedirs(out, exist_ok=True)
            open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(page(r, meta[r["slug"]]))
            r["demo_url"] = f"{PAGES_BASE}/{r['slug']}/"
            log(f"storefront preview built: {r['demo_url']}")
            n += 1
    write_leads(rows)
    print("built", n)


def email_text(r, m=None):
    """(subject, body) for a storefront lead."""
    m = m if m is not None else load_meta().get(r["slug"], {})
    short = short_name(r["name"])
    tld = ".ca" if country_of(r) == "CA" else ".com"
    url = r.get("demo_url", "")
    if m.get("kind") == "asking":
        subject = f"Your website post - I made {short} a free preview"
        opener = (f"I saw your post about needing a website for {r['name']} in {r['town']}, so rather than just "
                  f"send a quote, I put together a free preview of what it could look like:")
    else:
        subject = f"Congrats on opening {short} - a free website preview"
        opened = (m.get("opened") or "").strip().rstrip(".")
        for n in {r["name"], short}:
            opened = re.sub(rf"^(opened|is opening|are opening)\s+{re.escape(n)},?\s*", r"\1 ", opened, flags=re.I)
        seen = f"I saw that {short} {opened}" if opened else f"I saw that {short} recently opened in {r['town']}"
        opener = (f"{seen}. Congratulations! I noticed you don't have a website yet, so I put together a free "
                  f"preview of what yours could look like:")
    body = f"""Hi there,

My name is {OWNER_NAME} with {BUSINESS_NAME}. I help small-town businesses get online.

{opener}

{url}

It works on phones, and customers can tap to call or email you straight from the page. If you like it, I can add your own photos, menu or price list and hours, and put it live on your own {tld} address.

No cost to look and no obligation. Just reply if you'd like to talk or want any changes.

Thanks,
{OWNER_NAME}
{BUSINESS_NAME}
{MAILING_ADDRESS}

If you'd rather not hear from me again, just reply "no thanks" and I'll take the preview down and won't email again."""
    return subject, body


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "merge":
        merge()
    elif cmd == "build":
        build()
    elif cmd == "email":
        r = next(x for x in read_leads() if x["slug"] == sys.argv[2])
        print("\n\n".join(email_text(r)))
    else:
        print(__doc__)
