"""Validation helpers for the Tourism Recommendation Platform."""
from __future__ import annotations
import re

CLIMATES = {"tropical", "mediterranean", "temperate", "arid", "alpine", "continental", "polar", "monsoon"}
TRAVEL_STYLES = {"relaxed", "balanced", "packed", "adventure", "cultural", "luxury", "budget", "family"}
HOTEL_TIERS = {"budget", "standard", "premium", "luxury"}
ACTIVITY_CATEGORIES = {"culture", "nature", "food", "adventure", "history", "wellness", "nightlife", "family", "water", "wildlife"}
_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{1,63}$")

def require_non_empty(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value.strip()

def validate_id(value, field="id"):
    value = require_non_empty(value, field)
    if not _ID_RE.match(value):
        raise ValueError(f"{field} must be lowercase slug-like: {value!r}")
    return value

def validate_rating(value, field="rating"):
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ValueError(f"{field} must be a number")
    if not 0 <= float(value) <= 5:
        raise ValueError(f"{field} must be between 0 and 5")
    return float(value)

def validate_positive(value, field, allow_zero=False):
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ValueError(f"{field} must be a number")
    if allow_zero:
        if value < 0:
            raise ValueError(f"{field} must be >= 0")
    elif value <= 0:
        raise ValueError(f"{field} must be > 0")
    return float(value)

def validate_int_range(value, field, low, high):
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{field} must be an integer")
    if not low <= value <= high:
        raise ValueError(f"{field} must be between {low} and {high}")
    return value

def validate_month(value, field="month"):
    return validate_int_range(value, field, 1, 12)

def validate_months(values):
    if not values:
        raise ValueError("best_months must not be empty")
    out = []
    for v in values:
        m = validate_month(v, "best_months entry")
        if m not in out:
            out.append(m)
    return tuple(sorted(out))

def validate_latitude(value):
    v = validate_positive(value, "latitude", allow_zero=True) if value >= 0 else float(value)
    if not -90 <= float(value) <= 90:
        raise ValueError("latitude must be between -90 and 90")
    return float(value)

def validate_longitude(value):
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ValueError("longitude must be a number")
    if not -180 <= float(value) <= 180:
        raise ValueError("longitude must be between -180 and 180")
    return float(value)

def validate_tags(values, field="tags"):
    if values is None:
        return ()
    out = []
    for v in values:
        t = require_non_empty(str(v), field).lower()
        if t not in out:
            out.append(t)
    return tuple(out)

def validate_choice(value, choices, field):
    v = require_non_empty(value, field).lower()
    if v not in choices:
        raise ValueError(f"{field} must be one of {sorted(choices)}, got {v!r}")
    return v

def validate_email(value):
    v = require_non_empty(value, "email")
    if "@" not in v or "." not in v.split("@")[-1] or " " in v:
        raise ValueError("email is not valid")
    return v.lower()

def validate_currency(value):
    v = require_non_empty(value, "currency").upper()
    if len(v) != 3 or not v.isalpha():
        raise ValueError("currency must be a 3-letter code")
    return v

def clamp(value, low=0.0, high=100.0):
    return max(low, min(high, float(value)))
