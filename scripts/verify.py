"""Phase 2: verify and enrich leads.

Verification is done by web-searching "<name> <town> <state>" for each candidate (by the agent or by hand),
then recording the result in a JSON file and applying it here.

  python scripts/verify.py --list 25                 # show top unverified candidates
  python scripts/verify.py --apply leads/verify.json # apply results

verify.json format:
  {"node/123": {"keep": true, "facebook": "...", "email": "...", "hours": "...", "services": "...",
                "reviews": 37, "rating": 4.8, "notes": "..."},
   "way/456":  {"keep": false, "notes": "has website example.com"}}
"""
import argparse
import json

from common import log, read_leads, write_leads


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", type=int)
    ap.add_argument("--state")
    ap.add_argument("--per-town", type=int, default=2, help="max candidates listed per town")
    ap.add_argument("--apply")
    a = ap.parse_args()
    rows = read_leads()

    if a.list:
        per, shown = {}, 0
        for r in rows:
            if r["status"] != "candidate" or (a.state and r["state"] != a.state.upper()):
                continue
            k = (r["town"], r["state"])
            if per.get(k, 0) >= a.per_town:
                continue
            per[k] = per.get(k, 0) + 1
            print(f"{r['id']}\t{r['score']}\t{r['name']}\t{r['category']}\t{r['town']}, {r['state']}\t{r['phone']}\t{r['facebook']}")
            shown += 1
            if shown >= a.list:
                break

    if a.apply:
        with open(a.apply, encoding="utf-8-sig") as f:
            res = json.load(f)
        by_id = {r["id"]: r for r in rows}
        kept = dropped = 0
        for lid, v in res.items():
            r = by_id.get(lid)
            if not r or r["status"] not in ("candidate", "verified"):
                continue
            if not v.get("keep"):
                r["status"] = "rejected"
                r["notes"] = v.get("notes", "rejected in verification")
                dropped += 1
                continue
            for k in ("name", "facebook", "email", "hours", "services", "address", "notes"):
                if v.get(k):
                    r[k] = v[k]
            score = float(r["score"])
            if v.get("reviews"):
                r["notes"] = (r["notes"] + f" | {v.get('rating', '?')} stars, {v['reviews']} reviews (public)").strip(" |")
                if int(v["reviews"]) >= 20:
                    score += 1
            r["score"] = str(int(min(score, 10)))
            r["status"] = "verified"
            kept += 1
        write_leads(rows)
        log(f"verification applied: {kept} verified, {dropped} rejected")


if __name__ == "__main__":
    main()
