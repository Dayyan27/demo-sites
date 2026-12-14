"""Send the first outreach email to plumber leads through Gmail (credentials from scripts/email_setup.py).

    python scripts/send_emails.py                       # dry run: list who would be emailed, send nothing
    python scripts/send_emails.py --send --limit 10     # actually send to the next 10 (max 20/day)
    python scripts/send_emails.py --send --only slug-a,slug-b

Only leads with status verified/demo_built and an email are contacted; each is emailed once and then marked "emailed".
Mark people who say no with status "opted_out" in leads/leads.csv so they are never emailed again.
"""
import argparse
import datetime
import random
import smtplib
import sys
import time
from email.message import EmailMessage
from email.utils import formataddr, make_msgid

import keyring

from build_sites import outreach
from common import BUSINESS_NAME, LOG_FILE, MAILING_ADDRESS, OWNER_NAME, log, read_leads, write_leads

SERVICE = "web-agency-gmail"
DAILY_CAP = 20
READY = ("verified", "demo_built")


def sent_today():
    today = datetime.date.today().isoformat()
    try:
        return sum(1 for line in open(LOG_FILE, encoding="utf-8") if line.startswith(today) and "email sent:" in line)
    except FileNotFoundError:
        return 0


def build_message(r, sender):
    text, *_ = outreach(r, r.get("demo_url", ""), "")
    subject, body = text.split("\n", 1)
    msg = EmailMessage()
    msg["Subject"] = subject.removeprefix("Subject:").strip()
    msg["From"] = formataddr((f"{OWNER_NAME} | {BUSINESS_NAME}", sender))
    msg["To"] = r["email"].strip()
    msg["Message-ID"] = make_msgid(domain="gmail.com")
    msg.set_content(body.strip() + "\n")
    return msg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--send", action="store_true", help="really send (default is a dry run)")
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--only", default="", help="comma-separated slugs")
    a = ap.parse_args()

    rows = read_leads()
    only = {s.strip() for s in a.only.split(",") if s.strip()}
    queue = [r for r in rows if r["category"].lower() == "plumber" and r["email"].strip()
             and r["status"] in READY and (not only or r["slug"] in only)]
    room = max(0, DAILY_CAP - sent_today())
    queue = queue[:min(a.limit, room)]

    if not a.send:
        print(f"DRY RUN - {len(queue)} would be emailed (daily room left: {room}):")
        for r in queue:
            print(f"  {r['slug']:<50} {r['email']}")
        if queue:
            print("\n--- sample email ---\n" + build_message(queue[0], "you@gmail.com").as_string())
        return

    if not MAILING_ADDRESS.strip():
        sys.exit("Set MAILING_ADDRESS in scripts/common.py first (required by CAN-SPAM/CASL).")
    sender = keyring.get_password(SERVICE, "user")
    pw = sender and keyring.get_password(SERVICE, sender)
    if not pw:
        sys.exit("No Gmail credentials saved. Run: python scripts/email_setup.py")

    sent = 0
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=60) as s:
        s.login(sender, pw)
        for i, r in enumerate(queue):
            try:
                s.send_message(build_message(r, sender))
            except smtplib.SMTPException as e:
                log(f"email FAILED: {r['slug']} <{r['email']}>: {e}")
                print(f"FAILED {r['slug']}: {e}")
                continue
            r["status"] = "emailed"
            r["notes"] = f"[emailed {datetime.date.today().isoformat()}] " + r["notes"]
            write_leads(rows)  # save after each send so a crash never causes a double email
            log(f"email sent: {r['slug']} <{r['email']}>")
            sent += 1
            print(f"sent {sent}/{len(queue)}: {r['name']} <{r['email']}>")
            if i < len(queue) - 1:
                time.sleep(random.uniform(45, 120))  # space out sends so Gmail doesn't flag the account
    print(f"done: {sent} sent")


if __name__ == "__main__":
    main()
