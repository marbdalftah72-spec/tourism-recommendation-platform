"""Seasonality: best months, crowd and price multipliers."""
from __future__ import annotations
from .validation import validate_month

MONTH_NAMES = ["January","February","March","April","May","June","July","August","September","October","November","December"]

def month_name(month):
    return MONTH_NAMES[validate_month(month)-1]

def season_for_month(month, hemisphere="north"):
    m = validate_month(month)
    if hemisphere not in ("north", "south"):
        raise ValueError("hemisphere must be 'north' or 'south'")
    if hemisphere == "south":
        m = ((m + 5) % 12) + 1
    if m in (12,1,2): return "winter"
    if m in (3,4,5): return "spring"
    if m in (6,7,8): return "summer"
    return "autumn"

def seasonal_score(destination, month):
    """0..100. Best months score high, shoulder months medium."""
    m = validate_month(month)
    if m in destination.best_months:
        return 100.0
    # distance to nearest best month (circular)
    dist = min(min(abs(m-b), 12-abs(m-b)) for b in destination.best_months)
    return max(10.0, 100.0 - dist * 22.0)

def price_multiplier(destination, month):
    score = seasonal_score(destination, month)
    if score >= 100: return 1.25
    if score >= 78: return 1.10
    if score >= 56: return 1.0
    return 0.85

def crowd_multiplier(destination, month):
    return round(0.7 + 0.3 * (seasonal_score(destination, month)/100.0), 3)

def best_months_ranked(destination):
    return sorted(range(1,13), key=lambda m: -seasonal_score(destination, m))

def is_peak(destination, month):
    return seasonal_score(destination, month) >= 100

def is_off_season(destination, month):
    return seasonal_score(destination, month) < 56
