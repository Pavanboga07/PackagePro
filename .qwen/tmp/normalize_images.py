"""Normalize all Wikimedia URLs to 1280px thumbs + fix last 3 cities."""
import json
import re
import time
import urllib.request
import urllib.parse
import urllib.error

UA = {"User-Agent": "PackagePro-Hackathon/1.0 (educational project; hackathon build)"}
IMG_PATH = r"D:\Package Pro\.qwen\tmp\ps04_images.json"


def verify(url):
    if not url:
        return False
    req = urllib.request.Request(url, headers={**UA, "Range": "bytes=0-63"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return (r.status in (200, 206)
                    and r.headers.get("Content-Type", "").startswith("image"))
    except Exception:
        return False


def candidates(url):
    """All plausible thumb sizes for a wikimedia URL, descending."""
    m = re.search(r"/commons/thumb/([0-9a-f])/([0-9a-f]{2})/([^/]+)/\d+px-(.+)$", url)
    if m:
        a, ab, fname = m.group(1), m.group(2), m.group(3)
        base = f"https://upload.wikimedia.org/wikipedia/commons/thumb/{a}/{ab}/{fname}"
        return [f"{base}/{w}px-{fname}" for w in (1280, 1024, 800, 640)]
    m = re.search(r"/commons/([0-9a-f])/([0-9a-f]{2})/([^/]+)$", url)
    if m:
        a, ab, fname = m.group(1), m.group(2), m.group(3)
        base = f"https://upload.wikimedia.org/wikipedia/commons/thumb/{a}/{ab}/{fname}"
        return [f"{base}/{w}px-{fname}" for w in (1280, 1024, 800, 640)] + [url]
    return [url]


def best(url):
    for c in candidates(url):
        if verify(c):
            return c
    return None


with open(IMG_PATH) as f:
    images = json.load(f)

normalized = {}
problems = []
for key, url in images.items():
    if "wikimedia.org" not in url:
        normalized[key] = url
        continue
    b = best(url)
    if b:
        normalized[key] = b
    else:
        problems.append(key)
        normalized[key] = url
    time.sleep(0.25)

print(f"Normalized {len(normalized)} entries; problems: {problems}")

# ---- last 3 cities ----
def api_json(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in (429, 503):
                time.sleep(5 * (i + 1))
            else:
                raise
        except Exception:
            time.sleep(3)
    raise RuntimeError(url[:80])


def pageimage(title):
    url = ("https://en.wikipedia.org/w/api.php?action=query&format=json"
           "&prop=pageimages&piprop=original&redirects=1&titles="
           + urllib.parse.quote(title))
    d = api_json(url)
    for p in d.get("query", {}).get("pages", {}).values():
        return p.get("original", {}).get("source")
    return None


def commons(query):
    url = ("https://commons.wikimedia.org/w/api.php?action=query&format=json"
           "&generator=search&gsrnamespace=6&gsrlimit=10&gsrsearch="
           + urllib.parse.quote(query)
           + "&prop=imageinfo&iiprop=url|size|mime")
    d = api_json(url)
    out = []
    for p in d.get("query", {}).get("pages", {}).values():
        for ii in p.get("imageinfo", []):
            out.append((ii.get("url"), ii.get("width", 0), ii.get("height", 0),
                        ii.get("mime", "")))
    return out


LAST3 = {
    "Pondicherry": ["Puducherry (city)", "Promenade Beach, Puducherry"],
    "Leh": ["Leh Palace", "Thiksey Monastery"],
    "Rishikesh": ["Rishikesh", "Lakshman Jhula"],
}
SEARCHES = {
    "Pondicherry": "Puducherry promenade beach",
    "Leh": "Leh Ladakh town",
    "Rishikesh": "Rishikesh Ganges Lakshman Jhula",
}

for city, titles in LAST3.items():
    picked = None
    for t in titles:
        try:
            orig = pageimage(t)
        except Exception as e:
            print(f"[{city}] pageimage('{t}') failed: {e}")
            time.sleep(3)
            continue
        if orig:
            b = best(orig) if "/commons/" in orig else None
            if b:
                picked = b
                break
        time.sleep(1.5)
    if not picked:
        for url, w, h, mime in commons(SEARCHES[city]):
            if mime in ("image/jpeg", "image/png") and w >= 900 and w >= h and w / max(h, 1) < 2.4:
                b = best(url)
                if b:
                    picked = b
                    break
        time.sleep(1)
    if picked:
        print(f"[{city}] OK {picked[:100]}")
        normalized[city] = picked
    else:
        print(f"[{city}] STILL MISSING — will fall back to theme image")

with open(IMG_PATH, "w") as f:
    json.dump(normalized, f, indent=2)

print(f"\nFinal pool: {len(normalized)} entries")
