"""Round 4: Wikipedia pageimages API (canonical thumb URLs) + verbose debugging."""
import json
import time
import urllib.request
import urllib.parse
import urllib.error

UA = {"User-Agent": "PackagePro-Hackathon/1.0 (educational project)"}

MISSING = ["Jaisalmer", "Jodhpur", "Amritsar", "New Delhi", "Mumbai", "Kolkata",
           "Pondicherry", "Madurai", "Thanjavur", "Alleppey", "Munnar", "Wayanad",
           "Ooty", "Bengaluru", "Hyderabad", "Panaji", "Leh", "Srinagar", "Manali",
           "Shimla", "Rishikesh", "Gangtok", "Nainital", "Lucknow", "Pune",
           "Ahmedabad", "Bhuj", "Gokarna", "Visakhapatnam", "Doha"]

TITLES = {
    "New Delhi": "New Delhi", "Bengaluru": "Bangalore", "Mumbai": "Mumbai",
    "Panaji": "Panaji", "Gokarna": "Gokarna, Karnataka",
    "Visakhapatnam": "Visakhapatnam", "Bhuj": "Bhuj", "Leh": "Leh",
    "Gangtok": "Gangtok", "Rishikesh": "Rishikesh", "Srinagar": "Srinagar",
    "Nainital": "Nainital", "Pondicherry": "Puducherry",
    "Thanjavur": "Thanjavur", "Madurai": "Madurai", "Munnar": "Munnar",
    "Alleppey": "Alappuzha", "Ooty": "Ooty", "Wayanad": "Wayanad district",
    "Amritsar": "Amritsar", "Kolkata": "Kolkata", "Hyderabad": "Hyderabad, India",
    "Lucknow": "Lucknow", "Pune": "Pune", "Ahmedabad": "Ahmedabad",
    "Manali": "Manali, Himachal Pradesh", "Shimla": "Shimla",
    "Doha": "Doha", "Jodhpur": "Jodhpur", "Jaisalmer": "Jaisalmer",
}


def fetch_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))


def verify(url):
    if not url:
        return False
    req = urllib.request.Request(url, headers={**UA, "Range": "bytes=0-63"})
    try:
        with urllib.request.urlopen(req, timeout=12) as r:
            return (r.status in (200, 206)
                    and r.headers.get("Content-Type", "").startswith("image"))
    except Exception as e:
        return False


def pageimage_thumb(title):
    """Canonical thumb URL via pageimages API."""
    url = ("https://en.wikipedia.org/w/api.php?action=query&format=json"
           "&prop=pageimages&piprop=thumbnail|name&pithumbsize=1280&redirects=1&titles="
           + urllib.parse.quote(title))
    try:
        d = fetch_json(url)
        pages = d.get("query", {}).get("pages", {})
        for p in pages.values():
            t = p.get("thumbnail", {}).get("source")
            if t:
                return t
    except Exception:
        pass
    return None


found = {}
for city in MISSING:
    title = TITLES.get(city, city)
    thumb = pageimage_thumb(title)
    if thumb and verify(thumb):
        print(f"[{city}] OK {thumb[:110]}")
        found[city] = thumb
    else:
        print(f"[{city}] MISS (thumb={thumb})")
    time.sleep(0.4)

with open(r"D:\Package Pro\.qwen\tmp\ps04_images.json") as f:
    images = json.load(f)
images.update(found)
with open(r"D:\Package Pro\.qwen\tmp\ps04_images.json", "w") as f:
    json.dump(images, f, indent=2)

print(f"\nResolved {len(found)}/{len(MISSING)}")
print("Still missing:", [c for c in MISSING if c not in found])
print(f"Total pool: {len(images)}")
