"""Check every saved Gmail account for bounces and replies (read-only; nothing is marked read).

    python scripts/check_inbox.py              # report only
    python scripts/check_inbox.py --mark       # also set bounced leads to status "bounced" in leads/leads.csv
    python scripts/check_inbox.py --days 7
"""
import argparse
import datetime
import email
import imaplib
import re
from email.header import decode_header, make_header
from email.utils import parseaddr

import keyring

from common import log, read_leads, write_leads
from email_setup import SERVICE, accounts

BOUNCE_FROM = re.compile(r"mailer-daemon|postmaster|mail delivery", re.I)
ADDR = re.compile(r"[\w.+'-]+@[\w-]+(?:\.[\w-]+)+")


def text_of(h):
    try:
        return str(make_header(decode_header(h or "")))
    except Exception:
        return h or ""


def body_text(msg):
    out = []
    for part in msg.walk():
        ct = part.get_content_type()
        if ct in ("text/plain", "message/delivery-status") or ct.startswith("text/"):
            p = part.get_payload(decode=True)
            if p:
                out.append(p.decode(part.get_content_charset() or "utf-8", "replace"))
            elif isinstance(part.get_payload(), list):
                out.extend(str(x) for x in part.get_payload())
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=3)
    ap.add_argument("--mark", action="store_true")
    a = ap.parse_args()

    rows = read_leads()
    by_email = {r["email"].strip().lower(): r for r in rows if r["email"].strip()}
    own = {x.lower() for x in accounts()}
    since = (datetime.date.today() - datetime.timedelta(days=a.days)).strftime("%d-%b-%Y")
    bounced, replies = {}, []

    for acct in accounts():
        m = imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=60)
        m.login(acct, keyring.get_password(SERVICE, acct))
        m.select("INBOX", readonly=True)
        _, data = m.search(None, f'(SINCE "{since}")')
        for num in data[0].split():
            _, msgdata = m.fetch(num, "(BODY.PEEK[])")
            msg = email.message_from_bytes(msgdata[0][1])
            frm = text_of(msg.get("From"))
            sender = parseaddr(frm)[1].lower()
            subj = text_of(msg.get("Subject"))
            if BOUNCE_FROM.search(frm):
                cands = msg.get_all("X-Failed-Recipients") or []
                body = body_text(msg)
                cands += re.findall(r"Final-Recipient:\s*rfc822;\s*(\S+)", body, re.I)
                cands += ADDR.findall(body)
                hit = next((c.strip().lower() for c in cands if c.strip().lower() in by_email), None)
                reason = ""
                mm = re.search(r"Diagnostic-Code:\s*(.+)", body) or re.search(r"(550[^\n]{0,120}|address couldn.t be found[^\n]{0,80}|wasn.t delivered[^\n]{0,80})", body, re.I)
                if mm:
                    reason = mm.group(1).strip()[:120]
                key = hit or f"?{subj}"
                bounced.setdefault(key, (acct, reason))
            elif sender in by_email and sender not in own:
                replies.append((acct, by_email[sender]["name"], sender, subj, msg.get("Date")))
        m.logout()

    print(f"BOUNCES ({len(bounced)}):")
    for addr, (acct, reason) in bounced.items():
        r = by_email.get(addr)
        print(f"  {r['name'] if r else '(unmatched)'} <{addr}> via {acct}  {reason}")
        if r and a.mark and r["status"] != "bounced":
            r["status"] = "bounced"
            r["notes"] = f"[bounced {datetime.date.today().isoformat()}] " + r["notes"]
            log(f"email bounced: {r['slug']} <{addr}>")
    print(f"\nREPLIES FROM LEADS ({len(replies)}):")
    for acct, name, sender, subj, date in replies:
        print(f"  {name} <{sender}> to {acct}: {subj}  [{date}]")
    if a.mark:
        write_leads(rows)


if __name__ == "__main__":
    main()
