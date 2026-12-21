"""Core domain models."""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from .validation import *

@dataclass(frozen=True)
class Destination:
    id: str
    name: str
    country: str
    region: str
    latitude: float
    longitude: float
    tags: tuple = ()
    climate: str = "temperate"
    best_months: tuple = (6, 7, 8)
    avg_cost_per_day: float = 100.0
    rating: float = 4.0
    safety: float = 4.0
    languages: tuple = ("english",)
    crowd_level: float = 3.0  # 0 quiet .. 5 very crowded
    description: str = ""

    def __post_init__(self):
        object.__setattr__(self, "id", validate_id(self.id))
        object.__setattr__(self, "name", require_non_empty(self.name, "name"))
        object.__setattr__(self, "country", require_non_empty(self.country, "country"))
        object.__setattr__(self, "region", require_non_empty(self.region, "region"))
        object.__setattr__(self, "latitude", validate_latitude(self.latitude))
        object.__setattr__(self, "longitude", validate_longitude(self.longitude))
        object.__setattr__(self, "tags", validate_tags(self.tags))
        object.__setattr__(self, "climate", validate_choice(self.climate, CLIMATES, "climate"))
        object.__setattr__(self, "best_months", validate_months(self.best_months))
        object.__setattr__(self, "avg_cost_per_day", validate_positive(self.avg_cost_per_day, "avg_cost_per_day"))
        object.__setattr__(self, "rating", validate_rating(self.rating))
        object.__setattr__(self, "safety", validate_rating(self.safety, "safety"))
        object.__setattr__(self, "languages", validate_tags(self.languages, "languages"))
        object.__setattr__(self, "crowd_level", validate_rating(self.crowd_level, "crowd_level"))

    @property
    def budget_tier(self):
        if self.avg_cost_per_day < 60: return "budget"
        if self.avg_cost_per_day < 120: return "standard"
        if self.avg_cost_per_day < 220: return "premium"
        return "luxury"

    def is_best_month(self, month):
        return validate_month(month) in self.best_months

    def to_dict(self):
        d = asdict(self)
        for k in ("tags", "best_months", "languages"):
            d[k] = list(d[k])
        d["budget_tier"] = self.budget_tier
        return d

    @classmethod
    def from_dict(cls, d):
        d = dict(d); d.pop("budget_tier", None)
        for k in ("tags", "best_months", "languages"):
            if k in d: d[k] = tuple(d[k])
        return cls(**d)

@dataclass(frozen=True)
class Attraction:
    id: str
    destination_id: str
    name: str
    category: str = "culture"
    rating: float = 4.0
    duration_hours: float = 2.0
    ticket_cost: float = 0.0
    tags: tuple = ()
    description: str = ""
    def __post_init__(self):
        object.__setattr__(self, "id", validate_id(self.id))
        object.__setattr__(self, "destination_id", validate_id(self.destination_id, "destination_id"))
        object.__setattr__(self, "name", require_non_empty(self.name, "name"))
        object.__setattr__(self, "category", validate_choice(self.category, ACTIVITY_CATEGORIES, "category"))
        object.__setattr__(self, "rating", validate_rating(self.rating))
        object.__setattr__(self, "duration_hours", validate_positive(self.duration_hours, "duration_hours"))
        object.__setattr__(self, "ticket_cost", validate_positive(self.ticket_cost, "ticket_cost", allow_zero=True))
        object.__setattr__(self, "tags", validate_tags(self.tags))
    def to_dict(self):
        d = asdict(self); d["tags"] = list(d["tags"]); return d
    @classmethod
    def from_dict(cls, d):
        d = dict(d); d["tags"] = tuple(d.get("tags", ())); return cls(**d)

@dataclass(frozen=True)
class Hotel:
    id: str
    destination_id: str
    name: str
    tier: str = "standard"
    nightly_rate: float = 100.0
    rating: float = 4.0
    capacity: int = 20
    amenities: tuple = ()
    distance_km_center: float = 1.0
    def __post_init__(self):
        object.__setattr__(self, "id", validate_id(self.id))
        object.__setattr__(self, "destination_id", validate_id(self.destination_id, "destination_id"))
        object.__setattr__(self, "name", require_non_empty(self.name, "name"))
        object.__setattr__(self, "tier", validate_choice(self.tier, HOTEL_TIERS, "tier"))
        object.__setattr__(self, "nightly_rate", validate_positive(self.nightly_rate, "nightly_rate"))
        object.__setattr__(self, "rating", validate_rating(self.rating))
        validate_int_range(self.capacity, "capacity", 1, 100000)
        object.__setattr__(self, "amenities", validate_tags(self.amenities, "amenities"))
        object.__setattr__(self, "distance_km_center", validate_positive(self.distance_km_center, "distance_km_center", allow_zero=True))
    def to_dict(self):
        d = asdict(self); d["amenities"] = list(d["amenities"]); return d
    @classmethod
    def from_dict(cls, d):
        d = dict(d); d["amenities"] = tuple(d.get("amenities", ())); return cls(**d)

@dataclass(frozen=True)
class Activity:
    id: str
    destination_id: str
    name: str
    category: str = "culture"
    duration_hours: float = 3.0
    cost: float = 25.0
    rating: float = 4.0
    group_size_max: int = 20
    tags: tuple = ()
    best_months: tuple = (1,2,3,4,5,6,7,8,9,10,11,12)
    def __post_init__(self):
        object.__setattr__(self, "id", validate_id(self.id))
        object.__setattr__(self, "destination_id", validate_id(self.destination_id, "destination_id"))
        object.__setattr__(self, "name", require_non_empty(self.name, "name"))
        object.__setattr__(self, "category", validate_choice(self.category, ACTIVITY_CATEGORIES, "category"))
        object.__setattr__(self, "duration_hours", validate_positive(self.duration_hours, "duration_hours"))
        object.__setattr__(self, "cost", validate_positive(self.cost, "cost", allow_zero=True))
        object.__setattr__(self, "rating", validate_rating(self.rating))
        validate_int_range(self.group_size_max, "group_size_max", 1, 10000)
        object.__setattr__(self, "tags", validate_tags(self.tags))
        object.__setattr__(self, "best_months", validate_months(self.best_months))
    def to_dict(self):
        d = asdict(self); d["tags"] = list(d["tags"]); d["best_months"] = list(d["best_months"]); return d
    @classmethod
    def from_dict(cls, d):
        d = dict(d); d["tags"] = tuple(d.get("tags", ())); d["best_months"] = tuple(d.get("best_months", range(1,13))); return cls(**d)

@dataclass
class UserProfile:
    id: str
    name: str
    email: str = ""
    home_country: str = ""
    interests: tuple = ()
    preferred_climates: tuple = ()
    languages: tuple = ("english",)
    travel_style: str = "balanced"
    daily_budget: float = 150.0
    max_crowd: float = 4.0
    min_safety: float = 3.0
    visited: tuple = ()
    favorites: tuple = ()
    def __post_init__(self):
        self.id = validate_id(self.id)
        self.name = require_non_empty(self.name, "name")
        if self.email: self.email = validate_email(self.email)
        self.interests = validate_tags(self.interests, "interests")
        climates = []
        for c in self.preferred_climates:
            climates.append(validate_choice(c, CLIMATES, "preferred_climates"))
        self.preferred_climates = tuple(climates)
        self.languages = validate_tags(self.languages, "languages")
        self.travel_style = validate_choice(self.travel_style, TRAVEL_STYLES, "travel_style")
        self.daily_budget = validate_positive(self.daily_budget, "daily_budget")
        self.max_crowd = validate_rating(self.max_crowd, "max_crowd")
        self.min_safety = validate_rating(self.min_safety, "min_safety")
        self.visited = validate_tags(self.visited, "visited")
        self.favorites = validate_tags(self.favorites, "favorites")
    def to_dict(self):
        d = asdict(self)
        for k in ("interests","preferred_climates","languages","visited","favorites"):
            d[k] = list(d[k])
        return d
    @classmethod
    def from_dict(cls, d):
        d = dict(d)
        for k in ("interests","preferred_climates","languages","visited","favorites"):
            if k in d: d[k] = tuple(d[k])
        return cls(**d)

@dataclass
class Review:
    id: str
    destination_id: str
    user_id: str
    rating: float
    title: str
    body: str = ""
    helpful_votes: int = 0
    month_visited: int = 6
    def __post_init__(self):
        self.id = validate_id(self.id)
        self.destination_id = validate_id(self.destination_id, "destination_id")
        self.user_id = validate_id(self.user_id, "user_id")
        self.rating = validate_rating(self.rating)
        self.title = require_non_empty(self.title, "title")
        validate_int_range(self.helpful_votes, "helpful_votes", 0, 1000000)
        validate_month(self.month_visited, "month_visited")
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**dict(d))

@dataclass
class Booking:
    id: str
    user_id: str
    destination_id: str
    hotel_id: str = ""
    start_month: int = 6
    nights: int = 3
    travelers: int = 2
    total_cost: float = 0.0
    status: str = "confirmed"  # confirmed | cancelled | completed
    def __post_init__(self):
        self.id = validate_id(self.id)
        self.user_id = validate_id(self.user_id, "user_id")
        self.destination_id = validate_id(self.destination_id, "destination_id")
        if self.hotel_id: self.hotel_id = validate_id(self.hotel_id, "hotel_id")
        validate_month(self.start_month, "start_month")
        validate_int_range(self.nights, "nights", 1, 365)
        validate_int_range(self.travelers, "travelers", 1, 100)
        self.total_cost = validate_positive(self.total_cost, "total_cost", allow_zero=True)
        self.status = validate_choice(self.status, {"confirmed","cancelled","completed"}, "status")
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**dict(d))
