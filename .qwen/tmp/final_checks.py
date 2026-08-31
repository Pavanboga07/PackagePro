import sqlite3

con = sqlite3.connect(r"D:\Package Pro\Materials\data\PS-04.db")
cur = con.cursor()

print("=== Swap groups with >1 alternative, by component_type ===")
for r in cur.execute("""
SELECT component_type, COUNT(*) AS multi_groups
FROM (SELECT swap_group, component_type, COUNT(*) c
      FROM package_components WHERE swap_group <> ''
      GROUP BY swap_group, component_type HAVING COUNT(*) > 1)
GROUP BY component_type"""):
    print(r)

print()
print("=== All swap groups, by component_type and size ===")
for r in cur.execute("""
SELECT component_type, group_size, COUNT(*) AS n_groups FROM (
  SELECT swap_group, component_type, COUNT(*) AS group_size
  FROM package_components WHERE swap_group <> ''
  GROUP BY swap_group, component_type)
GROUP BY component_type, group_size ORDER BY component_type, group_size"""):
    print(r)

print()
print("=== Hotels with XR scenes: count and top cities ===")
for r in cur.execute("""
SELECT COUNT(*) FROM hotels WHERE has_xr_scene = 1"""):
    print("total has_xr_scene:", r[0], "of", cur.execute("SELECT COUNT(*) FROM hotels").fetchone()[0])
for r in cur.execute("""
SELECT c.name, COUNT(*) AS xr_hotels
FROM hotels h JOIN cities c ON c.city_id = h.city_id
WHERE h.has_xr_scene = 1 GROUP BY c.name ORDER BY xr_hotels DESC LIMIT 8"""):
    print(r)

print()
print("=== Pondicherry Heritage package + components ===")
for r in cur.execute("""
SELECT package_id, name, theme, tier, base_price, currency, languages_offered
FROM tour_packages WHERE name LIKE 'Pondicherry Heritage%'"""):
    print(r)
for r in cur.execute("""
SELECT pc.day_index, pc.slot, pc.component_type, pc.title, pc.price_delta,
       pc.is_optional, pc.is_swappable, pc.swap_group
FROM package_components pc JOIN tour_packages tp ON tp.package_id = pc.package_id
WHERE tp.name LIKE 'Pondicherry Heritage%'
ORDER BY pc.day_index, pc.slot"""):
    print(r)

print()
print("=== hotel_media sample paths (is there a media pack?) ===")
for r in cur.execute("""
SELECT media_role, file_path, alt_text FROM hotel_media LIMIT 6"""):
    print(r)

print()
print("=== Optional vs mandatory components overall ===")
for r in cur.execute("""
SELECT component_type, SUM(is_optional) AS optional_n, COUNT(*) AS total
FROM package_components GROUP BY component_type ORDER BY total DESC"""):
    print(r)

print()
print("=== Swappable vs not, overall ===")
for r in cur.execute("""
SELECT is_swappable, COUNT(*) FROM package_components GROUP BY is_swappable"""):
    print(r)

con.close()
