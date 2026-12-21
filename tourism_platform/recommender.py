"""Explainable destination recommendation engine.

Scoring is a transparent weighted blend (0..100). Every recommendation
carries a per-factor breakdown and human-readable reasons so callers can
explain *why* a destination was suggested.
"""
from __future__ import annotations
from dataclasses import dataclass
from .seasonal import seasonal_score, month_name
from .validation import clamp, validate_month

DEFAULT_WEIGHTS = {
    "interests": 30.0, "budget": 20.0, "climate": 10.0, "season": 15.0,
    "rating": 10.0, "safety": 8.0, "language": 4.0, "crowd": 3.0,
}

@dataclass
class Recommendation:
    destination: object
    score: float
    breakdown: dict
    reasons: list
    def to_dict(self):
        return {"destination": self.destination.to_dict(), "score": round(self.score,2),
                "breakdown": {k: round(v,2) for k,v in self.breakdown.items()},
                "reasons": list(self.reasons)}

def _interest_score(user, dest):
    if not user.interests: return 50.0, []
    matched=[t for t in user.interests if t in dest.tags]
    return 100.0*len(matched)/len(user.interests), matched

def _budget_score(user, dest):
    if dest.avg_cost_per_day <= user.daily_budget:
        # cheaper is slightly better, but not overwhelmingly
        ratio = dest.avg_cost_per_day / user.daily_budget
        return 100.0 - 20.0*ratio, True
    over = dest.avg_cost_per_day / user.daily_budget
    return max(0.0, 80.0 - 60.0*(over-1.0)), False

def score_destination(user, dest, month=6, weights=None):
    validate_month(month)
    w = dict(DEFAULT_WEIGHTS)
    if weights:
        for k,v in weights.items():
            if k not in w: raise ValueError(f"unknown weight: {k}")
            if v < 0: raise ValueError("weights must be >= 0")
            w[k]=float(v)
    total_w = sum(w.values()) or 1.0
    reasons=[]
    interest, matched = _interest_score(user, dest)
    if matched: reasons.append(f"Matches interests: {', '.join(matched)}")
    budget, within = _budget_score(user, dest)
    reasons.append("Within daily budget" if within else "Above daily budget")
    if user.preferred_climates:
        climate = 100.0 if dest.climate in user.preferred_climates else 25.0
        if climate==100: reasons.append(f"Preferred {dest.climate} climate")
    else:
        climate = 60.0
    season = seasonal_score(dest, month)
    if season>=100: reasons.append(f"{month_name(month)} is a best month to visit")
    elif season<56: reasons.append(f"{month_name(month)} is off-season here")
    rating = dest.rating/5*100
    safety = dest.safety/5*100
    if dest.safety >= user.min_safety: reasons.append("Meets safety preference")
    else: reasons.append("Below safety preference")
    lang_match=[l for l in user.languages if l in dest.languages]
    language = 100.0 if lang_match else 30.0
    if lang_match: reasons.append(f"Language match: {', '.join(lang_match)}")
    crowd = 100.0 if dest.crowd_level <= user.max_crowd else max(0.0, 100-30*(dest.crowd_level-user.max_crowd))
    if dest.crowd_level > user.max_crowd: reasons.append("Busier than preferred")
    raw={"interests":interest,"budget":budget,"climate":climate,"season":season,
         "rating":rating,"safety":safety,"language":language,"crowd":crowd}
    breakdown={k: raw[k]*w[k]/total_w for k in raw}
    score=clamp(sum(breakdown.values()))
    # hard-ish penalties that a weighted average would hide
    if dest.safety < user.min_safety: score=clamp(score-10)
    if dest.id in user.visited: score=clamp(score-5); reasons.append("Already visited")
    if dest.id in user.favorites: score=clamp(score+3); reasons.append("In favourites")
    return Recommendation(dest, round(score,2), breakdown, reasons)

def recommend(user, destinations, month=6, limit=5, exclude_visited=False,
              min_score=0.0, weights=None, region=None, max_daily_cost=None):
    if limit <= 0: raise ValueError("limit must be > 0")
    rows=[]
    for d in destinations:
        if exclude_visited and d.id in user.visited: continue
        if region and d.region.lower()!=region.lower(): continue
        if max_daily_cost is not None and d.avg_cost_per_day>max_daily_cost: continue
        rec=score_destination(user,d,month=month,weights=weights)
        if rec.score>=min_score: rows.append(rec)
    rows.sort(key=lambda r:(-r.score, r.destination.name.lower()))
    return rows[:limit]

def explain(rec):
    lines=[f"{rec.destination.name}, {rec.destination.country} — score {rec.score:.1f}/100"]
    for k,v in sorted(rec.breakdown.items(), key=lambda kv:-kv[1]):
        lines.append(f"  {k}: {v:.1f}")
    for r in rec.reasons: lines.append(f"  - {r}")
    return "\n".join(lines)

def similar_destinations(dest, destinations, limit=5):
    """Tag/climate/cost similarity (Jaccard on tags plus small bonuses)."""
    scored=[]
    for other in destinations:
        if other.id==dest.id: continue
        a,b=set(dest.tags),set(other.tags)
        j=len(a&b)/(len(a|b) or 1)
        bonus=0.15 if other.climate==dest.climate else 0.0
        cost_close=1-min(1.0, abs(other.avg_cost_per_day-dest.avg_cost_per_day)/200.0)
        scored.append((j+bonus+0.15*cost_close, other))
    scored.sort(key=lambda x:-x[0])
    return [(d, round(s,3)) for s,d in scored[:limit]]
