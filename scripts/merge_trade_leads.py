"""Merge agent-found trade leads (leads/cache/email_trades/*.json) into leads.csv, deduping on phone and email."""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import read_leads, write_leads, slugify

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = read_leads()
cols = list(rows[0].keys())
digits = lambda p: re.sub(r"\D", "", p or "")[-10:]
phones = {digits(r["phone"]) for r in rows if digits(r["phone"])}
emails = {r["email"].lower() for r in rows if r["email"]}
slugs = {r["slug"] for r in rows}
added = 0
for f in sorted(glob.glob(os.path.join(ROOT, "leads", "cache", "email_trades", "*.json"))):
    for b in json.load(open(f, encoding="utf-8-sig")):
        if digits(b["phone"]) in phones or b["email"].lower() in emails:
            print("skip dup:", b["name"]); continue
        slug = slugify(f"{b['name']} {b['town']}")
        if slug in slugs:
            print("skip slug dup:", slug); continue
        r = {c: "" for c in cols}
        r.update(id=f"manual/{slug}", slug=slug, name=b["name"], category=b["category"], town=b["town"], state=b["state"],
                 address=b.get("address", ""), phone=b["phone"], email=b["email"], facebook=b.get("facebook", ""),
                 score="70", status="verified",
                 notes=f"[email-ok] email source: {b['email_source']}; {b.get('evidence', '')}")
        rows.append(r); added += 1
        phones.add(digits(b["phone"])); emails.add(b["email"].lower()); slugs.add(slug)
write_leads(rows)
print("added", added)
