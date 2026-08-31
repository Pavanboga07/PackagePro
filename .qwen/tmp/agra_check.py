import sqlite3

con = sqlite3.connect(r"D:\Package Pro\Materials\data\PS-04.db")
cur = con.cursor()

print("=== Agra Heritage package header ===")
for r in cur.execute("""
SELECT package_id, name, theme, tier, duration_days, duration_nights, base_price, currency,
       min_group_size, max_group_size, languages_offered
FROM tour_packages WHERE name LIKE 'Agra Heritage%'"""):
    print(r)

print()
print("=== Its components ===")
for r in cur.execute("""
SELECT pc.day_index, pc.slot, pc.component_type, pc.title, pc.price_delta, pc.currency,
       pc.is_optional, pc.is_swappable, pc.swap_group
FROM package_components pc JOIN tour_packages tp ON tp.package_id = pc.package_id
WHERE tp.name LIKE 'Agra Heritage%'
ORDER BY pc.day_index, pc.slot"""):
    print(r)

print()
print("=== Hindi-speaking guides in Agra (active) ===")
for r in cur.execute("""
SELECT g.display_name, g.languages, g.specialisation, g.years_experience, g.rating, g.day_rate
FROM tour_guides g JOIN cities c ON c.city_id = g.city_id
WHERE c.name = 'Agra' AND g.languages LIKE '%hi%' AND g.status = 'active'
ORDER BY g.rating DESC"""):
    print(r)

print()
print("=== Guides in Agra speaking Tamil or any, for contrast ===")
for r in cur.execute("""
SELECT g.display_name, g.languages, g.specialisation, g.rating, g.day_rate
FROM tour_guides g JOIN cities c ON c.city_id = g.city_id
WHERE c.name = 'Agra' AND g.status = 'active'
ORDER BY g.rating DESC LIMIT 10"""):
    print(r)

print()
print("=== Guide availability window for top Agra guide, late Sept ===")
for r in cur.execute("""
SELECT g.display_name, ga.for_date, ga.is_available, ga.slots_available, ga.price_multiplier
FROM guide_availability ga JOIN tour_guides g ON g.guide_id = ga.guide_id
JOIN cities c ON c.city_id = g.city_id
WHERE c.name = 'Agra' AND ga.for_date BETWEEN '2026-09-24' AND '2026-09-30'
ORDER BY g.display_name, ga.for_date LIMIT 12"""):
    print(r)

print()
print("=== Hotels with XR scenes in Agra ===")
for r in cur.execute("""
SELECT h.name, h.property_type, h.star_rating, h.has_xr_scene
FROM hotels h JOIN cities c ON c.city_id = h.city_id
WHERE c.name = 'Agra' AND h.has_xr_scene = 1 LIMIT 5"""):
    print(r)

con.close()
