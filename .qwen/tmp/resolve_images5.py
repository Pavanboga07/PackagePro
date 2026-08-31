"""Round 5: robust Wikipedia image resolution with backoff + size fallback."""
import json
import time
import urllib.request
import urllib.parse
import urllib.error

UA = {"User-Agent": "PackagePro-Hackathon/1.0 (educational project; hackathon build)"}

MISSING = ["Pondicherry", "Thanjavur", "Alleppey", "Munnar", "Wayanad", "Ooty",
           "Bengaluru", "Hyderabad", "Panaji", "Leh", "Srinagar", "Manali",
           "Shimla", "Rishikesh", "Gangtok", "Nainital", "Lucknow", "Pune",
           "Ahmedabad", "Bhuj", "Gokarna", "Visakhapatnam", "Doha"]

TITLES = {
    "Pondicherry": "Puducherry", "Thanjavur": "Thanjavur",
    "Alleppey": "Alappuzha", "Munnar": "Munnar", "Wayanad": "Wayanad district",
    "Ooty": "Ooty", "Bengaluru": "Bangalore", "Hyderabad": "Hyderabad, India",
    "Panaji": "Panaji", "Leh": "Leh", "Srinagar": "Srinagar",
    "Manali": "Manali, Himachal Pradesh", "Shimla": "Shimla",
    "Rishikesh": "Rishikesh", "Gangtok": "Gangtok", "Nainital": "Nainital",
    "Lucknow": "Lucknow", "Pune": "Pune", "Ahmedabad": "Ahmedabad",
    "Bhuj": "Bhuj", "Gokarna": "Gokarna, Karnataka",
    "Visakhapatnam": "Visakhapatnam", "Doha": "Doha",
}


def fetch_json(url, tries=3):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}"
            if e.code in (429, 503):
                time.sleep(3 * (i + 1))
            else:
                break
        except Exception as e:
            last = repr(e)[:60]
            time.sleep(2)
    raise RuntimeError(f"fetch failed: {url[:80]} ({last})")


def verify(url):
    if not url:
        return False
    req = urllib.request.Request(url, headers={**UA, "Range": "bytes=0-63"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return (r.status in (200, 206)
                    and r.headers.get("Content-Type", "").startswith("image"))
    except urllib.error.HTTPError as e:
        return False
    except Exception:
        return False


def clean(url):
    return url.split("?")[0] if url else url


def pageimages(title):
    """Return (thumb_urls_descending, original_url)."""
    url = ("https://en.wikipedia.org/w/api.php?action=query&format=json"
           "&prop=pageimages&piprop=thumbnail|original&redirects=1&titles="
           + urllib.parse.quote(title))
    d = fetch_json(url)
    for p in d.get("query", {}).get("pages", {}).values():
        thumb = clean(p.get("thumbnail", {}).get("source"))
        orig = clean(p.get("original", {}).get("source"))
        cands = []
        if thumb:
            for w in (1280, 1024, 800, 640, 480):
                cands.append(thumb.replace("/1280px-", f"/{w}px-")
                             if "1280px" in thumb else None)
            cands = [thumb] + [c for c in cands if c and c != thumb]
        if orig:
            cands.append(orig)
        return cands, orig
    return [], None


found = {}
errors = {}
for city in MISSING:
    title = TITLES.get(city, city)
    try:
        cands, orig = pageimages(title)
    except RuntimeError as e:
        print(f"[{city}] API error: {e}")
        errors[city] = str(e)
        time.sleep(4)
        continue
    picked = None
    for c in cands:
        if verify(c):
            picked = c
            break
    if picked:
        print(f"[{city}] OK {picked[:100]}")
        found[city] = picked
    else:
        print(f"[{city}] MISS cands={len(cands)} orig={bool(orig)}")
    time.sleep(1.5)

with open(r"D:\Package Pro\.qwen\tmp\ps04_images.json") as f:
    images = json.load(f)
# also clean utm params from previously saved entries
images = {k: clean(v) for k, v in images.items()}
images.update(found)
with open(r"D:\Package Pro\.qwen\tmp\ps04_images.json", "w") as f:
    json.dump(images, f, indent=2)

print(f"\nResolved {len(found)}/{len(MISSING)}")
print("Still missing:", [c for c in MISSING if c not in found])
print(f"Total pool: {len(images)}")
