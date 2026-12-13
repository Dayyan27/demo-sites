"""Phase 5: publish docs/ to GitHub Pages and confirm demo URLs return HTTP 200.

  python scripts/publish.py
"""
import os
import subprocess
import time

import requests

from common import BUSINESS_NAME, DOCS_DIR, ROOT, TEMPLATES_DIR, log, read_leads, write_leads
from jinja2 import Environment, FileSystemLoader, select_autoescape


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def main():
    env = Environment(loader=FileSystemLoader(TEMPLATES_DIR), autoescape=select_autoescape(["html", "j2"]))
    with open(os.path.join(DOCS_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(env.get_template("portfolio.html.j2").render(agency=BUSINESS_NAME))
    open(os.path.join(DOCS_DIR, ".nojekyll"), "w").close()

    git("add", "docs")
    c = git("commit", "-m", "Publish demo sites\n\nCo-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>")
    log("git commit: " + (c.stdout.strip().splitlines() or ["nothing to commit"])[0])
    p = git("push", "-q")
    if p.returncode:
        log("git push failed: " + p.stderr.strip())
        return
    log("pushed to GitHub")

    rows = read_leads()
    pending = [r for r in rows if r["demo_url"] and r["status"] in ("demo_built", "published")]
    deadline = time.time() + 300
    while pending and time.time() < deadline:
        time.sleep(20)
        still = []
        for r in pending:
            try:
                code = requests.get(r["demo_url"], timeout=20).status_code
            except requests.RequestException:
                code = 0
            if code == 200:
                r["status"] = "published"
            else:
                still.append(r)
        pending = still
    for r in pending:
        log(f"NOT LIVE YET: {r['demo_url']}")
    write_leads(rows)

    live = [r for r in rows if r["status"] == "published"]
    print(f"\n{'Business':38} {'Town':22} {'Phone':16} Demo")
    for r in live:
        print(f"{r['name'][:37]:38} {(r['town'] + ', ' + r['state'])[:21]:22} {r['phone'][:15]:16} {r['demo_url']}")
    log(f"{len(live)} demos live, {len(pending)} pending")


if __name__ == "__main__":
    main()
