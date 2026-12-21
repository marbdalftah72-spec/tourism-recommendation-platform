# API and CLI Reference

## Python API (`TourismAPI`)

Construct with sample data or your own stores:

```python
from tourism_platform import TourismAPI
api = TourismAPI.with_sample_data()
# or: TourismAPI(catalog=..., users=..., reviews=..., bookings=...)
# or: TourismAPI.load("state.json")
```

All methods return JSON-ready dicts unless noted. Unknown ids raise
`KeyError`; invalid input raises `ValueError`.

### Destinations
- `list_destinations(sort_by="rating"|"name"|"cost"|"safety"|"crowd", limit=None)`
- `get_destination(id)` — destination plus attractions, hotels, activities, review summary
- `create_destination(payload)` / `delete_destination(id)`
- `search(query, limit=10)` — tokenised text search
- `filter(country=, region=, climate=, tags=, min_rating=, min_safety=, max_cost=, max_crowd=, month=, language=)`
- `facets(field)` — counts for `country` / `region` / `climate` / `budget_tier`
- `similar(id, limit=5)`, `nearby(id, limit=5)`, `distance(a_id, b_id)`
- `best_value(limit=5)` — rating-per-dollar ranking

### Users
- `create_user(payload)`, `get_user(id)`, `list_users()`
- `add_favorite(user_id, destination_id)`, `mark_visited(user_id, destination_id)`

### Planning
- `recommendations(user_id, month=6, limit=5, exclude_visited=False, region=None, max_daily_cost=None, min_score=0)`
- `recommendations_markdown(user_id, month=6, limit=5)` → str
- `itinerary(destination_id, days=3, pace="balanced", interests=())`
- `itinerary_markdown(...)` → str
- `estimate(destination_id, days=5, travelers=2, month=6, hotel_tier="standard", transport="public", currency="USD")`
- `compare_estimates([ids], **estimate_kwargs)` — sorted cheapest first
- `convert_currency(amount, from_currency, to_currency)` — USD, EUR, GBP, JPY, EGP, AED, INR, AUD, CAD

### Reviews and bookings
- `add_review(payload)`, `review_summary(destination_id)`
- `create_booking(user_id, destination_id, hotel_id="", start_month=6, nights=3, travelers=2)`
- `cancel_booking(id)`, `complete_booking(id)`, `user_bookings(user_id, status=None)`

### Reporting and persistence
- `analytics()`, `destination_markdown(id)`, `analytics_markdown()`, `destinations_csv()`
- `save(path)`, `TourismAPI.load(path)`, `health()`

## CLI

```
python -m tourism_platform [--state state.json] <command>
```

| Command | Description |
|---|---|
| `list [--sort rating] [--limit N]` | List destinations |
| `search <query>` | Text search |
| `show <id>` | Full destination bundle as JSON |
| `recommend [--user amina] [--month 10] [--limit 5] [--markdown]` | Personalised recommendations |
| `itinerary <id> [--days 3] [--pace balanced]` | Markdown itinerary |
| `estimate <id> [--days 5] [--travelers 2] [--month 6] [--tier standard] [--currency USD]` | Cost estimate JSON |
| `nearby <id>` / `similar <id>` | Discovery |
| `report <id>` | Markdown destination report |
| `stats` | Platform analytics JSON |
| `users` | List users |
| `save <path>` | Persist state JSON |
| `demo` | Demo |

Exit codes: `0` success, `2` unknown id or invalid input (message on stderr).
