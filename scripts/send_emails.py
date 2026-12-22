"""Send the first outreach email to trade leads through Gmail (accounts saved with scripts/email_setup.py).

    python scripts/send_emails.py                       # dry run: list who would be emailed, send nothing
    python scripts/send_emails.py --send --limit 60     # send to the next 60 (20/day per Gmail account)
    python scripts/send_emails.py --send --only slug-a,slug-b
    python scripts/send_emails.py --recontact --send --limit 60   # re-send (link-free) to leads emailed with a link

The first email has NO link (see two_step.py: github.io links land in spam); it asks the owner to reply "yes",
and send_links.py sends the preview link in the thread. Sent leads are marked "asked".
Sends rotate between all saved Gmail accounts; replies are directed to the main account (Reply-To).
Only leads with status verified/demo_built and an email are contacted. --recontact instead takes leads still in
status "emailed" (got the old email with a link, probably in spam), oldest first, with its own 20/account cap.
Mark people who say no with status "opted_out" in leads/leads.csv so they are never emailed again.
"""
import argparse
import datetime
import random
import re
import smtplib
import sys
import time
from email.message import EmailMessage
from email.utils import formataddr, make_msgid

import keyring

from common import TRADES, BUSINESS_NAME, LOG_FILE, MAILING_ADDRESS, OWNER_NAME, log, read_leads, write_leads
from email_setup import SERVICE, accounts
from storefront import is_storefront
from two_step import ask_text

DAILY_CAP = 20  # per Gmail account per batch
# One batch a day: count sends in the last 18 hours, so a nightly batch never collides with the previous one
# even if it runs a little earlier or later than the night before.
CAP_WINDOW = datetime.timedelta(hours=18)
READY = ("verified", "demo_built")


def sent_today(sender, main, marker="email sent:"):
    """Emails this account sent in the current window (older log lines without 'via' belong to the main account)."""
    since = datetime.datetime.now() - CAP_WINDOW
    n = 0
    try:
        for line in open(LOG_FILE, encoding="utf-8"):
            if marker not in line:
                continue
            try:
                ts = datetime.datetime.fromisoformat(line[:19])
            except ValueError:
                continue
            if ts >= since:
                via = line.rsplit(" via ", 1)[1].strip() if " via " in line else main
                n += via == sender
    except FileNotFoundError:
        pass
    return n


def build_message(r, sender, reply_to=None, recontact=False):
    subject, body = ask_text(r, recontact)
    msg = EmailMessage()
    msg["Subject"] = subject.removeprefix("Subject:").strip()
    msg["From"] = formataddr((f"{OWNER_NAME} | {BUSINESS_NAME}", sender))
    msg["To"] = r["email"].strip()
    if reply_to and reply_to != sender:
        msg["Reply-To"] = reply_to
    msg["Message-ID"] = make_msgid(domain="gmail.com")
    msg.set_content(body.strip() + "\n")
    return msg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--send", action="store_true", help="really send (default is a dry run)")
    ap.add_argument("--limit", type=int, default=60)
    ap.add_argument("--only", default="", help="comma-separated slugs")
    ap.add_argument("--recontact", action="store_true", help="re-send link-free email to old 'emailed' leads")
    a = ap.parse_args()

    accts = accounts()
    if not accts:
        sys.exit("No Gmail accounts saved. Run: python scripts/email_setup.py")
    main_acct = accts[0]
    marker = "recontact sent:" if a.recontact else "email sent:"
    room = {s: max(0, DAILY_CAP - sent_today(s, main_acct, marker)) for s in accts}

    rows = read_leads()
    only = {s.strip() for s in a.only.split(",") if s.strip()}
    if a.recontact:
        queue = [r for r in rows if r["status"] == "emailed" and r["email"].strip() and r.get("demo_url", "").strip()
                 and (not only or r["slug"] in only)]
        queue.sort(key=lambda r: (re.search(r"\[emailed (\d{4}-\d\d-\d\d)", r["notes"]) or [None, ""])[1])
    else:
        queue = [r for r in rows if (r["category"].lower() in TRADES or (is_storefront(r) and r.get("demo_url")))
                 and r["email"].strip() and r.get("demo_url", "").strip() and r["status"] in READY
                 and (not only or r["slug"] in only)]
    queue = queue[:min(a.limit, sum(room.values()))]

    # Assign senders round-robin among accounts that still have room today.
    plan, left = [], dict(room)
    for r in queue:
        for s in sorted(left, key=lambda x: -left[x]):
            if left[s] > 0:
                plan.append((r, s)); left[s] -= 1
                break

    if not a.send:
        print(f"DRY RUN - {len(plan)} would be emailed. Room today: " + ", ".join(f"{s} {n}" for s, n in room.items()))
        for r, s in plan:
            print(f"  {r['slug']:<50} {r['email']:<38} via {s}")
        if plan:
            print("\n--- sample email ---\n" + build_message(plan[0][0], plan[0][1], main_acct, a.recontact).as_string())
        return

    if not MAILING_ADDRESS.strip():
        sys.exit("Set MAILING_ADDRESS in scripts/common.py first (required by CAN-SPAM/CASL).")

    conns, sent = {}, 0
    try:
        for i, (r, s) in enumerate(plan):
            try:
                # Fresh connection per email: Gmail expires idle connections during the long gaps between sends.
                old = conns.pop(s, None)
                if old:
                    try:
                        old.quit()
                    except Exception:
                        pass
                conns[s] = smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=60)
                conns[s].login(s, keyring.get_password(SERVICE, s))
                conns[s].send_message(build_message(r, s, main_acct, a.recontact))
            except (smtplib.SMTPException, OSError) as e:
                conns.pop(s, None)
                log(f"email FAILED: {r['slug']} <{r['email']}> via {s}: {e}")
                print(f"FAILED {r['slug']} via {s}: {e}")
                continue
            r["status"] = "asked"
            r["notes"] = f"[asked {datetime.date.today().isoformat()} via {s}] " + r["notes"]
            write_leads(rows)  # save after each send so a crash never causes a double email
            log(f"{marker} {r['slug']} <{r['email']}> via {s}")
            sent += 1
            print(f"sent {sent}/{len(plan)}: {r['name']} <{r['email']}> via {s}")
            if i < len(plan) - 1:
                time.sleep(random.uniform(45, 120))  # space out sends so Gmail doesn't flag the accounts
    finally:
        for c in conns.values():
            try:
                c.quit()
            except Exception:
                pass
    print(f"done: {sent} sent")


if __name__ == "__main__":
    main()
