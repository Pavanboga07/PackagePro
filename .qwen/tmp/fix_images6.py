"""Round 6: fix the 11 tiny-URL cities + 3 missing, with real 429 backoff."""
import json
import re
import time
import urllib.request
import urllib.parse
import urllib.error

UA = {"User-Agent": "PackagePro-Hackathon/1.0 (educational project; hackathon build)"}
IMG_PATH = r"D:\Package Pro\.qwen\tmp\ps04_images.json"
SLEEP = 2.5          # between requests
BACKOFF = [8, 20, 40]


def verify(url, depth=0):
    if not url or depth > 2:
        return False
    req = urllib.request.Request(url, headers={**UA, "Range": "bytes=0-63"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            ok = (r.status in (200, 206)
                  and r.headers.get("Content-Type", "").startswith("image"))
            if ok:
                return True
            return False
    except urllib.error.HTTPError as e:
        if e.code == 429:
            wait = BACKOFF[min(depth, len(BACKOFF) - 1)]
            print(f"    429 hit; sleeping {wait}s")
            time.sleep(wait)
            return verify(url, depth + 1)
        return False
    except Exception:
        time.sleep(2)
        return verify(url, depth + 1)


def upscale(url):
    """60px thumb -> try larger sizes."""
    m = re.search(r"(/commons/thumb/[0-9a-f]/[0-9a-f]{2}/([^/]+)/)\d+px-(.+)$", url)
    if not m:
        return None
    prefix, _, fname = m.group(1), m.group(2), m.group(3)
    for w in (1280, 1024, 800):
        cand = f"https://upload.wikimedia.org/wikipedia{prefix}{w}px-{fname}"
        if verify(cand):
            return cand
    return None


def api_json(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in (429, 503):
                wait = BACKOFF[min(i, len(BACKOFF) - 1)]
                print(f"    api 429; sleeping {wait}s")
                time.sleep(wait)
            else:
                raise
        except Exception:
            time.sleep(3)
    raise RuntimeError(url[:90])


def pageimage_orig(title):
    url = ("https://en.wikipedia.org/w/api.php?action=query&format=json"
           "&prop=pageimages&piprop=original&redirects=1&titles="
           + urllib.parse.quote(title))
    d = api_json(url)
    for p in d.get("query", {}).get("pages", {}).values():
        src = p.get("original", {}).get("source")
        if src:
            return src
    return None


def commons_search(query):
    url = ("https://commons.wikimedia.org/w/api.php?action=query&format=json"
           "&generator=search&gsrnamespace=6&gsrlimit=10&gsrsearch="
           + urllib.parse.quote(query)
           + "&prop=imageinfo&iiprop=url|size|mime")
    d = api_json(url)
    out = []
    for p in d.get("query", {}).get("pages", {}).values():
        for ii in p.get("imageinfo", []):
            out.append((ii.get("url"), ii.get("width", 0),
                        ii.get("height", 0), ii.get("mime", "")))
    return out


def orig_to_thumb(url, w=1280):
    m = re.search(r"/commons/([0-9a-f])/([0-9a-f]{2})/([^/]+)$", url)
    if not m:
        return None
    a, ab, fname = m.groups()
    for ww in (w, 1024, 800):
        cand = (f"https://upload.wikimedia.org/wikipedia/commons/thumb/"
                f"{a}/{ab}/{fname}/{ww}px-{fname}")
        if verify(cand):
            return cand
    return None


with open(IMG_PATH) as f:
    images = json.load(f)

# --- fix tiny URLs ---
tiny = [k for k, v in images.items() if "wikimedia" in v and "60px-" in v]
print(f"Tiny-URL cities to fix: {tiny}")
for k in tiny:
    up = upscale(images[k])
    if up:
        images[k] = up
        print(f"[{k}] upscaled -> {up[:95]}")
    else:
        print(f"[{k}] upscale failed (kept tiny; app will fall back)")
    time.sleep(SLEEP)

# --- last 3 missing cities ---
LAST = {
    "Pondicherry": (["Puducherry (city)", "Promenade Beach"], "Puducherry French quarter"),
    "Leh": (["Leh Palace", "Thiksey Monastery", "Leh"], "Leh Ladakh landscape"),
    "Rishikesh": (["Rishikesh", "Lakshman Jhula", "Neelkanth Mahadev Temple"],
                  "Rishikesh Ganges evening"),
}
for city, (titles, search) in LAST.items():
    if city in images and "60px" not in images[city] and "unsplash" in images.get(city, ""):
        continue
    picked = None
    for t in titles:
        try:
            orig = pageimage_orig(t)
        except Exception as e:
            print(f"[{city}] pageimage('{t}') error {e}")
            time.sleep(SLEEP)
            continue
        if orig and "/commons/" in orig:
            thumb = orig_to_thumb(orig)
            if thumb:
                picked = thumb
                break
        time.sleep(SLEEP)
    if not picked:
        try:
            for url, w, h, mime in commons_search(search):
                if (mime in ("image/jpeg", "image/png") and w >= 900
                        and w >= h and w / max(h, 1) < 2.4):
                    thumb = orig_to_thumb(url)
                    if thumb:
                        picked = thumb
                        break
        except Exception as e:
            print(f"[{city}] commons error {e}")
    if picked:
        images[city] = picked
        print(f"[{city}] resolved -> {picked[:95]}")
    else:
        print(f"[{city}] STILL MISSING (theme fallback will cover it)")
    time.sleep(SLEEP)

with open(IMG_PATH, "w") as f:
    json.dump(images, f, indent=2)

tiny_left = [k for k, v in images.items() if "60px-" in v]
print(f"\nDone. Pool={len(images)}  tiny-left={tiny_left}")
print("missing cities:", [k for k in ["Pondicherry", "Leh", "Rishikesh"] if k not in images])
