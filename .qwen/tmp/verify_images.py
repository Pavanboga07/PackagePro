"""Verify candidate Unsplash CDN URLs with lightweight range requests.

Survivors get written to ps04_images.json: {key: url}
Keys are city names or "theme:<name>" for theme fallbacks.
"""
import json
import urllib.request

U = "https://images.unsplash.com/photo-{}?auto=format&fit=crop&w=1200&q=70"

CANDIDATES = {
    # --- city-specific (key = city name) ---
    "Agra": "1524492412937-b28074a5d7da",              # Taj Mahal
    "Jaipur": "1477587458883-47145ed94245",            # Hawa Mahal
    "Udaipur": "1599661046289-e31897846e41",           # Lake Palace
    "Jaisalmer": "1547744259-aba7c5a3510b",            # fort/desert?
    "Jodhpur": "1539650117939-689638ce5ea4",           # blue city
    "Varanasi": "1561361513-2d000a50f0dc",             # ghats
    "Amritsar": "1588438397936-fbb62fed4c1e",          # Golden Temple
    "New Delhi": "1587474260586-6e496e00214e",         # India Gate
    "Mumbai": "1570161666651-e0cef1c5e1aa",            # Gateway of India?
    "Kolkata": "1512319556546-25c5e1f7fc73",           # Victoria Memorial?
    "Chennai": "1582510003544-4d00b7f74220",           # temple gopuram
    "Pondicherry": "1585509153812-5b1f3d1d0d1f",       # (probe)
    "Madurai": "1585509153812-5b1f3d1d0d1f",           # (probe, dedup)
    "Thanjavur": "1585509153812-5b1f3d1d0d1f",         # (probe, dedup)
    "Kochi": "1593693411515-c20261bcad6e",             # Kerala boats
    "Alleppey": "1602216056096-3b401385e2c3",          # houseboat
    "Munnar": "1586861635167-e41234eb32e0",            # tea estates
    "Wayanad": "1586861635167-e41234eb32e0",           # tea/green
    "Ooty": "1586861635167-e41234eb32e0",              # hills (dedup)
    "Bengaluru": "1596178060810-72660ee8d4c0",         # palace/garden
    "Hyderabad": "1595000879203-3ed5bb9b2a1d",         # Charminar?
    "Mysuru": "1585951237318-9ea5e175b891",            # Mysore Palace
    "Hampi": "1585951237318-9ea5e175b891",             # ruins (probe)
    "Panaji": "1512310194230-10d1fff8d515",            # Goa beach
    "Leh": "1591018653367-7ac1a1b0e5b9",               # Ladakh monastery
    "Srinagar": "1590122789406-75157b83bb0d",          # Dal Lake (probe)
    "Manali": "1516058575735-399a011dca3e",            # Himalayas
    "Shimla": "1516058575735-399a011dca3e",            # Himalayas (dedup)
    "Rishikesh": "1591018653367-7ac1a1b0e5b9",         # (probe dedup)
    "Darjeeling": "1517093157656-b9eccef91cb1",        # tea + Kanchenjunga?
    "Gangtok": "1516058575735-399a011dca3e",           # (dedup)
    "Nainital": "1590122789406-75157b83bb0d",          # lake (probe)
    "Lucknow": "1595000879203-3ed5bb9b2a1d",           # (probe dedup)
    "Aurangabad": "1582510003544-4d00b7f74220",        # (probe dedup)
    "Pune": "1596178060810-72660ee8d4c0",              # (probe dedup)
    "Ahmedabad": "1596178060810-72660ee8d4c0",         # (probe dedup)
    "Bhuj": "1547744259-aba7c5a3510b",                 # (probe dedup)
    "Bhubaneswar": "1582510003544-4d00b7f74220",       # temple (probe)
    "Puri": "1582510003544-4d00b7f74220",              # (probe dedup)
    "Gokarna": "1512310194230-10d1fff8d515",           # beach (probe)
    "Tirupati": "1582510003544-4d00b7f74220",          # temple (probe)
    "Visakhapatnam": "1512310194230-10d1fff8d515",     # beach (probe)
    "Thiruvananthapuram": "1593693411515-c20261bcad6e",# (probe dedup)
    "Shillong": "1517093157656-b9eccef91cb1",          # (probe dedup)
    "Guwahati": "1517093157656-b9eccef91cb1",          # (probe dedup)
    "Bangkok": "1508009603885-50cf7c579365",           # temple
    "Kuala Lumpur": "1538428494232-9c0d8a3ab403",      # Petronas (probe)
    "Singapore": "1525625293386-3f8f99389edd",         # Marina Bay
    "Dubai": "1512453979798-5ea266f8880c",             # skyline
    "Abu Dhabi": "1546412414-e1885259563a",            # mosque (probe)
    "Doha": "1579647443263-a128315d5c88",              # Doha (probe)
    "Kathmandu": "1544735716-392fe2489ffa",            # Boudhanath (probe)
    "Pokhara": "1544735716-392fe2489ffa",              # (probe dedup)
    "Colombo": "1566296314736-6eaac1ca0cb9",           # Sri Lanka (probe)
    "Kandy": "1566296314736-6eaac1ca0cb9",             # (probe dedup)
    "Bali": "1537996194471-e657df975ab4",              # temple
    "Male": "1514282401047-d79a71a590e8",              # Maldives
    "Kyoto": "1493976040374-85c8e12f0c0e",             # torii gates
    "Zurich": "1530122037265-a5f1f91d3b99",            # Alps (probe)
    "Thimphu": "1544735716-392fe2489ffa",              # (probe dedup)

    # --- theme fallbacks (key = theme:<name>) ---
    "theme:heritage": "1524492412937-b28074a5d7da",
    "theme:honeymoon": "1518548419970-58e3b4079ab2",   # sunset couple (probe)
    "theme:wildlife": "1441974231531-c6227db76b6e",    # forest
    "theme:adventure": "1506905925346-21bda4d32df4",   # mountains
    "theme:family": "1507525428034-b723cf961d3e",      # beach
    "theme:wellness": "1544367567-0f2fcb009e0b",       # yoga
    "theme:pilgrimage": "1548013146-72479768bada",     # temple (probe)
    "theme:food_trail": "1504674900247-0877df9cc836",  # food
}


def check(photo_id: str) -> tuple[bool, str]:
    url = U.format(photo_id)
    req = urllib.request.Request(url, method="GET", headers={
        "User-Agent": "Mozilla/5.0",
        "Range": "bytes=0-255",
    })
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            code = resp.status
            ctype = resp.headers.get("Content-Type", "")
            ok = code in (200, 206) and ctype.startswith("image")
            return ok, f"{code} {ctype}"
    except Exception as e:
        return False, repr(e)[:80]


results = {}
statuses = []
for key, pid in CANDIDATES.items():
    ok, note = check(pid)
    statuses.append((key, pid, ok, note))
    if ok:
        results[key] = U.format(pid)

print(f"{'KEY':<28} {'PHOTO-ID':<26} OK  NOTE")
for key, pid, ok, note in statuses:
    print(f"{key:<28} {pid:<26} {'Y' if ok else 'N'}   {note}")

print(f"\n{len(results)}/{len(CANDIDATES)} verified")
with open(r"D:\Package Pro\.qwen\tmp\ps04_images.json", "w") as f:
    json.dump(results, f, indent=2)
print("saved -> ps04_images.json")
