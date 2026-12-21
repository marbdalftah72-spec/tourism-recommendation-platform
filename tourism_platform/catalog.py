"""In-memory catalog of destinations, attractions, hotels and activities."""
from __future__ import annotations
from collections import Counter
from .models import Destination, Attraction, Hotel, Activity

class Catalog:
    def __init__(self):
        self.destinations = {}
        self.attractions = {}
        self.hotels = {}
        self.activities = {}

    # --- destinations ---
    def add_destination(self, dest):
        if not isinstance(dest, Destination):
            raise TypeError("expected Destination")
        if dest.id in self.destinations:
            raise ValueError(f"duplicate destination id: {dest.id}")
        self.destinations[dest.id] = dest
        return dest
    def get_destination(self, dest_id):
        try: return self.destinations[dest_id]
        except KeyError: raise KeyError(f"unknown destination: {dest_id}") from None
    def has_destination(self, dest_id): return dest_id in self.destinations
    def remove_destination(self, dest_id):
        self.get_destination(dest_id)
        del self.destinations[dest_id]
        for store in (self.attractions, self.hotels, self.activities):
            for key in [k for k,v in store.items() if v.destination_id == dest_id]:
                del store[key]
    def list_destinations(self, sort_by="rating"):
        items = list(self.destinations.values())
        keys = {"rating": lambda d: -d.rating, "name": lambda d: d.name.lower(),
                "cost": lambda d: d.avg_cost_per_day, "safety": lambda d: -d.safety,
                "crowd": lambda d: d.crowd_level}
        if sort_by not in keys: raise ValueError(f"unknown sort_by: {sort_by}")
        return sorted(items, key=keys[sort_by])

    # --- child entities ---
    def _add_child(self, store, item, kind):
        if item.id in store: raise ValueError(f"duplicate {kind} id: {item.id}")
        if item.destination_id not in self.destinations:
            raise ValueError(f"{kind} references unknown destination: {item.destination_id}")
        store[item.id] = item; return item
    def add_attraction(self, item): return self._add_child(self.attractions, item, "attraction")
    def add_hotel(self, item): return self._add_child(self.hotels, item, "hotel")
    def add_activity(self, item): return self._add_child(self.activities, item, "activity")
    def attractions_for(self, dest_id):
        self.get_destination(dest_id)
        return sorted([a for a in self.attractions.values() if a.destination_id==dest_id], key=lambda a:-a.rating)
    def hotels_for(self, dest_id, tier=None):
        self.get_destination(dest_id)
        rows=[h for h in self.hotels.values() if h.destination_id==dest_id]
        if tier: rows=[h for h in rows if h.tier==tier]
        return sorted(rows, key=lambda h:(-h.rating, h.nightly_rate))
    def activities_for(self, dest_id, category=None):
        self.get_destination(dest_id)
        rows=[a for a in self.activities.values() if a.destination_id==dest_id]
        if category: rows=[a for a in rows if a.category==category]
        return sorted(rows, key=lambda a:-a.rating)

    # --- filtering / discovery ---
    def by_country(self, country):
        return [d for d in self.destinations.values() if d.country.lower()==country.lower()]
    def by_region(self, region):
        return [d for d in self.destinations.values() if d.region.lower()==region.lower()]
    def by_tag(self, tag):
        tag=tag.lower(); return [d for d in self.destinations.values() if tag in d.tags]
    def by_climate(self, climate):
        return [d for d in self.destinations.values() if d.climate==climate.lower()]
    def within_budget(self, daily_budget):
        return [d for d in self.destinations.values() if d.avg_cost_per_day <= daily_budget]
    def top_rated(self, limit=5):
        return self.list_destinations("rating")[:limit]
    def cheapest(self, limit=5):
        return self.list_destinations("cost")[:limit]
    def all_tags(self):
        c=Counter()
        for d in self.destinations.values(): c.update(d.tags)
        return dict(c.most_common())
    def countries(self): return sorted({d.country for d in self.destinations.values()})
    def regions(self): return sorted({d.region for d in self.destinations.values()})
    def counts(self):
        return {"destinations":len(self.destinations),"attractions":len(self.attractions),
                "hotels":len(self.hotels),"activities":len(self.activities)}
    def to_dict(self):
        return {"destinations":[d.to_dict() for d in self.destinations.values()],
                "attractions":[a.to_dict() for a in self.attractions.values()],
                "hotels":[h.to_dict() for h in self.hotels.values()],
                "activities":[a.to_dict() for a in self.activities.values()]}
    @classmethod
    def from_dict(cls, data):
        cat=cls()
        for d in data.get("destinations",[]): cat.add_destination(Destination.from_dict(d))
        for a in data.get("attractions",[]): cat.add_attraction(Attraction.from_dict(a))
        for h in data.get("hotels",[]): cat.add_hotel(Hotel.from_dict(h))
        for a in data.get("activities",[]): cat.add_activity(Activity.from_dict(a))
        return cat
