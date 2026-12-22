"""Answer replies to the two-step email: send the preview link in the same thread, or opt the lead out.

    python scripts/send_links.py           # dry run: show replies and what would happen
    python scripts/send_links.py --send    # really send links / mark opt-outs (run by the scheduled task)

Looks at the last 14 days of every account's inbox for mail from leads in status "asked" (sent after the ask).
- "no thanks" / "not interested" / "unsubscribe" ... -> status opted_out, nothing sent.
- automatic replies (out of office etc.) -> ignored.
- anything else -> the preview link is sent as a reply in the same thread (inbox-safe), status link_sent.
  Replies with a question or more than a few words are also listed in leads/replies_to_answer.txt so
  Dayyan can answer personally.
"""
import argparse
import datetime
import email
import imaplib
import os
import re
import smtplib
import sys
from email.message import EmailMessage
from email.utils import formataddr, make_msgid, parseaddr, parsedate_to_datetime

import keyring

from check_inbox import body_text, text_of
from common import BUSINESS_NAME, LEADS_DIR, LOG_FILE, OWNER_NAME, log, read_leads, write_leads
from email_setup import SERVICE, accounts
from two_step import link_text

NEG = re.compile(r"\b(no thanks|no thank you|no thx|not interested|unsubscribe|remove me|take me off|stop emailing|"
                 r"don'?t (?:email|contact)|do not (?:email|contact)|leave me alone|not at this time|no need|"
                 r"we(?:'re| are) (?:good|all set|fine)|already have (?:a|one)|nope)\b", re.I)
AUTO_SUBJ = re.compile(r"auto(?:matic)?[- ]?reply|out of (?:the )?office|away from|autoreply|vacation", re.I)
QUOTE = re.compile(r"\n\s*On .{0,300}?wrote:|\n-{2,}\s*Original Message|\n\s*From: |\n>", re.S)
ASKED = re.compile(r"\[asked (\d{4}-\d{2}-\d{2})")
TODO = os.path.join(LEADS_DIR, "replies_to_answer.txt")


def own_words(msg):
    t = "\n" + body_text(msg).replace("\r", "")
    return QUOTE.split(t, 1)[0].strip()


def is_auto(msg):
    return (AUTO_SUBJ.search(text_of(msg.get("Subject")))
            or (msg.get("Auto-Submitted", "no").lower() != "no")
            or msg.get("X-Autoreply") or msg.get("X-Autorespond")
            or (msg.get("Precedence", "").lower() in ("auto_reply", "bulk", "junk")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--send", action="store_true")
    ap.add_argument("--days", type=int, default=14)
    a = ap.parse_args()

    accts = accounts()
    rows = read_leads()
    by_email = {r["email"].strip().lower(): r for r in rows if r["status"] == "asked" and r["email"].strip()}
    since = (datetime.date.today() - datetime.timedelta(days=a.days)).strftime("%d-%b-%Y")
    handled, changed = set(), False

    for acct in accts:
        m = imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=60)
        m.login(acct, keyring.get_password(SERVICE, acct))
        m.select("INBOX", readonly=True)
        _, data = m.search(None, f'(SINCE "{since}")')
        for num in data[0].split():
            _, hdr = m.fetch(num, "(BODY.PEEK[HEADER.FIELDS (FROM)])")
            frm = parseaddr(text_of(email.message_from_bytes(hdr[0][1]).get("From")))[1].lower()
            r = by_email.get(frm)
            if not r or frm in handled or r["status"] != "asked":
                continue
            _, full = m.fetch(num, "(BODY.PEEK[])")
            msg = email.message_from_bytes(full[0][1])
            asked = ASKED.search(r["notes"])
            try:
                when = parsedate_to_datetime(msg.get("Date")).date()
            except Exception:
                when = datetime.date.today()
            if asked and when < datetime.date.fromisoformat(asked.group(1)):
                continue  # reply to the old link email, not to this ask
            if is_auto(msg):
                print(f"auto-reply ignored: {r['name']} <{frm}>")
                continue
            words = own_words(msg)
            handled.add(frm)
            short = re.sub(r"\s+", " ", words)[:200]
            if NEG.search(words) or words.strip().lower() in ("no", "no.", "no!"):
                print(f"OPT-OUT  {r['name']} <{frm}>: {short}")
                if a.send:
                    r["status"] = "opted_out"
                    r["notes"] = f"[opted_out {datetime.date.today()}: replied '{short[:80]}'] " + r["notes"]
                    log(f"opted out: {r['slug']} <{frm}>")
                    changed = True
                continue
            needs_me = "?" in words or len(words.split()) > 12 or re.search(r"price|cost|how much|\$", words, re.I)
            print(f"LINK     {r['name']} <{frm}>: {short}" + ("   [needs your personal answer too]" if needs_me else ""))
            if not a.send:
                continue
            subj = text_of(msg.get("Subject")).strip()
            out = EmailMessage()
            out["Subject"] = subj if subj.lower().startswith("re:") else f"Re: {subj}"
            out["From"] = formataddr((f"{OWNER_NAME} | {BUSINESS_NAME}", acct))
            out["To"] = frm
            if msg.get("Message-ID"):
                refs = (msg.get("References", "") + " " + msg["Message-ID"]).strip()
                out["In-Reply-To"] = msg["Message-ID"]
                out["References"] = refs
            out["Message-ID"] = make_msgid(domain="gmail.com")
            out.set_content(link_text(r))
            try:
                with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=60) as c:
                    c.login(acct, keyring.get_password(SERVICE, acct))
                    c.send_message(out)
            except (smtplib.SMTPException, OSError) as e:
                log(f"link FAILED: {r['slug']} <{frm}> via {acct}: {e}")
                print(f"FAILED {r['slug']}: {e}")
                handled.discard(frm)
                continue
            r["status"] = "link_sent"
            r["notes"] = f"[link_sent {datetime.date.today()} via {acct}] " + r["notes"]
            log(f"link sent: {r['slug']} <{frm}> via {acct}")
            changed = True
            write_leads(rows)
            with open(TODO, "a", encoding="utf-8") as f:
                f.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M}  {r['name']} ({r['town']}, {r['state']}) "
                        f"<{frm}> in {acct}{'  ** ANSWER PERSONALLY **' if needs_me else ''}\n    they said: {short}\n"
                        f"    preview: {r['demo_url']}\n\n")
        m.logout()
    if changed:
        write_leads(rows)
    if not handled:
        print("no new replies from asked leads")


if __name__ == "__main__":
    main()
