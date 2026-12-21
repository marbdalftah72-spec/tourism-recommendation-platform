"""Trip cost estimation, currency conversion and discounts."""
from __future__ import annotations
from .seasonal import price_multiplier
from .validation import validate_currency, validate_int_range, validate_month

# Indicative static rates relative to USD (for estimation only, not live FX).
RATES = {"USD":1.0,"EUR":0.92,"GBP":0.79,"JPY":155.0,"EGP":48.0,"AED":3.67,"INR":83.0,"AUD":1.52,"CAD":1.36}
HOTEL_TIER_MULTIPLIER = {"budget":0.55,"standard":1.0,"premium":1.7,"luxury":2.8}
TRANSPORT_PER_DAY = {"walk":0.0,"public":12.0,"rental":55.0,"taxi":40.0,"tour":70.0}

def convert(amount, from_currency, to_currency):
    f=validate_currency(from_currency); t=validate_currency(to_currency)
    if f not in RATES: raise ValueError(f"unsupported currency: {f}")
    if t not in RATES: raise ValueError(f"unsupported currency: {t}")
    if amount < 0: raise ValueError("amount must be >= 0")
    return round(amount / RATES[f] * RATES[t], 2)

def group_discount_rate(travelers):
    validate_int_range(travelers,"travelers",1,100)
    if travelers>=10: return 0.15
    if travelers>=6: return 0.10
    if travelers>=4: return 0.05
    return 0.0

def estimate_trip(destination, days=5, travelers=2, month=6, hotel_tier="standard",
                  transport="public", activities_per_day=1, activity_avg_cost=30.0,
                  currency="USD"):
    validate_int_range(days,"days",1,365)
    validate_int_range(travelers,"travelers",1,100)
    validate_month(month)
    if hotel_tier not in HOTEL_TIER_MULTIPLIER: raise ValueError(f"unknown hotel_tier: {hotel_tier}")
    if transport not in TRANSPORT_PER_DAY: raise ValueError(f"unknown transport: {transport}")
    if activities_per_day < 0: raise ValueError("activities_per_day must be >= 0")
    season=price_multiplier(destination, month)
    daily_base=destination.avg_cost_per_day
    lodging=daily_base*0.45*HOTEL_TIER_MULTIPLIER[hotel_tier]*season*days
    # rooms: roughly one room per two travellers
    rooms=(travelers+1)//2
    lodging_total=lodging*rooms
    food=daily_base*0.35*season*days*travelers
    local_transport=TRANSPORT_PER_DAY[transport]*days*(1 if transport in ("rental","taxi","tour") else travelers)
    activities=activities_per_day*activity_avg_cost*days*travelers
    subtotal=lodging_total+food+local_transport+activities
    discount=subtotal*group_discount_rate(travelers)
    total=subtotal-discount
    result={
        "destination_id":destination.id,"days":days,"travelers":travelers,"month":month,
        "hotel_tier":hotel_tier,"transport":transport,"rooms":rooms,
        "seasonal_multiplier":season,
        "lodging":round(lodging_total,2),"food":round(food,2),
        "local_transport":round(local_transport,2),"activities":round(activities,2),
        "subtotal":round(subtotal,2),"group_discount":round(discount,2),
        "total_usd":round(total,2),"per_person_usd":round(total/travelers,2),
        "per_day_usd":round(total/days,2),"currency":validate_currency(currency),
    }
    result["total"]=convert(total,"USD",currency)
    result["per_person"]=convert(total/travelers,"USD",currency)
    return result

def compare_destinations(destinations, **kwargs):
    rows=[estimate_trip(d, **kwargs) for d in destinations]
    return sorted(rows, key=lambda r:r["total_usd"])

def budget_fit(destination, daily_budget, days=5):
    if daily_budget<=0: raise ValueError("daily_budget must be > 0")
    est=estimate_trip(destination,days=days,travelers=1)
    return {"fits": est["per_day_usd"]<=daily_budget*1.2,
            "estimated_per_day":est["per_day_usd"],"daily_budget":daily_budget,
            "headroom_per_day":round(daily_budget-est["per_day_usd"],2)}
