"""Two-step outreach: the first email has NO link (github.io links send cold mail straight to Gmail spam).
It offers the free preview and asks the owner to reply "yes"; send_links.py then sends the link in the same
thread, where it reaches the inbox.

Tested 2026-12-22 between our own Gmail accounts: every email containing a dayyan27.github.io link (even without
https://) landed in Spam; the same emails without the link, and a link sent as a reply in a thread, landed in Inbox.
"""
import re

from build_sites import country_of, short_name
from common import BUSINESS_NAME, MAILING_ADDRESS, OWNER_NAME
from storefront import email_text as storefront_email, is_storefront, load_meta

TRADE_WORD = {"plumber": "plumbing", "electrician": "electrical", "hvac": "heating and cooling",
              "roofer": "roofing", "landscaper": "lawn and landscaping"}

FOOTER = (f"{OWNER_NAME}\n{BUSINESS_NAME}\n{MAILING_ADDRESS}\n\n"
          "If you'd rather not hear from me again, just reply \"no thanks\" and I won't email again.\n")


def ask_text(r, recontact=False):
    """(subject, body) of the first, link-free email."""
    name, short, town = r["name"].strip(), short_name(r["name"].strip()), r["town"].strip()
    tld = ".ca" if country_of(r) == "CA" else ".com"
    spam = ("I emailed you a little while ago, but I think it may have landed in your spam folder, "
            "so I'm trying once more.\n\n") if recontact else ""
    if is_storefront(r):
        _, old = storefront_email(r, load_meta().get(r["slug"], {}))
        seen = re.search(r"(I saw (?:that|your post)[^\n]*?\.)(?: Congratulations!)?", old)
        opener = (seen.group(1) + " Congratulations!") if seen and "opened" in seen.group(1) else (
            seen.group(1) if seen else f"I saw that {short} recently opened in {town}. Congratulations!")
        subject = f"Free website for {short}"
        what = "your menu or products, hours, photos and a tap-to-call button"
    else:
        trade = TRADE_WORD.get(r["category"].lower(), r["category"].lower())
        opener = f"I came across {name} while looking at {trade} businesses in {town}, and noticed you don't have a website yet."
        subject = f"Website for {short}"
        what = "your services, service area and a tap-to-call button"
    body = (f"Hi there,\n\n{spam}My name is {OWNER_NAME} with {BUSINESS_NAME}. I help small-town businesses get online.\n\n"
            f"{opener}\n\n"
            f"So I went ahead and built a free preview website for {short}, with {what}. "
            f"It works on phones, and I can put it live on your own {tld} address.\n\n"
            f"Would you like me to send you the link? Just reply \"yes\" and I'll send it over. "
            f"No cost and no obligation.\n\nThanks,\n{FOOTER}")
    return subject, body


def followup_text(step, r):
    short = short_name(r["name"].strip())
    if step == 1:
        return ("Hi there,\n\n"
                f"Just bumping this in case it got buried. The free preview website I made for {short} is ready. "
                "Want me to send you the link? A quick \"yes\" is all I need.\n\n"
                f"Thanks,\n{FOOTER}")
    return ("Hi there,\n\n"
            f"Last note from me. If you'd ever like to see the website I made for {short}, just reply \"yes\" "
            "and I'll send the link, even months from now.\n\n"
            f"All the best,\n{FOOTER}")


def link_text(r):
    short = short_name(r["name"].strip())
    tld = ".ca" if country_of(r) == "CA" else ".com"
    return ("Hi,\n\nThanks for getting back to me! Here's the preview I built for "
            f"{short}:\n\n{r['demo_url'].strip()}\n\n"
            "Have a look on your phone. Everything on it can be changed: your own photos, services, prices, "
            f"hours and wording. When you're happy with it, I'll put it live on your own {tld} address.\n\n"
            "What do you think? Any questions at all, just reply here.\n\n"
            f"Thanks,\n{OWNER_NAME}\n{BUSINESS_NAME}\n")
