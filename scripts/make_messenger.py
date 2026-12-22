"""Build a phone-friendly Messenger outreach page: one card per lead with a Facebook page and a live preview.

Each card has an m.me link (opens the chat in the Messenger app on a phone), the message ready to copy,
and a "Sent" tick that the phone remembers.

Usage:
    python make_messenger.py [--out PATH]
"""
import argparse, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import read_leads, TRADES, OWNER_NAME, BUSINESS_NAME

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRADE_WORD = {"plumber": "plumbing", "electrician": "electrical", "hvac": "heating and cooling",
              "roofer": "roofing", "landscaper": "lawn and landscaping"}


def messenger_link(fb):
    """m.me link for a Facebook page URL, or None when the URL has no usable page id/username."""
    u = re.sub(r"^https?://(www\.|m\.|web\.|business\.)?(facebook|fb)\.com/", "", fb.strip(), flags=re.I)
    if u == fb.strip() or u.startswith(("share/", "groups/", "events/", "marketplace/")):
        return None
    m = re.match(r"profile\.php\?id=(\d+)", u)
    if m:
        return f"https://m.me/{m.group(1)}"
    m = re.match(r"(?:people|pages|pg|p)/[^?#]*?(\d{8,})/?", u) or re.match(r"[^/?#]*?-(\d{8,})/?$", u) \
        or re.match(r"(\d{8,})/?", u)
    if m:
        return f"https://m.me/{m.group(1)}"
    name = re.split(r"[/?#]", u)[0]
    return f"https://m.me/{name}" if re.fullmatch(r"[A-Za-z0-9.\-]{3,}", name) else None


def message(r):
    name, url = r["name"], r["demo_url"]
    if r["category"] in TRADES:
        pitch = (f"I build websites for small-town {TRADE_WORD[r['category']]} businesses and noticed {name} "
                 f"doesn't have one, so I made you a free preview:")
    else:
        pitch = f"I noticed {name} doesn't have a website yet, so I made you a free preview:"
    emailed = r["status"] in ("emailed", "asked")
    return (f"Hi! I'm {OWNER_NAME} from {BUSINESS_NAME}. {pitch}\n\n{url}\n\n"
            "It works on phones, with tap-to-call and your services. If you like it, I can put it live on your own "
            ".com with your photos and details. No cost to look." +
            (" (I also sent this by email, in case it landed in spam.)" if emailed else "") +
            "\n\nWould that be useful? A quick yes or no is fine.")


def card(i, r, link):
    sid = html.escape(r["slug"])
    open_btn = (f'<a class="go" href="{html.escape(link)}">Open chat in Messenger</a>' if link else
                f'<a class="go alt" href="{html.escape(r["facebook"])}">Open Facebook page, then tap Message</a>')
    return f"""<div class="c" id="{sid}"><label class="done"><input type="checkbox" data-id="{sid}"> Sent</label>
<h2>{i}. {html.escape(r['name'])}</h2><p class="m">{html.escape(r['category'])} &middot; {html.escape(r['town'])}, {html.escape(r['state'])}
 &middot; <a href="{html.escape(r['demo_url'])}">preview</a></p>
{open_btn}<button onclick="cp(this)">Copy message</button>
<textarea readonly>{html.escape(message(r))}</textarea></div>"""


def build(rows):
    groups = [("Emailed, no reply yet", ("emailed", "asked")), ("Email bounced", ("bounced",)),
              ("Not emailed yet", ("published", "verified", "demo_built"))]
    out, i, total = [], 0, 0
    for title, status in groups:
        sel = [r for r in rows if r["status"] in status and r["facebook"] and r["demo_url"]]
        sel.sort(key=lambda r: r["name"].lower())
        if not sel:
            continue
        out.append(f"<h3 class='g'>{title} ({len(sel)})</h3>")
        for r in sel:
            i += 1
            out.append(card(i, r, messenger_link(r["facebook"])))
        total += len(sel)
    return total, "\n".join(out)


PAGE = """<!doctype html><html><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Messenger leads</title><style>
body{font-family:system-ui,sans-serif;background:#f1f5f9;margin:0;padding:12px;color:#1e293b}
h1{font-size:20px;text-align:center;color:#0f2847;margin:8px 0}p.i{text-align:center;font-size:14px;margin:0 0 12px}
h3.g{color:#d05f2c;margin:20px 4px 8px}.c{background:#fff;padding:14px;border-radius:12px;margin:0 0 12px;box-shadow:0 1px 6px rgba(0,0,0,.07)}
.c.sent{opacity:.45}h2{font-size:17px;margin:0 0 4px}.m{margin:0 0 10px;font-size:13px;color:#475569}
.go{display:block;text-align:center;background:#0866ff;color:#fff;padding:12px;border-radius:10px;font-weight:600;text-decoration:none;margin-bottom:8px}
.go.alt{background:#475569}button{width:100%;padding:11px;border:0;border-radius:10px;background:#0f2847;color:#fff;font-size:15px;margin-bottom:8px}
textarea{width:100%;height:190px;font:14px/1.45 system-ui,sans-serif;padding:8px;border:1px solid #cbd5e1;border-radius:8px;box-sizing:border-box}
.done{float:right;font-size:14px}
</style></head><body><h1>Messenger leads (__N__)</h1>
<p class="i">Tap <b>Copy message</b>, then <b>Open chat in Messenger</b>, paste and send. Tick <b>Sent</b> when done.<br>Send from your personal profile, about 10&ndash;15 a day.</p>
__CARDS__
<script>
function cp(b){var t=b.nextElementSibling;t.focus();t.select();t.setSelectionRange(0,99999);
var ok=function(){b.textContent='Copied!';setTimeout(function(){b.textContent='Copy message'},1500)};
if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t.value).then(ok,function(){document.execCommand('copy');ok()})}
else{document.execCommand('copy');ok()}}
var S=JSON.parse(localStorage.getItem('fpd-sent')||'{}');
document.querySelectorAll('input[data-id]').forEach(function(x){var id=x.dataset.id;x.checked=!!S[id];
x.closest('.c').classList.toggle('sent',x.checked);x.onchange=function(){S[id]=x.checked;
localStorage.setItem('fpd-sent',JSON.stringify(S));x.closest('.c').classList.toggle('sent',x.checked)}});
</script></body></html>"""

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "leads", "messenger-leads.html"))
    a = ap.parse_args()
    n, cards = build(read_leads())
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(PAGE.replace("__N__", str(n)).replace("__CARDS__", cards))
    print(f"{n} leads -> {a.out}")
