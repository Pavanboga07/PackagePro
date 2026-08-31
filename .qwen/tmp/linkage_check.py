import sqlite3

con = sqlite3.connect(r"D:\Package Pro\Materials\data\PS-04.db")
cur = con.cursor()

print("=== hotel & guide components: entity linkage ===")
for r in cur.execute("""
SELECT component_type, entity_type, COUNT(*) FROM package_components
GROUP BY component_type, entity_type"""):
    print(r)

print()
print("=== sample hotel component -> hotel / room_type ===")
for r in cur.execute("""
SELECT pc.component_id, pc.title, pc.price_delta, pc.entity_type, pc.entity_id,
       h.name AS hotel_name, hrt.name AS room_name, hrt.base_rate
FROM package_components pc
LEFT JOIN hotels h ON h.hotel_id = pc.entity_id
LEFT JOIN hotel_room_types hrt ON hrt.room_type_id = pc.entity_id
WHERE pc.component_type = 'hotel' LIMIT 5"""):
    print(r)

print()
print("=== sample guide component -> guide ===")
for r in cur.execute("""
SELECT pc.component_id, pc.title, pc.slot, pc.price_delta, pc.entity_id,
       g.display_name, g.day_rate, g.half_day_rate
FROM package_components pc
LEFT JOIN tour_guides g ON g.guide_id = pc.entity_id
WHERE pc.component_type = 'guide' LIMIT 5"""):
    print(r)

print()
print("=== availability date range ===")
for r in cur.execute("""
SELECT MIN(for_date), MAX(for_date), COUNT(DISTINCT for_date) FROM guide_availability"""):
    print(r)

print()
print("=== room type rate range for one hotel ===")
for r in cur.execute("""
SELECT h.name, MIN(hrt.base_rate), MAX(hrt.base_rate), COUNT(*)
FROM hotel_room_types hrt JOIN hotels h ON h.hotel_id = hrt.hotel_id
GROUP BY h.hotel_id LIMIT 5"""):
    print(r)

print()
print("=== min room rate per hotel, top by star (Pondicherry) ===")
for r in cur.execute("""
SELECT h.name, h.star_rating, h.guest_score, MIN(hrt.base_rate) AS min_rate, h.has_xr_scene
FROM hotels h JOIN hotel_room_types hrt ON hrt.hotel_id = h.hotel_id
JOIN cities c ON c.city_id = h.city_id
WHERE c.name = 'Pondicherry'
GROUP BY h.hotel_id ORDER BY h.star_rating DESC LIMIT 8"""):
    print(r)

con.close()
