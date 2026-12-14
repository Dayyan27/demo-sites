"""Publish personalized plumber previews (from drafts/) to docs/ for GitHub Pages and set demo_url in leads.csv.

    python scripts/host_previews.py slug-a slug-b ...
    python scripts/host_previews.py --unsent      # every plumber with an email who hasn't been emailed yet

All hosted previews share one copy of the photos in docs/_shared/ and are marked noindex (not shown in search).
"""
import argparse
import os
import shutil

from common import DOCS_DIR, DRAFTS_DIR, PAGES_BASE, log, read_leads, write_leads

SHARED = os.path.join(DOCS_DIR, "_shared")


def host(slug):
    src = os.path.join(DRAFTS_DIR, slug)
    if not os.path.isfile(os.path.join(src, "index.html")):
        raise SystemExit(f"no preview for {slug}; run plumber_drafts.py first")
    if not os.path.isdir(os.path.join(SHARED, "images")):
        shutil.copytree(os.path.join(src, "images"), os.path.join(SHARED, "images"))
        shutil.copy(os.path.join(src, "favicon.svg"), SHARED)
    html = open(os.path.join(src, "index.html"), encoding="utf-8").read()
    html = html.replace("./images/", "../_shared/images/").replace("./favicon.svg", "../_shared/favicon.svg")
    html = html.replace("<head>", '<head>\n    <meta name="robots" content="noindex, nofollow">', 1)
    out = os.path.join(DOCS_DIR, slug)
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    shutil.copy(os.path.join(src, "config.js"), out)
    return f"{PAGES_BASE}/{slug}/"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slugs", nargs="*")
    ap.add_argument("--unsent", action="store_true")
    a = ap.parse_args()
    rows = read_leads()
    want = set(a.slugs)
    for r in rows:
        unsent = (r["category"].lower() == "plumber" and r["email"].strip()
                  and r["status"] in ("verified", "demo_built"))
        if r["slug"] in want or (a.unsent and unsent):
            r["demo_url"] = host(r["slug"])
            log(f"preview hosted: {r['demo_url']}")
            print(r["demo_url"])
    write_leads(rows)


if __name__ == "__main__":
    main()
