import sqlite3

con = sqlite3.connect(r"D:\Package Pro\Materials\data\PS-04.db")
cur = con.cursor()

print("=== Packages offered in Tamil, with cities ===")
for r in cur.execute("""
SELECT tp.name, tp.theme, tp.tier, tp.base_price, tp.currency, c.name AS city,
       tp.languages_offered
FROM tour_packages tp JOIN cities c ON c.city_id = tp.city_id
WHERE tp.languages_offered LIKE '%ta%'"""):
    print(r)

print()
print("=== Tamil-speaking guides in Tamil-heavy cities ===")
for r in cur.execute("""
SELECT g.display_name, c.name AS city, g.languages, g.specialisation,
       g.years_experience, g.rating, g.day_rate
FROM tour_guides g JOIN cities c ON c.city_id = g.city_id
WHERE g.languages LIKE '%ta%' AND g.status='active' AND c.name IN
      ('Thanjavur','Chennai','Madurai','Pondicherry')
ORDER BY g.rating DESC"""):
    print(r)

print()
print("=== Thanjavur heritage package header (if exists) ===")
for r in cur.execute("""
SELECT tp.package_id, tp.name, tp.theme, tp.tier, tp.duration_days, tp.base_price,
       tp.currency, tp.languages_offered
FROM tour_packages tp JOIN cities c ON c.city_id = tp.city_id
WHERE c.name = 'Thanjavur'"""):
    print(r)

print()
print("=== Availability for top Thanjavur guides, late Sept ===")
for r in cur.execute("""
SELECT g.display_name, ga.for_date, ga.is_available, ga.slots_available, ga.price_multiplier
FROM guide_availability ga JOIN tour_guides g ON g.guide_id = ga.guide_id
JOIN cities c ON c.city_id = g.city_id
WHERE c.name = 'Thanjavur' AND ga.for_date BETWEEN '2026-09-24' AND '2026-09-28'
ORDER BY g.display_name, ga.for_date LIMIT 12"""):
    print(r)

con.close()
