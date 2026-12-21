"""Text and faceted search over the catalog."""
from __future__ import annotations
import re

def tokenize(text):
    return re.findall(r"[a-z0-9]+", str(text).lower())

def _dest_text(d):
    return " ".join([d.name,d.country,d.region,d.climate,d.description," ".join(d.tags)," ".join(d.languages)])

def search_destinations(destinations, query, limit=10):
    tokens=tokenize(query)
    if not tokens: return []
    scored=[]
    for d in destinations:
        hay=tokenize(_dest_text(d))
        score=0
        for t in tokens:
            if t in hay: score+=2
            elif any(h.startswith(t) for h in hay): score+=1
            if t in d.name.lower(): score+=3
        if score: scored.append((score,d))
    scored.sort(key=lambda x:(-x[0],-x[1].rating))
    return [d for _,d in scored[:limit]]

def filter_destinations(destinations, country=None, region=None, climate=None, tags=None,
                        min_rating=None, min_safety=None, max_cost=None, max_crowd=None,
                        month=None, language=None):
    rows=list(destinations)
    if country: rows=[d for d in rows if d.country.lower()==country.lower()]
    if region: rows=[d for d in rows if d.region.lower()==region.lower()]
    if climate: rows=[d for d in rows if d.climate==climate.lower()]
    if tags:
        wanted={t.lower() for t in tags}
        rows=[d for d in rows if wanted.issubset(set(d.tags))]
    if min_rating is not None: rows=[d for d in rows if d.rating>=min_rating]
    if min_safety is not None: rows=[d for d in rows if d.safety>=min_safety]
    if max_cost is not None: rows=[d for d in rows if d.avg_cost_per_day<=max_cost]
    if max_crowd is not None: rows=[d for d in rows if d.crowd_level<=max_crowd]
    if month is not None: rows=[d for d in rows if month in d.best_months]
    if language: rows=[d for d in rows if language.lower() in d.languages]
    return sorted(rows, key=lambda d:-d.rating)

def suggest_tags(destinations, prefix, limit=10):
    prefix=prefix.lower(); found=set()
    for d in destinations:
        for t in d.tags:
            if t.startswith(prefix): found.add(t)
    return sorted(found)[:limit]

def facet_counts(destinations, field):
    if field not in ("country","region","climate","budget_tier"):
        raise ValueError(f"unsupported facet: {field}")
    from collections import Counter
    return dict(Counter(getattr(d,field) for d in destinations).most_common())
