"""Geography utilities: distances, bearings, nearest neighbours."""
from __future__ import annotations
import math
from .validation import validate_latitude, validate_longitude

EARTH_RADIUS_KM = 6371.0088

def haversine_km(lat1, lon1, lat2, lon2):
    lat1, lon1 = validate_latitude(lat1), validate_longitude(lon1)
    lat2, lon2 = validate_latitude(lat2), validate_longitude(lon2)
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2 * EARTH_RADIUS_KM * math.asin(min(1.0, math.sqrt(a)))

def bearing_degrees(lat1, lon1, lat2, lon2):
    validate_latitude(lat1); validate_longitude(lon1); validate_latitude(lat2); validate_longitude(lon2)
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    x = math.sin(dl) * math.cos(p2)
    y = math.cos(p1)*math.sin(p2) - math.sin(p1)*math.cos(p2)*math.cos(dl)
    return (math.degrees(math.atan2(x, y)) + 360) % 360

def compass_point(bearing):
    points = ["N","NE","E","SE","S","SW","W","NW"]
    return points[int((float(bearing) % 360) / 45 + 0.5) % 8]

def distance_between_destinations(a, b):
    return haversine_km(a.latitude, a.longitude, b.latitude, b.longitude)

def nearest_destinations(origin, destinations, limit=5, max_km=None):
    rows = []
    for d in destinations:
        if d.id == origin.id:
            continue
        km = distance_between_destinations(origin, d)
        if max_km is not None and km > max_km:
            continue
        rows.append((km, d))
    rows.sort(key=lambda x: x[0])
    return [(d, round(km, 2)) for km, d in rows[:limit]]

def within_radius(lat, lon, destinations, radius_km):
    if radius_km <= 0:
        raise ValueError("radius_km must be > 0")
    return [d for d in destinations if haversine_km(lat, lon, d.latitude, d.longitude) <= radius_km]

def centroid(destinations):
    items = list(destinations)
    if not items:
        raise ValueError("centroid needs at least one destination")
    return (round(sum(d.latitude for d in items)/len(items), 6),
            round(sum(d.longitude for d in items)/len(items), 6))

def estimate_flight_hours(km, cruise_kmh=850.0):
    if km < 0: raise ValueError("km must be >= 0")
    if cruise_kmh <= 0: raise ValueError("cruise_kmh must be > 0")
    # 0.7h ground / climb overhead for any real flight
    return round(km / cruise_kmh + (0.7 if km > 0 else 0.0), 2)
