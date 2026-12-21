"""Human-readable Markdown / text reports."""
from __future__ import annotations
import csv, io, json
from .seasonal import month_name
from .analytics import catalog_stats
from .recommender import explain

def destination_report(catalog, destination_id, reviews=None):
    d=catalog.get_destination(destination_id)
    lines=[f"# {d.name}, {d.country}","",d.description or "","",
           f"- Region: {d.region}",f"- Climate: {d.climate}",
           f"- Rating: {d.rating}/5  Safety: {d.safety}/5  Crowd: {d.crowd_level}/5",
           f"- Average cost per day: ${d.avg_cost_per_day:.2f} ({d.budget_tier})",
           f"- Best months: {', '.join(month_name(m) for m in d.best_months)}",
           f"- Languages: {', '.join(d.languages)}",f"- Tags: {', '.join(d.tags)}","",
           "## Top attractions"]
    for a in catalog.attractions_for(d.id)[:5]:
        lines.append(f"- {a.name} ({a.category}, {a.rating}/5, {a.duration_hours}h, ${a.ticket_cost:.2f})")
    lines += ["","## Hotels"]
    for h in catalog.hotels_for(d.id)[:5]:
        lines.append(f"- {h.name} ({h.tier}, {h.rating}/5, ${h.nightly_rate:.2f}/night)")
    lines += ["","## Activities"]
    for a in catalog.activities_for(d.id)[:5]:
        lines.append(f"- {a.name} ({a.category}, {a.rating}/5, ${a.cost:.2f})")
    if reviews is not None:
        s=reviews.summary(d.id)
        lines += ["","## Reviews",f"- {s['count']} review(s), average {s['average']}/5, sentiment {s['sentiment']}"]
    return "\n".join(lines)+"\n"

def recommendations_report(user, recommendations, month=6):
    lines=[f"# Recommendations for {user.name} ({month_name(month)})","",
           f"Interests: {', '.join(user.interests) or 'any'} | Daily budget: ${user.daily_budget:.2f} | Style: {user.travel_style}",""]
    if not recommendations:
        lines.append("No destinations matched.")
    for i,rec in enumerate(recommendations,1):
        lines.append(f"## {i}. {rec.destination.name} — {rec.score:.1f}/100")
        lines.append(explain(rec)); lines.append("")
    return "\n".join(lines)

def analytics_report(catalog):
    s=catalog_stats(catalog)
    lines=["# Platform analytics","",
           f"- Destinations: {s['counts']['destinations']} in {s.get('countries',0)} countries",
           f"- Attractions: {s['counts']['attractions']}  Hotels: {s['counts']['hotels']}  Activities: {s['counts']['activities']}",
           f"- Average cost/day: ${s.get('avg_cost_per_day',0):.2f}  Average rating: {s.get('avg_rating',0)}/5","",
           "## By region"]
    for k,v in s.get("by_region",{}).items(): lines.append(f"- {k}: {v}")
    lines += ["","## Top tags"]
    for k,v in s.get("top_tags",{}).items(): lines.append(f"- {k}: {v}")
    lines += ["","## Top rated"]
    for row in s.get("top_rated",[]): lines.append(f"- {row['name']}: {row['rating']}/5")
    return "\n".join(lines)+"\n"

def destinations_csv(destinations):
    buf=io.StringIO(); writer=csv.writer(buf)
    writer.writerow(["id","name","country","region","climate","avg_cost_per_day","rating","safety","crowd_level","tags"])
    for d in destinations:
        writer.writerow([d.id,d.name,d.country,d.region,d.climate,d.avg_cost_per_day,d.rating,d.safety,d.crowd_level,";".join(d.tags)])
    return buf.getvalue()

def to_json(data, indent=2):
    return json.dumps(data, indent=indent, ensure_ascii=False, sort_keys=True)
