"""Catalog and platform analytics."""
from __future__ import annotations
from collections import Counter
from statistics import mean, median

def catalog_stats(catalog):
    dests=list(catalog.destinations.values())
    if not dests:
        return {"counts":catalog.counts(),"destinations":0}
    costs=[d.avg_cost_per_day for d in dests]; ratings=[d.rating for d in dests]
    return {
        "counts":catalog.counts(),
        "countries":len(catalog.countries()),"regions":catalog.regions(),
        "avg_cost_per_day":round(mean(costs),2),"median_cost_per_day":round(float(median(costs)),2),
        "min_cost":min(costs),"max_cost":max(costs),
        "avg_rating":round(mean(ratings),2),"avg_safety":round(mean(d.safety for d in dests),2),
        "avg_crowd":round(mean(d.crowd_level for d in dests),2),
        "by_region":dict(Counter(d.region for d in dests).most_common()),
        "by_climate":dict(Counter(d.climate for d in dests).most_common()),
        "by_budget_tier":dict(Counter(d.budget_tier for d in dests).most_common()),
        "top_tags":dict(list(catalog.all_tags().items())[:10]),
        "top_rated":[{"id":d.id,"name":d.name,"rating":d.rating} for d in catalog.top_rated(5)],
        "cheapest":[{"id":d.id,"name":d.name,"avg_cost_per_day":d.avg_cost_per_day} for d in catalog.cheapest(5)],
    }

def rating_distribution(destinations):
    buckets={"4.5+":0,"4.0-4.4":0,"3.5-3.9":0,"below-3.5":0}
    for d in destinations:
        if d.rating>=4.5: buckets["4.5+"]+=1
        elif d.rating>=4.0: buckets["4.0-4.4"]+=1
        elif d.rating>=3.5: buckets["3.5-3.9"]+=1
        else: buckets["below-3.5"]+=1
    return buckets

def month_popularity(destinations):
    c=Counter()
    for d in destinations: c.update(d.best_months)
    return {str(m):c.get(m,0) for m in range(1,13)}

def value_score(destination):
    """Rating per dollar, scaled — higher is better value."""
    return round(destination.rating / destination.avg_cost_per_day * 100, 3)

def best_value(destinations, limit=5):
    return sorted(destinations, key=lambda d:-value_score(d))[:limit]

def platform_overview(catalog, users=None, reviews=None, bookings=None):
    overview={"catalog":catalog_stats(catalog)}
    if users is not None:
        overview["users"]={"count":len(users.users),"top_interests":dict(list(users.interest_frequency().items())[:10])}
    if reviews is not None:
        overview["reviews"]={"count":len(reviews.reviews),"best_reviewed":reviews.best_reviewed(5)}
    if bookings is not None:
        overview["bookings"]=bookings.summary()
    return overview
