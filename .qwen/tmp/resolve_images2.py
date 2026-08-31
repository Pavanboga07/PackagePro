"""Round 2: try Unsplash napi JSON endpoint with full browser headers."""
import json
import time
import urllib.request
import urllib.parse

MISSING = {
    "Jaisalmer": "jaisalmer fort", "Jodhpur": "jodhpur mehrangarh",
    "Amritsar": "amritsar golden temple", "New Delhi": "delhi india gate",
    "Mumbai": "mumbai gateway of india", "Kolkata": "kolkata victoria memorial",
    "Pondicherry": "pondicherry", "Madurai": "madurai meenakshi temple",
    "Thanjavur": "thanjavur temple", "Alleppey": "alleppey houseboat",
    "Munnar": "munnar tea plantation", "Wayanad": "wayanad waterfall",
    "Ooty": "ooty nilgiri hills", "Bengaluru": "bangalore palace",
    "Hyderabad": "hyderabad charminar", "Panaji": "goa beach palm",
    "Leh": "ladakh mountains", "Srinagar": "srinagar dal lake",
    "Manali": "manali himachal snow", "Shimla": "shimla hill station",
    "Rishikesh": "rishikesh ganges", "Gangtok": "sikkim monastery",
    "Nainital": "nainital lake", "Lucknow": "lucknow imambara",
    "Pune": "pune shaniwar wada", "Ahmedabad": "ahmedabad gujarat",
    "Bhuj": "kutch white rann", "Gokarna": "gokarna beach",
    "Visakhapatnam": "vizag beach", "Doha": "doha skyline",
}

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                   "AppleWebKit/537.36 (KHTML, like Gecko) "
                   "Chrome/128.0.0.0 Safari/537.36"),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://unsplash.com/",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
}


def napi_search(query):
    url = ("https://unsplash.com/napi/search/photos?query="
           + urllib.parse.quote(query) + "&per_page=8&orientation=landscape")
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))


def verify(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": HEADERS["User-Agent"], "Range": "bytes=0-63"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return (r.status in (200, 206)
                    and r.headers.get("Content-Type", "").startswith("image"))
    except Exception:
        return False


found = {}
for city, q in MISSING.items():
    try:
        data = napi_search(q)
        results = data.get("results", [])
        picked = None
        for item in results:
            raw = item.get("urls", {}).get("raw", "")
            if raw.startswith("https://images.unsplash.com/photo-"):
                candidate = (raw.split("?")[0]
                             + "?auto=format&fit=crop&w=1200&q=70")
                if verify(candidate):
                    picked = candidate
                    break
        if picked:
            print(f"[{city}] OK {picked}")
            found[city] = picked
        else:
            print(f"[{city}] no verified result ({len(results)} hits)")
    except Exception as e:
        print(f"[{city}] napi failed: {e!r}")
    time.sleep(1.0)

with open(r"D:\Package Pro\.qwen\tmp\ps04_images.json") as f:
    images = json.load(f)
images.update(found)
with open(r"D:\Package Pro\.qwen\tmp\ps04_images.json", "w") as f:
    json.dump(images, f, indent=2)

print(f"\nResolved {len(found)}/{len(MISSING)}")
print("Still missing:", [c for c in MISSING if c not in found])
print(f"Total pool: {len(images)}")
