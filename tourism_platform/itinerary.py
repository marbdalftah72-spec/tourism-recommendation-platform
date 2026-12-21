"""Itinerary generation from attractions and activities."""
from __future__ import annotations
from dataclasses import dataclass, field
from .validation import validate_int_range

PACE_ITEMS = {"relaxed":2,"balanced":3,"packed":4,"adventure":4,"cultural":3,"luxury":2,"budget":3,"family":2}
PACE_HOURS = {"relaxed":6.0,"balanced":8.0,"packed":10.0,"adventure":10.0,"cultural":8.0,"luxury":6.0,"budget":8.0,"family":6.0}

@dataclass
class ItineraryDay:
    day: int
    title: str
    items: list = field(default_factory=list)  # list of dicts
    total_hours: float = 0.0
    total_cost: float = 0.0
    def to_dict(self):
        return {"day":self.day,"title":self.title,"items":self.items,
                "total_hours":round(self.total_hours,2),"total_cost":round(self.total_cost,2)}

@dataclass
class Itinerary:
    destination_id: str
    destination_name: str
    days: list
    pace: str = "balanced"
    @property
    def total_cost(self): return round(sum(d.total_cost for d in self.days),2)
    @property
    def total_hours(self): return round(sum(d.total_hours for d in self.days),2)
    @property
    def item_count(self): return sum(len(d.items) for d in self.days)
    def to_dict(self):
        return {"destination_id":self.destination_id,"destination_name":self.destination_name,
                "pace":self.pace,"days":[d.to_dict() for d in self.days],
                "total_cost":self.total_cost,"total_hours":self.total_hours,"item_count":self.item_count}

def _pool(catalog, destination_id, interests):
    items=[]
    for a in catalog.attractions_for(destination_id):
        boost=sum(1 for t in interests if t in a.tags or t==a.category)
        items.append({"kind":"attraction","id":a.id,"name":a.name,"category":a.category,
                      "hours":a.duration_hours,"cost":a.ticket_cost,"rating":a.rating,"_boost":boost})
    for a in catalog.activities_for(destination_id):
        boost=sum(1 for t in interests if t in a.tags or t==a.category)
        items.append({"kind":"activity","id":a.id,"name":a.name,"category":a.category,
                      "hours":a.duration_hours,"cost":a.cost,"rating":a.rating,"_boost":boost})
    items.sort(key=lambda x:(-x["_boost"],-x["rating"],x["cost"]))
    return items

def build_itinerary(catalog, destination_id, days=3, pace="balanced", interests=(), month=None):
    validate_int_range(days,"days",1,30)
    if pace not in PACE_ITEMS: raise ValueError(f"unknown pace: {pace}")
    dest=catalog.get_destination(destination_id)
    pool=_pool(catalog,destination_id,tuple(i.lower() for i in interests))
    per_day=PACE_ITEMS[pace]; max_hours=PACE_HOURS[pace]
    result=[]; remaining=list(pool)
    for day_no in range(1,days+1):
        day=ItineraryDay(day=day_no,title=f"Day {day_no} in {dest.name}")
        # first day lighter (arrival), last day lighter (departure) when trip is long
        limit=per_day-1 if (days>=4 and day_no in (1,days)) else per_day
        limit=max(1,limit)
        while len(day.items)<limit and remaining:
            # first remaining item that fits today's hour budget (others wait a day)
            pick=next((i for i,it in enumerate(remaining)
                       if not day.items or day.total_hours+it["hours"]<=max_hours), None)
            if pick is None:
                break
            item=remaining.pop(pick)
            clean={k:v for k,v in item.items() if not k.startswith("_")}
            day.items.append(clean); day.total_hours+=item["hours"]; day.total_cost+=item["cost"]
        if not day.items:
            day.items.append({"kind":"free","id":"free-time","name":"Free time to explore",
                              "category":"wellness","hours":2.0,"cost":0.0,"rating":0.0})
            day.total_hours+=2.0
        result.append(day)
    return Itinerary(dest.id,dest.name,result,pace)

def itinerary_to_markdown(itinerary):
    lines=[f"# {len(itinerary.days)}-day itinerary: {itinerary.destination_name}",
           f"Pace: {itinerary.pace} | Estimated activity cost: ${itinerary.total_cost:.2f} | Planned hours: {itinerary.total_hours:.1f}",""]
    for day in itinerary.days:
        lines.append(f"## {day.title} ({day.total_hours:.1f}h, ${day.total_cost:.2f})")
        for item in day.items:
            lines.append(f"- {item['name']} ({item['category']}, {item['hours']}h, ${item['cost']:.2f})")
        lines.append("")
    return "\n".join(lines).rstrip()+"\n"
