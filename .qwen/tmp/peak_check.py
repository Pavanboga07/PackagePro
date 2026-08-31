import sqlite3

con = sqlite3.connect(r"D:\Package Pro\Materials\data\PS-04.db")
cur = con.cursor()

print("Pondicherry guides on 2026-09-23:")
for r in cur.execute("""
SELECT g.display_name, ga.is_available, ga.slots_available, ga.price_multiplier
FROM guide_availability ga JOIN tour_guides g ON g.guide_id = ga.guide_id
JOIN cities c ON c.city_id = g.city_id
WHERE c.name='Pondicherry' AND ga.for_date='2026-09-23'"""):
    print(r)

print()
print("Peak dates (multiplier > 1) among Pondicherry guides:")
for r in cur.execute("""
SELECT ga.for_date, ga.price_multiplier, COUNT(*)
FROM guide_availability ga JOIN tour_guides g ON g.guide_id=ga.guide_id
JOIN cities c ON c.city_id=g.city_id
WHERE c.name='Pondicherry' AND ga.price_multiplier > 1
GROUP BY ga.for_date, ga.price_multiplier ORDER BY ga.for_date"""):
    print(r)

con.close()
