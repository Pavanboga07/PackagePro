"""Round 3: resolve city images via Wikipedia REST API + Commons search.

For each missing city:
  1. en.wikipedia.org/api/rest_v1/page/summary/<City> -> originalimage
  2. If missing/svg/portrait -> Commons search API for a landscape photo
  3. Build a 1200px thumb URL on upload.wikimedia.org, verify via range GET.
"""
import json
import time
import urllib.request
import urllib.parse

MISSING = ["Jaisalmer", "Jodhpur", "Amritsar", "New Delhi", "Mumbai", "Kolkata",
           "Pondicherry", "Madurai", "Thanjavur", "Alleppey", "Munnar", "Wayanad",
           "Ooty", "Bengaluru", "Hyderabad", "Panaji", "Leh", "Srinagar", "Manali",
           "Shimla", "Rishikesh", "Gangtok", "Nainital", "Lucknow", "Pune",
           "Ahmedabad", "Bhuj", "Gokarna", "Visakhapatnam", "Doha"]

QUERIES = {
    "New Delhi": ("New Delhi", "India Gate Delhi"),
    "Bengaluru": ("Bangalore", "Bangalore Palace"),
    "Mumbai": ("Mumbai", "Gateway of India Mumbai"),
    "Panaji": ("Panaji", "Palolem Beach Goa"),
    "Gokarna": ("Gokarna", "Gokarna beach Karnataka"),
    "Visakhapatnam": ("Visakhapatnam", "Visakhapatnam beach"),
    "Bhuj": ("Bhuj", "Rann of Kutch"),
    "Leh": ("Leh", "Thiksey Monastery Ladakh"),
    "Gangtok": ("Gangtok", "Rumtek Monastery"),
    "Rishikesh": ("Rishikesh", "Lakshman Jhula Rishikesh"),
    "Srinagar": ("Srinagar", "Dal Lake Shikara"),
    "Nainital": ("Nainital", "Nainital Lake"),
    "Pondicherry": ("Puducherry", "Puducherry promenade"),
    "Thanjavur": ("Thanjavur", "Brihadeeswarar Temple"),
    "Madurai": ("Madurai", "Meenakshi Amman Temple gopuram"),
    "Munnar": ("Munnar", "Munnar tea plantation"),
    "Alleppey": ("Alappuzha", "Alappuzha houseboat"),
    "Ooty": ("Ooty", "Ooty Nilgiri Mountain Railway"),
    "Wayanad": ("Wayanad", "Wayanad landscape"),
    "Amritsar": ("Amritsar", "Golden Temple Amritsar"),
    "Kolkata": ("Kolkata", "Victoria Memorial Kolkata"),
    "Hyderabad": ("Hyderabad", "Charminar Hyderabad"),
    "Lucknow": ("Lucknow", "Bara Imambara Lucknow"),
    "Pune": ("Pune", "Shaniwar Wada"),
    "Ahmedabad": ("Ahmedabad", "Sabarmati Riverfront"),
    "Manali": ("Manali", "Solang Valley Manali"),
    "Shimla": ("Shimla", "Shimla Mall Road"),
    "Doha": ("Doha", "Doha Corniche skyline"),
    "Jodhpur": ("Jodhpur", "Mehrangarh Fort"),
    "Jaisalmer": ("Jaisalmer", "Jaisalmer Fort"),
}

UA = {"User-Agent": "PackagePro-Hackathon/1.0 (educational project; contact: team@example.com)"}


def fetch_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))


def summary_image(page):
    try:
        d = fetch_json("https://en.wikipedia.org/api/rest_v1/page/summary/"
                       + urllib.parse.quote(page.replace(" ", "_")))
        img = d.get("originalimage", {})
        return img.get("source"), img.get("width", 0), img.get("height", 0)
    except Exception:
        return None, 0, 0


def commons_search(query):
    """Return list of (url, w, h, mime) landscape photos from Commons."""
    try:
        d = fetch_json(
            "https://commons.wikimedia.org/w/api.php?action=query&format=json"
            "&generator=search&gsrnamespace=6&gsrlimit=8&gsrsearch="
            + urllib.parse.quote(query)
            + "&prop=imageinfo&iiprop=url|size|mime")
        out = []
        for p in d.get("query", {}).get("pages", {}).values():
            for ii in p.get("imageinfo", []):
                out.append((ii.get("url"), ii.get("width", 0),
                            ii.get("height", 0), ii.get("mime", "")))
        return out
    except Exception:
        return []


def to_thumb(url, w=1200):
    """upload.wikimedia.org .../commons/<a>/<ab>/<file> -> .../thumb/<a>/<ab>/<file>/<w>px-<file>"""
    marker = "/commons/"
    i = url.find(marker)
    if i == -1 or "/thumb/" in url:
        return None
    base = url[i:]                      # /commons/a/ab/File.jpg
    fname = base.rsplit("/", 1)[-1]
    return f"https://upload.wikimedia.org/wikipedia/commons/thumb{base[9:]}/{w}px-{fname}"


def verify(url):
    if not url:
        return False
    req = urllib.request.Request(url, headers={**UA, "Range": "bytes=0-63"})
    try:
        with urllib.request.urlopen(req, timeout=12) as r:
            return (r.status in (200, 206)
                    and r.headers.get("Content-Type", "").startswith("image"))
    except Exception:
        return False


def good_shape(w, h, mime):
    return (mime in ("image/jpeg", "image/png")
            and w >= 900 and w >= h            # landscape, big enough
            and w / max(h, 1) < 2.4)           # not a silly panorama strip


found = {}
for city in MISSING:
    page, query = QUERIES.get(city, (city, city))
    picked = None

    src, w, h = summary_image(page)
    if src:
        mime = "image/jpeg" if ".jpg" in src.lower() else (
            "image/png" if ".png" in src.lower() else "image/svg+xml")
        if good_shape(w, h, mime):
            cand = to_thumb(src) if "/commons/" in src else src
            picked = cand if verify(cand) else None

    if not picked:
        for url, w, h, mime in commons_search(query):
            if not good_shape(w, h, mime):
                continue
            cand = to_thumb(url) if "/commons/" in url else url
            if verify(cand):
                picked = cand
                break

    if picked:
        print(f"[{city}] OK {picked}")
        found[city] = picked
    else:
        print(f"[{city}] MISS")
    time.sleep(0.6)

with open(r"D:\Package Pro\.qwen\tmp\ps04_images.json") as f:
    images = json.load(f)
images.update(found)
with open(r"D:\Package Pro\.qwen\tmp\ps04_images.json", "w") as f:
    json.dump(images, f, indent=2)

print(f"\nResolved {len(found)}/{len(MISSING)}")
print("Still missing:", [c for c in MISSING if c not in found])
print(f"Total pool: {len(images)}")
