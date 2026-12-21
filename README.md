# Tourism Recommendation Platform

Author: Ammar — AI Engineer

An explainable tourism recommendation platform in pure Python (standard
library only, no dependencies). It recommends destinations from traveller
preferences, builds day-by-day itineraries, estimates trip costs in multiple
currencies, and manages reviews, bookings, analytics and reports — through a
clean Python API and a command-line interface.

## Features

- **Explainable recommendations** — transparent weighted scoring across
  interests, budget, climate, season, rating, safety, language and crowd
  level, with a per-factor breakdown and human-readable reasons for every
  suggestion.
- **Rich catalog** — destinations, attractions, hotels and activities with
  validation, faceted filtering, text search, similarity and nearest-
  neighbour discovery (haversine distances, flight-time estimates).
- **Itinerary builder** — distributes attractions and activities across days
  by pace (relaxed / balanced / packed / …), respecting daily hour budgets.
- **Pricing engine** — lodging, food, local transport and activities with
  seasonal multipliers, hotel tiers, group discounts and currency conversion.
- **Reviews** — aggregation, rating distribution and keyword sentiment.
- **Bookings** — capacity checks, status lifecycle (confirmed → completed /
  cancelled) and revenue summaries.
- **Analytics & reporting** — catalog statistics, best-value ranking, and
  Markdown / CSV / JSON reports.
- **Persistence** — atomic JSON save/load of the full platform state.
- **Sample data included** — 14 destinations across 6 regions, so everything
  runs out of the box.

## Quick start

Requires Python 3.9+. No installation or dependencies needed.

```bash
# run the demo
python -m tourism_platform demo

# list / search destinations
python -m tourism_platform list --sort rating --limit 5
python -m tourism_platform search beach

# personalised recommendations
python -m tourism_platform recommend --user amina --month 10
python -m tourism_platform recommend --user lucas --month 7 --markdown

# plan a trip
python -m tourism_platform itinerary kyoto --days 3 --pace balanced
python -m tourism_platform estimate bali --days 7 --travelers 2 --month 7
python -m tourism_platform nearby kyoto
python -m tourism_platform similar bali

# reports and analytics
python -m tourism_platform report kyoto
python -m tourism_platform stats
python -m tourism_platform save state.json
python -m tourism_platform --state state.json list
```

## Python API

```python
from tourism_platform import TourismAPI

api = TourismAPI.with_sample_data()

# Recommendations with explanations
for rec in api.recommendations("amina", month=10, limit=3)["recommendations"]:
    print(rec["score"], rec["destination"]["name"], rec["reasons"])

# Itinerary + cost estimate
print(api.itinerary_markdown("kyoto", days=3))
print(api.estimate("bali", days=7, travelers=2, month=7)["estimate"])

# Search, bookings, analytics, persistence
print(api.search("beach"))
booking = api.create_booking("amina", "lisbon", nights=4, travelers=2)
print(api.analytics())
api.save("state.json")
```

Every API method takes and returns plain JSON-ready dicts, mirroring a REST
surface so the platform can be wrapped by an HTTP framework later. See
[docs/API.md](docs/API.md).

## Project layout

```
tourism_platform/
  models.py        Destination, Attraction, Hotel, Activity, UserProfile, Review, Booking
  validation.py    Shared validation rules and vocabularies
  catalog.py       In-memory catalog with CRUD and discovery queries
  users.py         Traveller profiles, favourites, visit history, similar users
  recommender.py   Explainable weighted scoring engine
  search.py        Text search, faceted filters, suggestions
  geo.py           Haversine distance, bearing, nearest destinations
  seasonal.py      Best months, seasonal score, price/crowd multipliers
  pricing.py       Trip cost estimation and currency conversion
  itinerary.py     Day-by-day itinerary generation
  reviews.py       Review storage, aggregation, sentiment
  booking.py       Bookings with capacity checks and lifecycle
  analytics.py     Catalog statistics and platform overview
  reporting.py     Markdown / CSV / JSON reports
  storage.py       Atomic JSON persistence
  sample_data.py   Built-in sample catalog, users and reviews
  api.py           TourismAPI facade (JSON-ready dicts)
  cli.py           Command-line interface
tests/             unittest suite (50+ tests)
docs/              Architecture, API reference and scoring guide
examples/          Runnable example script
```

## Running tests

```bash
python -m unittest discover -s tests -v
```

## Documentation

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — subsystem design and data flow
- [docs/API.md](docs/API.md) — full API and CLI reference
- [docs/SCORING.md](docs/SCORING.md) — how recommendation scoring works

## License

MIT — see [LICENSE](LICENSE).

---

## 🖼️ Project Snapshot

![Tourism Recommendation Platform cover](https://capsule-render.vercel.app/api?type=waving&color=0:0f2027,50:203a43,100:2c5364&height=160&section=header&text=Tourism%20Recommendation&fontSize=38&fontColor=ffffff&animation=fadeIn)

![Tourism Recommendation Platform repository card](https://github-readme-stats.vercel.app/api/pin/?username=marbdalftah72-spec&repo=tourism-recommendation-platform&theme=tokyonight&hide_border=true)

[🌐 Portfolio](https://marbdalftah72-spec.github.io/portfolio/) · [💼 LinkedIn](https://www.linkedin.com/in/ammar-abdelfttah-4279b0325/) · [🐙 GitHub Profile](https://github.com/marbdalftah72-spec)
