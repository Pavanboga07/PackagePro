"""Resolve real Unsplash CDN URLs for missing cities.

1. Fetch https://unsplash.com/s/photos/<city> (server-rendered)
2. Extract photo page slug IDs (/photos/<slug>-<id>)
3. Resolve https://unsplash.com/photos/<id>/download -> Location (CDN URL)
4. Range-verify the CDN URL, normalize, merge into ps04_images.json
"""
import json
import re
import time
import urllib.request

MISSING = ["Jaisalmer", "Jodhpur", "Amritsar", "New Delhi", "Mumbai", "Kolkata",
           "Pondicherry", "Madurai", "Thanjavur", "Alleppey", "Munnar", "Wayanad",
           "Ooty", "Bengaluru", "Hyderabad", "Panaji", "Leh", "Srinagar", "Manali",
           "Shimla", "Rishikesh", "Gangtok", "Nainital", "Lucknow", "Pune",
           "Ahmedabad", "Bhuj", "Gokarna", "Visakhapatnam", "Doha"]

QUERIES = {  # better search terms where the city name alone is weak
    "New Delhi": "delhi india",
    "Bengaluru": "bangalore palace",
    "Mumbai": "mumbai gateway of india",
    "Panaji": "goa beach",
    "Visakhapatnam": "vizag beach",
    "Bhuj": "kutch gujarat",
    "Leh": "ladakh",
    "Gangtok": "sikkim monastery",
    "Rishikesh": "rishikesh ganges",
    "Doha": "doha qatar",
    "Pondicherry": "pondicherry",
    "Thanjavur": "thanjavur temple",
    "Madurai": "madurai meenakshi temple",
    "Munnar": "munnar tea plantation",
    "Alleppey": "alleppey houseboat",
    "Ooty": "ooty nilgiris",
    "Wayanad": "wayanad",
    "Amritsar": "amritsar golden temple",
    "Kolkata": "kolkata victoria",
    "Hyderabad": "hyderabad charminar",
    "Lucknow": "lucknow imambara",
    "Pune": "pune shaniwar wada",
    "Ahmedabad": "ahmedabad sabarmati",
    "Srinagar": "srinagar dal lake",
    "Manali": "manali himachal",
    "Shimla": "shimla mall road",
    "Nainital": "nainital lake",
    "Jodhpur": "jodhpur mehrangarh",
    "Jaisalmer": "jaisalmer fort",
    "Gokarna": "gokarna beach",
}

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
NOREDIR = urllib.request.build_opener(urllib.request.HTTPRedirectHandler_class()) if False else None

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

opener_nr = urllib.request.build_opener(NoRedirect)
opener = urllib.request.build_opener()


def get(url, timeout=12, no_redirect=False, rng=None):
    h = dict(UA)
    if rng:
        h["Range"] = f"bytes=0-{rng}"
    req = urllib.request.Request(url, headers=h)
    op = opener_nr if no_redirect else opener
    with op.open(req, timeout=timeout) as r:
        return r.status, dict(r.headers), (r.read(64) if rng else None)


def search_slugs(city, query):
    url = f"https://unsplash.com/s/photos/{urllib.parse.quote(query)}"
    try:
        status, _, _ = get(url, timeout=20)
        # need body: re-fetch via opener read
        req = urllib.request.Request(url, headers=UA)
        with opener.open(req, timeout=20) as r:
            html = r.read().decode("utf-8", "ignore")
    except Exception as e:
        print(f"  search failed: {e!r}")
        return []
    ids = []
    for m in re.finditer(r'/photos/([a-zA-Z0-9_-]+?)-([a-zA-Z0-9]{10,14})(?:[\"/?]|$)', html):
        pid = m.group(2)
        if pid not in ids:
            ids.append(pid)
    # fallback pattern: /photos/<id> bare (old-style links)
    for m in re.finditer(r'/photos/([a-zA-Z0-9_-]{10,14})(?:[\"/?]|$)', html):
        pid = m.group(1)
        if pid not in ids and not pid.startswith("images"):
            ids.append(pid)
    return ids[:6]


def resolve_cdn(pid):
    """unsplash.com/photos/<id>/download -> Location header (CDN url)."""
    url = f"https://unsplash.com/photos/{pid}/download?w=1200"
    try:
        req = urllib.request.Request(url, headers=UA)
        with opener_nr.open(req, timeout=12) as r:
            loc = r.headers.get("Location", "")
            if loc.startswith("https://images.unsplash.com/photo-"):
                return loc.split("?")[0]
    except urllib.error.HTTPError as e:
        if e.code in (301, 302, 303, 307, 308):
            loc = e.headers.get("Location", "")
            if loc.startswith("https://images.unsplash.com/photo-"):
                return loc.split("?")[0]
    except Exception:
        pass
    return None


def verify_cdn(base):
    url = f"{base}?auto=format&fit=crop&w=1200&q=70"
    try:
        status, headers, _ = get(url, rng=64)
        ok = status in (200, 206) and headers.get("Content-Type", "").startswith("image")
        return url if ok else None
    except Exception:
        return None


import urllib.parse, urllib.error

with open(r"D:\Package Pro\.qwen\tmp\ps04_images.json") as f:
    images = json.load(f)

found = {}
for city in MISSING:
    query = QUERIES.get(city, city.lower())
    print(f"[{city}] searching '{query}'...")
    slugs = search_slugs(city, query)
    if not slugs:
        print("  no slugs found")
        time.sleep(1.5)
        continue
    for pid in slugs[:4]:
        cdn = resolve_cdn(pid)
        if cdn:
            final = verify_cdn(cdn)
            if final:
                print(f"  OK {pid} -> {final}")
                found[city] = final
                break
        time.sleep(0.4)
    time.sleep(1.2)

images.update(found)
with open(r"D:\Package Pro\.qwen\tmp\ps04_images.json", "w") as f:
    json.dump(images, f, indent=2)

print(f"\nResolved {len(found)}/{len(MISSING)} missing cities")
print("Still missing:", [c for c in MISSING if c not in found])
print(f"Total image pool: {len(images)}")
