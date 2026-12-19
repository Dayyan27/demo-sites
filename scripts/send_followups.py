"""Send short follow-ups to leads who got the first email but never replied.

    python scripts/send_followups.py                    # dry run: list who would get a follow-up, send nothing
    python scripts/send_followups.py --send --limit 45  # really send

Follow-up 1 goes 3+ days after the first email, follow-up 2 (the last one) 4+ days after follow-up 1.
Each follow-up is sent from the same Gmail account as the first email, as a reply in the same thread
(Re: subject + In-Reply-To, looked up in that account's Sent Mail). Anyone who has emailed us back from
their address (any account, last 60 days) is skipped, as is any lead no longer in status "emailed"
(bounced, opted_out, ...). Run check_inbox.py --mark first so fresh bounces are excluded.
"""
import argparse
import datetime
import email
import imaplib
import random
import re
import smtplib
import sys
import time
from email.header import decode_header, make_header
from email.message import EmailMessage
from email.utils import formataddr, make_msgid, parseaddr

import keyring

from common import BUSINESS_NAME, LOG_FILE, MAILING_ADDRESS, OWNER_NAME, log, read_leads, write_leads
from email_setup import SERVICE, accounts

FOLLOWUP_CAP = 15  # per Gmail account per 18 hours, on top of send_emails.py's 20 first emails
CAP_WINDOW = datetime.timedelta(hours=18)
FU1_AFTER, FU2_AFTER = 3, 4  # days
EMAILED = re.compile(r"\[emailed (\d{4}-\d{2}-\d{2})(?: via ([^\]\s]+))?\]")
FOLLOWED = re.compile(r"\[followup(\d) (\d{4}-\d{2}-\d{2})\]")

FOOTER = (f"\n{OWNER_NAME}\n{BUSINESS_NAME}\n{MAILING_ADDRESS}\n\n"
          "If you'd rather not hear from me again, just reply \"no thanks\" and I'll take the preview down "
          "and won't email again.\n")


def body(step, r):
    name, url = r["name"].strip(), r["demo_url"].strip()
    if step == 1:
        return ("Hi there,\n\n"
                f"Just checking you saw the free website preview I made for {name}:\n\n{url}\n\n"
                "If you'd like it live, I can put it on your own .com address with your real photos and details. "
                "Would that be useful? A quick yes or no is fine.\n\nThanks," + FOOTER)
    return ("Hi there,\n\n"
            f"This is my last note about the website preview for {name}:\n\n{url}\n\n"
            "If you ever want a simple website for the business, just reply here and I'll get it set up for you.\n\n"
            "All the best," + FOOTER)


def text_of(h):
    try:
        return str(make_header(decode_header(h or "")))
    except Exception:
        return h or ""


def sent_recently(sender):
    since, n = datetime.datetime.now() - CAP_WINDOW, 0
    try:
        for line in open(LOG_FILE, encoding="utf-8"):
            if " sent:" in line and line[20:].startswith("followup") and line.rstrip().endswith(f"via {sender}"):
                try:
                    n += datetime.datetime.fromisoformat(line[:19]) >= since
                except ValueError:
                    pass
    except FileNotFoundError:
        pass
    return n


def imap(acct):
    m = imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=60)
    m.login(acct, keyring.get_password(SERVICE, acct))
    return m


def repliers(accts):
    """Addresses that have emailed any of our accounts in the last 60 days."""
    since = (datetime.date.today() - datetime.timedelta(days=60)).strftime("%d-%b-%Y")
    out = set()
    for acct in accts:
        m = imap(acct)
        m.select("INBOX", readonly=True)
        _, data = m.search(None, f'(SINCE "{since}")')
        nums = data[0].split()
        for i in range(0, len(nums), 200):
            _, msgs = m.fetch(b",".join(nums[i:i + 200]), "(BODY.PEEK[HEADER.FIELDS (FROM)])")
            for part in msgs:
                if isinstance(part, tuple):
                    out.add(parseaddr(text_of(email.message_from_bytes(part[1]).get("From")))[1].lower())
        m.logout()
    return out


def original(m, to_addr):
    """(Message-ID, Subject) of the last mail we sent to to_addr from this account, or (None, None)."""
    _, data = m.search(None, "TO", f'"{to_addr}"')
    nums = data[0].split()
    if not nums:
        return None, None
    _, msgs = m.fetch(nums[0], "(BODY.PEEK[HEADER.FIELDS (MESSAGE-ID SUBJECT)])")
    h = email.message_from_bytes(msgs[0][1])
    return h.get("Message-ID"), text_of(h.get("Subject")).strip()


def due(r, today):
    """(step, sender) if this lead is due a follow-up today, else None."""
    if r["status"] != "emailed" or not r["email"].strip() or not r.get("demo_url", "").strip():
        return None
    e = EMAILED.search(r["notes"])
    if not e:
        return None
    sender = e.group(2)
    done = {int(s): datetime.date.fromisoformat(d) for s, d in FOLLOWED.findall(r["notes"])}
    if 2 in done:
        return None
    if 1 in done:
        return (2, sender) if (today - done[1]).days >= FU2_AFTER else None
    return (1, sender) if (today - datetime.date.fromisoformat(e.group(1))).days >= FU1_AFTER else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--send", action="store_true", help="really send (default is a dry run)")
    ap.add_argument("--limit", type=int, default=45)
    a = ap.parse_args()

    accts = accounts()
    if not accts:
        sys.exit("No Gmail accounts saved. Run: python scripts/email_setup.py")
    today = datetime.date.today()
    rows = read_leads()
    replied = repliers(accts)

    queue = []
    for r in rows:
        d = due(r, today)
        if d and r["email"].strip().lower() not in replied:
            step, sender = d
            queue.append((r, step, sender if sender in accts else accts[0]))
    queue.sort(key=lambda x: (x[1], EMAILED.search(x[0]["notes"]).group(1)))  # follow-up 1s first, oldest first

    room = {s: max(0, FOLLOWUP_CAP - sent_recently(s)) for s in accts}
    plan = []
    for r, step, s in queue:
        if len(plan) < a.limit and room[s] > 0:
            plan.append((r, step, s)); room[s] -= 1

    print(f"{len(queue)} due ({sum(1 for q in queue if q[1] == 1)} first follow-ups, "
          f"{sum(1 for q in queue if q[1] == 2)} final), {len(plan)} fit today's room.")
    if not a.send:
        for r, step, s in plan:
            print(f"  FU{step} {r['slug']:<50} {r['email']:<38} via {s}")
        if plan:
            r, step, s = plan[0]
            print(f"\n--- sample (FU{step}) ---\n{body(step, r)}")
        return

    sent = 0
    for i, (r, step, s) in enumerate(plan):
        try:
            m = imap(s)
            m.select('"[Gmail]/Sent Mail"', readonly=True)
            mid, subj = original(m, r["email"].strip())
            m.logout()
            msg = EmailMessage()
            subj = subj or f"The website preview for {r['name'].strip()}"
            msg["Subject"] = subj if subj.lower().startswith("re:") else f"Re: {subj}"
            msg["From"] = formataddr((f"{OWNER_NAME} | {BUSINESS_NAME}", s))
            msg["To"] = r["email"].strip()
            if s != accts[0]:
                msg["Reply-To"] = accts[0]
            if mid:
                msg["In-Reply-To"] = mid
                msg["References"] = mid
            msg["Message-ID"] = make_msgid(domain="gmail.com")
            msg.set_content(body(step, r))
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=60) as c:
                c.login(s, keyring.get_password(SERVICE, s))
                c.send_message(msg)
        except (smtplib.SMTPException, imaplib.IMAP4.error, OSError) as e:
            log(f"followup{step} FAILED: {r['slug']} <{r['email']}> via {s}: {e}")
            print(f"FAILED {r['slug']} via {s}: {e}")
            continue
        r["notes"] = f"[followup{step} {today.isoformat()}] " + r["notes"]
        write_leads(rows)
        log(f"followup{step} sent: {r['slug']} <{r['email']}> via {s}")
        sent += 1
        print(f"sent {sent}/{len(plan)} FU{step}{'' if mid else ' (no thread)'}: {r['name']} <{r['email']}> via {s}")
        if i < len(plan) - 1:
            time.sleep(random.uniform(45, 120))
    print(f"done: {sent} follow-ups sent")


if __name__ == "__main__":
    main()
