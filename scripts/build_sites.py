"""Phase 3 + 4: build a demo site (docs/<slug>/index.html) and a private client card (clients/<slug>.html).

Usage:
  python scripts/build_sites.py              # top 10 verified leads without a demo yet
  python scripts/build_sites.py --top 20
  python scripts/build_sites.py --slug some-slug --force
"""
import argparse
import hashlib
import html
import json
import os
import re
import shutil

from jinja2 import Environment, FileSystemLoader, select_autoescape

from common import (BUSINESS_NAME, CLIENTS_DIR, DOCS_DIR, DRAFTS_DIR, MAILING_ADDRESS, OWNER_NAME, PAGES_BASE, TEMPLATES_DIR,
                    log, read_leads, write_leads)

# ---------------------------------------------------------------- icons (24x24 stroke)
_P = {
    "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>',
    "pin": '<path d="M21 10c0 7-9 13-9 13S3 17 3 10a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 6-10 7L2 6"/>',
    "chat": '<path d="M21 11.5a8.4 8.4 0 0 1-9 8.4 8.5 8.5 0 0 1-3.8-.9L3 21l1.9-5.7A8.5 8.5 0 1 1 21 11.5z"/>',
    "check": '<circle cx="12" cy="12" r="10"/><path d="m8 12 3 3 5-6"/>',
    "heart": '<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8L12 21.2l8.8-8.8a5.5 5.5 0 0 0 0-7.8z"/>',
    "wrench": '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-7.9 7.9l-6.9 6.9a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-7.9z"/>',
    "bolt": '<path d="M13 2 3 14h9l-1 8 10-12h-9z"/>',
    "drop": '<path d="M12 2.7 6.3 8.4a8 8 0 1 0 11.4 0z"/>',
    "snow": '<path d="M12 2v20M4.9 4.9l14.2 14.2M2 12h20M4.9 19.1 19.1 4.9"/><path d="m9 4 3 2 3-2M9 20l3-2 3 2M4 9l2 3-2 3M20 9l-2 3 2 3"/>',
    "flame": '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.4-.5-2-1-3-1.1-2.1-.2-4 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.2.4-2.3 1-3.3.3 1.6 1.2 2.8 2.5 2.8z"/>',
    "roof": '<path d="m2 12 10-8 10 8"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>',
    "home": '<path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M9 22V12h6v10"/>',
    "tooth": '<path d="M7 3c-2.5 0-4 2-4 4.5 0 3 1.5 4.5 2 8 .3 2.5.8 5.5 2.5 5.5 1.5 0 1.5-3 2-5 .3-1.2 1-2 2.5-2s2.2.8 2.5 2c.5 2 .5 5 2 5 1.7 0 2.2-3 2.5-5.5.5-3.5 2-5 2-8C21 5 19.5 3 17 3c-2 0-3 1-5 1S9 3 7 3z"/>',
    "spine": '<path d="M12 2v20"/><rect x="8" y="3" width="8" height="3" rx="1.5"/><rect x="7.5" y="8" width="9" height="3" rx="1.5"/><rect x="7.5" y="13" width="9" height="3" rx="1.5"/><rect x="8" y="18" width="8" height="3" rx="1.5"/>',
    "scale": '<path d="M12 3v18M5 21h14M3 7h18"/><path d="m6 7-3 7a3.5 3.5 0 0 0 6 0zM18 7l-3 7a3.5 3.5 0 0 0 6 0z"/><circle cx="12" cy="4" r="1"/>',
    "paw": '<circle cx="11" cy="4" r="2"/><circle cx="18" cy="8" r="2"/><circle cx="20" cy="16" r="2"/><circle cx="4" cy="8" r="2"/><path d="M9 10a5 5 0 0 1 5 5v3.5a3.5 3.5 0 0 1-6.8 1.2 3.5 3.5 0 0 0-2.4-2.4A3.5 3.5 0 0 1 5 11.6 5 5 0 0 1 9 10z"/>',
    "leaf": '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.5 19 2c1 2 2 4.2 2 8 0 5.5-4.8 10-10 10z"/><path d="M2 21c0-3 1.9-5.4 5.1-6C9.5 14.5 12 13 13 12"/>',
    "tree": '<path d="M12 22v-6"/><path d="M12 2 5 12h4l-3 4h12l-3-4h4z"/>',
    "car": '<path d="M5 17H3v-5l2-5h14l2 5v5h-2"/><circle cx="7.5" cy="17" r="2"/><circle cx="16.5" cy="17" r="2"/><path d="M9.5 17h5M3 12h18"/>',
    "gear": '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>',
    "hammer": '<path d="m15 12-8.4 8.4a2.1 2.1 0 0 1-3-3L12 9"/><path d="m17.6 15 4.4-4.4-6.6-6.6a5 5 0 0 0-3.5-1.5H9.4l1 .9a5.3 5.3 0 0 1 1.6 3.7V9l2 2h2.2l1.4 1.4"/>',
    "ruler": '<path d="M21.3 15.3a2.4 2.4 0 0 1 0 3.4l-2.6 2.6a2.4 2.4 0 0 1-3.4 0L2.7 8.7a2.4 2.4 0 0 1 0-3.4l2.6-2.6a2.4 2.4 0 0 1 3.4 0z"/><path d="m7.5 10.5 2-2M10.5 13.5l2-2M13.5 16.5l2-2"/>',
    "lily": '<path d="M12 22V12"/><path d="M12 12C9 9 9 5 12 2c3 3 3 7 0 10z"/><path d="M12 12c-3.5 0-6.5-2-8-5 3.5-1 6.5 0 8 5zM12 12c3.5 0 6.5-2 8-5-3.5-1-6.5 0-8 5z"/>',
    "dove": '<path d="M3 21c3-1 6-4 8-8 2 2 5 3 9 2-1-3-4-5-7-5l2-6c-3 0-6 2-7 6-2 1-4 3-5 6z"/>',
    "calc": '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M8 6h8M8 11h.01M12 11h.01M16 11h.01M8 15h.01M12 15h.01M16 15h.01M8 19h.01M12 19h4"/>',
    "chart": '<path d="M3 3v18h18"/><path d="m7 15 4-4 3 3 6-6"/>',
    "doc": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h6"/>',
    "scissors": '<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M20 4 8.1 15.9M14.5 14.5 20 20M8.1 8.1 12 12"/>',
    "sparkle": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4"/><path d="m12 7 1.5 3.5L17 12l-3.5 1.5L12 17l-1.5-3.5L7 12l3.5-1.5z"/>',
    "shirt": '<path d="M20.4 6.6 16 4a4 4 0 0 1-8 0L3.6 6.6a1 1 0 0 0-.4 1.2l1.4 3.4a1 1 0 0 0 1.3.6L8 11v10h8V11l2.1.8a1 1 0 0 0 1.3-.6l1.4-3.4a1 1 0 0 0-.4-1.2z"/>',
    "dumbbell": '<path d="M6.5 6.5v11M17.5 6.5v11M3 9v6M21 9v6M6.5 12h11"/>',
    "fork": '<path d="M3 2v7a3 3 0 0 0 3 3v10M9 2v7a3 3 0 0 1-3 3M6 2v5"/><path d="M21 15V2a5 5 0 0 0-5 5v6a2 2 0 0 0 2 2h3zm0 0v7"/>',
    "coffee": '<path d="M17 8h1a4 4 0 1 1 0 8h-1"/><path d="M3 8h14v9a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4z"/><path d="M6 2v2M10 2v2M14 2v2"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
    "star": '<path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/>',
    "users": '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/>',
}
ICONS_RAW = {k: f'<g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{v}</g>' for k, v in _P.items()}
ICONS = {k: f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">{v}</svg>' for k, v in ICONS_RAW.items()}

# ---------------------------------------------------------------- design styles
STYLES = {
    "bold": dict(name="bold", head_font="'Oswald',sans-serif", body_font="'Inter',sans-serif",
                 font_url="Oswald:wght@500;700&family=Inter:wght@400;600;700", radius="6px",
                 upper=True, hero_dark=True, layout="split"),
    "clean": dict(name="clean", head_font="'Plus Jakarta Sans',sans-serif", body_font="'Plus Jakarta Sans',sans-serif",
                  font_url="Plus+Jakarta+Sans:wght@400;600;700;800", radius="16px",
                  upper=False, hero_dark=False, layout="split"),
    "classic": dict(name="classic", head_font="'Playfair Display',serif", body_font="'Source Sans 3',sans-serif",
                    font_url="Playfair+Display:ital,wght@0,600;0,700;1,600&family=Source+Sans+3:wght@400;600;700",
                    radius="4px", upper=False, hero_dark=True, layout="centered"),
    "warm": dict(name="warm", head_font="'Fraunces',serif", body_font="'DM Sans',sans-serif",
                 font_url="Fraunces:wght@600;700&family=DM+Sans:wght@400;500;700", radius="22px",
                 upper=False, hero_dark=False, layout="centered"),
    "fresh": dict(name="fresh", head_font="'Outfit',sans-serif", body_font="'Outfit',sans-serif",
                  font_url="Outfit:wght@400;600;700;800", radius="12px",
                  upper=False, hero_dark=True, layout="split"),
}

def pal(primary, primary2, accent, on_accent="#111", bg="#f6f7f9", surface="#ffffff", text="#1b1f27",
        muted="#5a6170", on_primary="#ffffff"):
    return dict(primary=primary, primary2=primary2, accent=accent, on_accent=on_accent, bg=bg,
                surface=surface, text=text, muted=muted, on_primary=on_primary)

PALETTES = {
    "bold": [pal("#0f1b2d", "#1f3a5f", "#ffb020"), pal("#1a1a1a", "#3a3a3a", "#ff5a1f"),
             pal("#0b2a3c", "#145374", "#f6c445"), pal("#2b0f12", "#5c1a22", "#ffc93c")],
    "clean": [pal("#0e7490", "#06b6d4", "#0e7490", "#ffffff", "#f3fbfd", "#ffffff", "#0f2830", "#4b6470"),
              pal("#4f46e5", "#818cf8", "#4f46e5", "#ffffff", "#f6f6ff", "#ffffff", "#1c1b3a", "#5b5d78"),
              pal("#0f766e", "#2dd4bf", "#0f766e", "#ffffff", "#f2fbf9", "#ffffff", "#10302b", "#4a6661")],
    "classic": [pal("#14213d", "#263b66", "#c9a227", "#14213d", "#f7f5f0", "#ffffff", "#1d1d1f", "#5d5a53"),
                pal("#3b0d1a", "#6b1d33", "#d4af37", "#2a0a12", "#f8f4ef", "#ffffff", "#221a1c", "#645a5c"),
                pal("#1e2a26", "#33473f", "#b89b5e", "#14201c", "#f5f4ef", "#ffffff", "#1c201e", "#5b605c")],
    "warm": [pal("#7c2d12", "#c2410c", "#c2410c", "#ffffff", "#fdf6ec", "#fffaf3", "#2a1a12", "#6d5848"),
             pal("#831843", "#db2777", "#be185d", "#ffffff", "#fdf4f7", "#fffafc", "#2b1420", "#6e5462"),
             pal("#3f2a56", "#7c3aed", "#7c3aed", "#ffffff", "#f8f5fd", "#fdfbff", "#221a2e", "#625a70")],
    "fresh": [pal("#14532d", "#15803d", "#a3e635"), pal("#0c4a3e", "#0f766e", "#facc15"),
              pal("#1e3a2f", "#2f6b4f", "#f59e0b")],
}

# ---------------------------------------------------------------- per-trade content
def C(title, style, icon, icon2, noun, h, sub, services, why, gallery, cta2="Our services",
      services_title=None, services_lead=None, why_title=None, contact_title=None, checks=None):
    return dict(title=title, style=style, icon=icon, icon2=icon2, noun=noun, headline_a=h[0], headline_b=h[1],
                headline_c=h[2] if len(h) > 2 else "", sub=sub, services=services, why=why, gallery=gallery,
                cta2=cta2, services_title=services_title or "Services", services_lead=services_lead or
                f"Here is what {title.lower()} customers usually call about. Not sure what you need? Just call.",
                why_title=why_title or "Local, reachable, and straightforward",
                contact_title=contact_title or "Call or stop by",
                checks=checks or ["Locally based and easy to reach", "Talk directly to the business by phone",
                                  "[Placeholder: years in business, licenses, or certifications]"])

WHY_LOCAL = [("Right here in town", "A local business serving neighbors in the area, not a call center."),
             ("Easy to reach", "One tap to call from this page. No forms, no waiting."),
             ("Clear communication", "Ask questions, get answers, and know what to expect."),
             ("[Your strength here]", "Placeholder for what the owner says makes them different.")]

CATS = {
    "HVAC": C("Heating & Air", "bold", "snow", "flame", "heating & cooling pros",
              ("Stay comfortable", "all year", "long"), "keeps homes and businesses comfortable in",
              [("AC Repair", "Diagnosis and repair when your cooling stops keeping up.", "snow"),
               ("Heating Repair", "Furnace and heat pump repair for cold mornings.", "flame"),
               ("Installation", "New system installs sized for your home.", "home"),
               ("Maintenance", "Seasonal tune-ups to help prevent breakdowns.", "gear")],
              WHY_LOCAL, ["AC unit", "Furnace", "Ductwork", "Thermostat", "Service van"],
              services_title="Heating, cooling & air quality"),
    "Plumber": C("Plumbing", "bold", "drop", "wrench", "plumber",
                 ("Plumbing problems?", "We fix them", "."), "handles plumbing repairs and installs for homes and businesses in",
                 [("Leak Repair", "Dripping faucets, burst pipes, and hidden leaks.", "drop"),
                  ("Drain Cleaning", "Clogged sinks, tubs, and main lines cleared.", "wrench"),
                  ("Water Heaters", "Repair and replacement of tank and tankless units.", "flame"),
                  ("Fixtures & Remodels", "Toilets, sinks, and kitchen or bath upgrades.", "home")],
                 WHY_LOCAL, ["Kitchen sink", "Water heater", "Pipe work", "Bathroom", "Service truck"]),
    "Electrician": C("Electrical", "bold", "bolt", "home", "electrician",
                     ("Safe, reliable", "electrical", "work"), "provides electrical service for homes and businesses in",
                     [("Repairs & Troubleshooting", "Outlets, breakers, and wiring problems found and fixed.", "bolt"),
                      ("Panel Upgrades", "Upgrade older panels to handle today's needs.", "shield"),
                      ("Lighting", "Indoor, outdoor, and security lighting installs.", "sparkle"),
                      ("New Construction", "Wiring for additions, shops, and new builds.", "home")],
                     WHY_LOCAL, ["Panel", "Lighting", "Wiring", "Outdoor lights", "Work truck"]),
    "Roofer": C("Roofing", "bold", "roof", "hammer", "roofer",
                ("A solid roof", "over your head", "."), "repairs and replaces roofs in",
                [("Roof Repair", "Leaks, missing shingles, and storm damage.", "roof"),
                 ("Roof Replacement", "Full tear-off and new roof installs.", "hammer"),
                 ("Inspections", "Know the condition of your roof before problems grow.", "check"),
                 ("Gutters", "Gutter repair and installation to move water away.", "drop")],
                WHY_LOCAL, ["New roof", "Shingles", "Repair", "Gutters", "Crew at work"]),
    "Dentist": C("Dental Care", "clean", "tooth", "sparkle", "dental office",
                 ("Healthy smiles for", "the whole family", ""), "provides dental care for families in",
                 [("Checkups & Cleanings", "Routine exams and cleanings to keep teeth healthy.", "tooth"),
                  ("Fillings & Repairs", "Treat cavities and repair chipped teeth.", "shield"),
                  ("Cosmetic Care", "Options to brighten and improve your smile.", "sparkle"),
                  ("Family Dentistry", "Care for kids, adults, and seniors.", "users")],
                 WHY_LOCAL, ["Reception", "Treatment room", "Smiles", "Our team", "Office"],
                 cta2="Our care", services_title="Dental services", contact_title="Book a visit"),
    "Chiropractor": C("Chiropractic", "clean", "spine", "heart", "chiropractor",
                      ("Move better,", "feel better", ""), "offers chiropractic care in",
                      [("Adjustments", "Hands-on care for back, neck, and joint discomfort.", "spine"),
                       ("Back & Neck Pain", "Evaluation and a plan focused on your goals.", "heart"),
                       ("Injury Care", "Support after sports, work, or auto injuries.", "shield"),
                       ("Wellness Visits", "Ongoing care to help you stay active.", "users")],
                      WHY_LOCAL, ["Treatment room", "Reception", "Care", "Our team", "Office"],
                      cta2="Our care", services_title="How we help", contact_title="Book a visit"),
    "Veterinarian": C("Veterinary Care", "clean", "paw", "heart", "veterinarian",
                      ("Caring for the pets", "you love", ""), "cares for pets and animals in",
                      [("Wellness Exams", "Checkups to keep pets healthy at every age.", "paw"),
                       ("Vaccinations", "Core vaccines and preventive care.", "shield"),
                       ("Sick Visits", "Help when your pet is not feeling well.", "heart"),
                       ("[Placeholder service]", "Surgery, dental, or large-animal care if offered.", "sparkle")],
                      WHY_LOCAL, ["Exam room", "Happy pets", "Our team", "Clinic", "Front desk"],
                      cta2="Our care", contact_title="Call to schedule"),
    "Law Office": C("Law Office", "classic", "scale", "doc", "law office",
                    ("Clear guidance when", "it matters most", ""), "provides legal services to clients in",
                    [("[Practice area 1]", "Placeholder. Practice areas confirmed with the attorney.", "scale"),
                     ("[Practice area 2]", "Placeholder. For example wills, real estate, or family law.", "doc"),
                     ("[Practice area 3]", "Placeholder. Listed only once confirmed.", "shield"),
                     ("Consultations", "Call the office to discuss your situation.", "chat")],
                    WHY_LOCAL, ["Office", "Library", "Meeting room", "Main Street", "Our team"],
                    cta2="Practice areas", services_title="Practice areas", contact_title="Call the office",
                    services_lead="Practice areas below are placeholders until confirmed with the attorney."),
    "Accounting Office": C("Accounting & Tax", "classic", "calc", "chart", "accountant",
                           ("Numbers done right,", "stress left behind", ""), "helps individuals and businesses in",
                           [("Tax Preparation", "Individual and business returns.", "doc"),
                            ("Bookkeeping", "Keep your books accurate and up to date.", "calc"),
                            ("Payroll", "Payroll support for small businesses.", "users"),
                            ("Business Advice", "Planning help for growing businesses.", "chart")],
                           WHY_LOCAL, ["Office", "Meeting room", "Workspace", "Main Street", "Our team"],
                           cta2="Our services", contact_title="Call the office"),
    "Funeral Home": C("Funeral Home", "classic", "dove", "lily", "funeral home",
                      ("Honoring lives with", "dignity and care", ""), "serves families in",
                      [("Funeral Services", "Traditional services arranged with care.", "dove"),
                       ("Cremation", "Cremation options and memorial services.", "lily"),
                       ("Pre-Planning", "Plan ahead and ease the burden on loved ones.", "doc"),
                       ("Family Support", "Guidance through each step.", "heart")],
                      [("Here for families", "A local funeral home serving the community."),
                       ("Reachable by phone", "Call any time to speak with the staff."),
                       ("Guidance at each step", "Help with arrangements and questions."),
                       ("[Your strength here]", "Placeholder for what the family business says matters most.")],
                      ["Chapel", "Gathering room", "Grounds", "Flowers", "Entrance"],
                      cta2="Our services", why_title="Compassionate local care", contact_title="We are here to help"),
    "Landscaper": C("Landscaping", "fresh", "leaf", "tree", "landscaper",
                    ("Yards you'll", "love coming home to", ""), "designs and maintains outdoor spaces in",
                    [("Lawn Care", "Mowing, edging, and regular maintenance.", "leaf"),
                     ("Landscape Design", "Beds, plantings, and outdoor upgrades.", "tree"),
                     ("Cleanups", "Seasonal leaf and yard cleanups.", "sparkle"),
                     ("Hardscapes", "Paths, borders, and patios.", "ruler")],
                    WHY_LOCAL, ["Fresh lawn", "Flower beds", "Patio", "Trees", "Crew at work"]),
    "Auto Repair": C("Auto Repair", "bold", "car", "wrench", "auto shop",
                     ("Honest repairs.", "Back on the road", "."), "repairs cars and trucks in",
                     [("Diagnostics", "Check engine light and problem diagnosis.", "gear"),
                      ("Brakes & Suspension", "Brake jobs, shocks, and steering.", "shield"),
                      ("Oil & Maintenance", "Oil changes and scheduled maintenance.", "drop"),
                      ("Tires & Repairs", "Tire service and general repairs.", "car")],
                     WHY_LOCAL, ["Shop", "Service bay", "Engine work", "Tires", "Front office"]),
    "Contractor": C("Contracting", "fresh", "hammer", "ruler", "contractor",
                    ("Built right,", "built to last", ""), "takes on building and remodeling projects in",
                    [("Remodeling", "Kitchens, baths, and room updates.", "home"),
                     ("Additions", "More space for a growing household.", "ruler"),
                     ("Repairs", "Carpentry and general repairs.", "hammer"),
                     ("New Builds", "Garages, shops, and outbuildings.", "roof")],
                    WHY_LOCAL, ["Kitchen", "Framing", "Finished room", "Deck", "Job site"]),
    "Salon / Barber": C("Salon & Barber", "warm", "scissors", "sparkle", "salon",
                        ("Look good,", "feel great", ""), "offers hair and beauty services in",
                        [("Haircuts", "Cuts and styles for every look.", "scissors"),
                         ("Color", "Color, highlights, and touch-ups.", "sparkle"),
                         ("Styling", "Blowouts and event styling.", "star"),
                         ("[Placeholder service]", "Beard trims, nails, or other services if offered.", "heart")],
                        WHY_LOCAL, ["Chairs", "Styling", "Products", "Our team", "Front desk"],
                        cta2="Our services", contact_title="Book your visit"),
    "Cleaners": C("Cleaning", "fresh", "sparkle", "shirt", "cleaners",
                  ("Fresh, clean,", "and ready", ""), "provides cleaning services in",
                  [("Dry Cleaning", "Care for suits, dresses, and delicates.", "shirt"),
                   ("Laundry", "Wash and fold service.", "drop"),
                   ("Alterations", "Hems and repairs if offered.", "scissors"),
                   ("[Placeholder service]", "Additional services confirmed with the owner.", "sparkle")],
                  WHY_LOCAL, ["Counter", "Garments", "Machines", "Pressing", "Storefront"]),
    "Gym": C("Fitness", "bold", "dumbbell", "heart", "gym",
             ("Get strong.", "Stay strong", "."), "is a local gym in",
             [("Open Gym", "Weights and cardio equipment.", "dumbbell"),
              ("Training", "Personal training if offered.", "users"),
              ("Classes", "Group classes placeholder.", "heart"),
              ("Memberships", "Call for membership options.", "star")],
             WHY_LOCAL, ["Weights", "Cardio", "Classes", "Locker room", "Front desk"],
             cta2="Memberships", contact_title="Come check us out"),
    "Restaurant": C("Restaurant", "warm", "fork", "coffee", "restaurant",
                    ("Good food,", "good people", ""), "serves up food for locals and visitors in",
                    [("Dine In", "Sit down and enjoy a meal.", "fork"),
                     ("Takeout", "Call ahead and pick up.", "phone"),
                     ("[Menu highlight]", "Placeholder for a signature dish.", "star"),
                     ("[Menu highlight]", "Placeholder for a second favorite.", "coffee")],
                    WHY_LOCAL, ["Signature dish", "Dining room", "Kitchen", "Dessert", "Storefront"],
                    cta2="See the menu", services_title="On the menu", contact_title="Call ahead or stop in",
                    services_lead="Menu items are placeholders until the owner shares the real menu."),
}

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DAY_KEYS = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]


def parse_hours(raw):
    """Parse simple OSM opening_hours like 'Mo-Fr 08:00-17:00; Sa 09:00-12:00'. Returns rows or []."""
    if not raw:
        return []
    days = {}
    day_re = r"(?:Mo|Tu|We|Th|Fr|Sa|Su)"
    for part in raw.split(";"):
        part = part.strip()
        if not part:
            continue
        m = re.match(rf"^({day_re}(?:-{day_re})?(?:,{day_re}(?:-{day_re})?)*)\s+(.+)$", part)
        if m:
            spec, times = m.group(1), m.group(2)
        elif re.match(r"^\d{1,2}:\d{2}-\d{1,2}:\d{2}", part):
            spec, times = "Mo-Su", part
        else:
            return []
        idx = []
        for seg in spec.split(","):
            if "-" in seg:
                a, b = seg.split("-")
                i, j = DAY_KEYS.index(a), DAY_KEYS.index(b)
                idx += list(range(i, j + 1)) if i <= j else list(range(i, 7)) + list(range(0, j + 1))
            else:
                idx.append(DAY_KEYS.index(seg))
        label = "Closed" if times.strip().lower() == "off" else fmt_times(times)
        if label is None:
            return []
        for i in idx:
            days[i] = label
    if not days:
        return []
    return [(DAY_NAMES[i], days.get(i, "Closed")) for i in range(7)]


def fmt_times(t):
    out = []
    for rng in t.split(","):
        m = re.match(r"^\s*(\d{1,2}):(\d{2})-(\d{1,2}):(\d{2})\s*$", rng)
        if not m:
            return None
        def f(h, mi):
            h = int(h) % 24
            ap = "am" if h < 12 else "pm"
            h12 = h % 12 or 12
            return f"{h12}{'' if mi == '00' else ':' + mi}{ap}"
        out.append(f"{f(m.group(1), m.group(2))} - {f(m.group(3), m.group(4))}")
    return ", ".join(out)


def fmt_phone(p):
    d = re.sub(r"\D", "", p.split(";")[0])
    if len(d) == 11 and d.startswith("1"):
        d = d[1:]
    if len(d) != 10:
        return p, "+" + d if d else ""
    return f"({d[:3]}) {d[3:6]}-{d[6:]}", f"+1{d}"


def short_name(name):
    name = re.sub(r"[,\s]+(LLC|L\.L\.C\.|Inc\.?|Ltd\.?|LTD|Co\.)$", "", name.strip(), flags=re.I).strip()
    if len(name) <= 32:
        return name
    name = re.split(r"\s[-|]\s|,|\(", name)[0].strip()
    return name if len(name) <= 32 else re.sub(r"\s+(and|&|-)$", "", name[:33].rsplit(" ", 1)[0])


def pick(lst, seed):
    return lst[int(hashlib.md5(seed.encode()).hexdigest(), 16) % len(lst)]


CA_PROVINCES = {"AB", "BC", "MB", "NB", "NL", "NS", "NT", "NU", "ON", "PE", "QC", "SK", "YT"}


def country_of(r):
    return "CA" if r["state"] in CA_PROVINCES else "US"


def lead_context(r):
    cat = CATS.get(r["category"], CATS["Contractor"])
    style_name = cat["style"]
    # rotate design style for same-category leads so neighbors look different
    alt = {"bold": ["bold", "fresh"], "clean": ["clean", "warm"], "classic": ["classic"],
           "warm": ["warm", "clean"], "fresh": ["fresh", "bold"]}[style_name]
    style_name = pick(alt, r["slug"] + "s")
    style = STYLES[style_name]
    palette = pick(PALETTES[style_name], r["slug"])
    phone_fmt, phone_tel = fmt_phone(r["phone"])
    rows = parse_hours(r.get("hours", ""))
    days_open = sum(1 for _, h in rows if h != "Closed")
    addr_line = r["address"].split(",")[0] if r["address"] and r["address"][0].isdigit() else ""
    b = dict(r, phone_fmt=phone_fmt, phone_tel=phone_tel, short_name=short_name(r["name"]),
             hours_rows=rows, days_open=days_open, address_line=addr_line,
             address=r["address"] if addr_line else "",
             hours_today="See hours below")
    ld = {"@context": "https://schema.org", "@type": "LocalBusiness", "name": r["name"],
          "telephone": phone_tel or r["phone"],
          "address": {"@type": "PostalAddress", "streetAddress": addr_line, "addressLocality": r["town"],
                      "addressRegion": r["state"], "addressCountry": country_of(r)},
          "url": f"{PAGES_BASE}/{r['slug']}/"}
    if r.get("lat"):
        ld["geo"] = {"@type": "GeoCoordinates", "latitude": float(r["lat"]), "longitude": float(r["lon"])}
    if rows:
        ld["openingHours"] = r["hours"]
    if r.get("facebook"):
        ld["sameAs"] = [r["facebook"]]
    jsonld = json.dumps(ld).replace("</", "<\\/")
    return dict(b=b, cat=cat, s=style, p=palette, icons=ICONS, icons_raw={k: v for k, v in ICONS_RAW.items()},
                jsonld=jsonld, agency=BUSINESS_NAME)


def outreach(r, demo_url, phone_fmt):
    short = short_name(r["name"])
    ca = country_of(r) == "CA"
    tld = ".ca" if ca else ".com"
    law = "CASL" if ca else "CAN-SPAM"
    if demo_url.startswith("http"):
        email = f"""Subject: I made a free website preview for {short}

Hi there,

My name is {OWNER_NAME} with {BUSINESS_NAME}. I help small-town businesses get online.

I noticed {r['name']} in {r['town']} doesn't have a website yet, so I put together a free preview of what yours could look like:

{demo_url}

It works on phones, and customers can tap to call you straight from the page. Right now it uses sample photos and text. If you like it, I can add your real photos, hours and services and put it live on your own {tld} address.

No cost to look and no obligation. Just reply if you'd like to talk or want any changes.

Thanks,
{OWNER_NAME}
{BUSINESS_NAME}
{MAILING_ADDRESS or f"[Your business mailing address - required by {law}]"}

If you'd rather not hear from me again, just reply "no thanks" and I'll take the preview down and won't email again."""
    else:
        email = f"""Subject: A website for {short}?

Hi there,

My name is {OWNER_NAME} with {BUSINESS_NAME}. I help small-town businesses get online.

I noticed {r['name']} in {r['town']} doesn't have a website yet. Would you be interested in having one?

If so, just reply and I'll send you a free preview of what your website could look like. It works on phones, and customers can tap to call you or get directions. If you like it, I can add your real photos, hours and services and put it on your own {tld} address.

No cost to look and no obligation. Just reply if you'd like to talk.

Thanks,
{OWNER_NAME}
{BUSINESS_NAME}
{MAILING_ADDRESS or f"[Your business mailing address - required by {law}]"}

If you'd rather not hear from me again, just reply "no thanks" and I won't email again."""
    messenger = (f"Hi! I'm {OWNER_NAME.split()[0]}, a web designer. I noticed {short} doesn't have a website yet. "
                 f"Would you be interested in having one? If so, I can show you a free preview first, no cost or obligation.")
    followup = (f"Great, thanks for getting back to me! Here's the free preview I made for {short}:\n{demo_url}\n\n"
                f"If you like it, I can add your own photos and hours and put it live on your own {tld} address. "
                f"Happy to answer any questions.\n- {OWNER_NAME}, {BUSINESS_NAME}")
    script = f"""Hi, is this {r['name']}? My name is {OWNER_NAME}, I'm a web designer with {BUSINESS_NAME}.
I'll be quick - I noticed you don't have a website yet. Would you be interested in having one?
[If yes] Great - I can put together a free preview for you to look at, no cost or obligation.
What's the best way to send you the link - Facebook Messenger, text, or email? [get permission]
If you like it, I can finish it with your photos and hours and put it on your own {tld}.
[If no] No problem at all - thanks for your time, have a great day."""
    return email, messenger, followup, script


def build(rows, env, force=False, host=False):
    site_t = env.get_template("site.html.j2")
    card_t = env.get_template("client.html.j2")
    built = []
    for r in rows:
        ctx = lead_context(r)
        # Drafts stay private; only clients who said yes get hosted on GitHub Pages.
        out_dir = os.path.join(DOCS_DIR if host else DRAFTS_DIR, r["slug"])
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(site_t.render(**ctx))
        if host:
            shutil.rmtree(os.path.join(DRAFTS_DIR, r["slug"]), ignore_errors=True)
        else:
            shutil.rmtree(os.path.join(DOCS_DIR, r["slug"]), ignore_errors=True)
        demo_url = f"{PAGES_BASE}/{r['slug']}/" if host else ""
        email, messenger, followup, script = outreach(r, demo_url or "[demo link - not hosted yet]", ctx["b"]["phone_fmt"])
        with open(os.path.join(CLIENTS_DIR, f"{r['slug']}.html"), "w", encoding="utf-8") as f:
            f.write(card_t.render(r=r, b=ctx["b"], demo_url=demo_url, style=ctx["s"]["name"],
                                  local_file="file:///" + os.path.join(out_dir, "index.html").replace("\\", "/").replace(" ", "%20"),
                                  email=email, messenger=messenger, followup=followup, script=script, ca=country_of(r) == "CA",
                                  agency=BUSINESS_NAME))
        if r["status"] in ("verified", "candidate"):
            r["status"] = "demo_built"
        r["demo_url"] = demo_url
        built.append(r)
        log(f"built {r['slug']} ({r['category']}, style={ctx['s']['name']})")
    return built


def has_card(r):
    return bool(r["slug"]) and os.path.exists(os.path.join(CLIENTS_DIR, f"{r['slug']}.html"))


def build_client_index(env, rows):
    t = env.get_template("clients_index.html.j2")
    drafts = {r["slug"] for r in rows if os.path.exists(os.path.join(DRAFTS_DIR, r["slug"], "index.html"))}
    if os.path.exists(os.path.join(DRAFTS_DIR, "_template", "index.html")):
        drafts.add("_template")
    with open(os.path.join(CLIENTS_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(t.render(rows=rows, drafts=drafts, agency=BUSINESS_NAME))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--slug", action="append")
    ap.add_argument("--force", action="store_true", help="rebuild even if a demo already exists")
    ap.add_argument("--rebuild-all", action="store_true", help="rebuild every lead that already has a demo")
    ap.add_argument("--host", action="store_true",
                    help="publish to docs/ (GitHub Pages); default builds a private draft in drafts/")
    ap.add_argument("--category", help="client index lists only this category, e.g. Plumber")
    ap.add_argument("--states", help="comma list; client index lists only these states/provinces")
    ap.add_argument("--fb-only", action="store_true", help="client index lists only leads with a checked Facebook page ([fb-ok] in notes)")
    a = ap.parse_args()

    env = Environment(loader=FileSystemLoader(TEMPLATES_DIR), autoescape=select_autoescape(["html", "j2"]))
    rows = read_leads()
    if a.slug:
        todo = [r for r in rows if r["slug"] in a.slug]
    elif a.rebuild_all:
        todo = [r for r in rows if r["demo_url"] or has_card(r)]
    else:
        todo = [r for r in rows if r["status"] == "verified" and (a.force or not r["demo_url"])][:a.top]
    if not todo:
        log("nothing to build (need leads with status=verified; run verify.py first)")
    build(todo, env, a.force, a.host)
    write_leads(rows)
    listed = [r for r in rows if (r["demo_url"] or has_card(r)) and (not a.fb_only or "[fb-ok]" in r["notes"])]
    if a.states:
        want = {s.strip().upper() for s in a.states.split(",")}
        listed = [r for r in listed if r["state"] in want]
    if a.category:
        listed = [r for r in listed if r["category"].lower() == a.category.lower()]
    build_client_index(env, listed)
    log(f"built {len(todo)} demo sites")


if __name__ == "__main__":
    main()
