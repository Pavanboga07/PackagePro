import json
import sqlite3

DB = r"D:\Package Pro\Materials\data\PS-04.db"
OUT = r"D:\Package Pro\.qwen\tmp\ps04_seeds.json"

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
cur = con.cursor()

tables = [r[0] for r in cur.execute(
    "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
print("TABLES:", tables)

for t in ["tour_packages", "package_components", "hotels", "tour_guides",
          "guide_availability", "cities"]:
    cols = [r[1] for r in cur.execute(f"PRAGMA table_info({t})")]
    print(f"\n{t}: {cols}")

DUMP = ["cities", "tour_packages", "package_components", "hotels",
        "tour_guides", "guide_availability"]
# also dump these if they exist (enrichment tables)
OPTIONAL = ["points_of_interest", "hotel_room_types", "xr_scenes", "hotel_media"]
for t in OPTIONAL:
    if t in tables:
        DUMP.append(t)

seeds = {}
for t in DUMP:
    rows = [dict(r) for r in cur.execute(f"SELECT * FROM {t}")]
    seeds[t] = rows
    print(f"dumped {t}: {len(rows)} rows")

# additional info for image mapping: distinct cities with package counts
print("\nCity package counts:")
for r in cur.execute("""
SELECT c.name, c.country_code, COUNT(tp.package_id) AS pkgs
FROM cities c JOIN tour_packages tp ON tp.city_id = c.city_id
GROUP BY c.city_id ORDER BY pkgs DESC"""):
    print(dict(r))

print("\nThemes:", [dict(r) for r in cur.execute(
    "SELECT theme, COUNT(*) n FROM tour_packages GROUP BY theme ORDER BY n DESC")])

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(seeds, f, ensure_ascii=False, separators=(",", ":"))

import os
print(f"\nWrote {OUT}: {os.path.getsize(OUT)/1024:.0f} KB")
con.close()
