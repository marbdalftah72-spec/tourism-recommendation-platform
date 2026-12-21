# Architecture

## Overview

The platform is a layered, dependency-free Python package. Lower layers know
nothing about higher ones, so each subsystem can be used (and tested) alone.

```
CLI (cli.py) ─┐
              ├─> TourismAPI (api.py) ─> subsystems ─> models / validation
examples ─────┘
```

## Subsystems

| Module | Responsibility |
|---|---|
| `validation` | Vocabularies (climates, styles, tiers) and field validators shared by every model. Invalid data fails fast at construction. |
| `models` | Frozen dataclasses for catalog entities; mutable dataclasses for users, reviews and bookings. Each model serialises to/from plain dicts. |
| `catalog` | Owns destinations and their child entities (attractions, hotels, activities). Enforces referential integrity and cascades deletes. |
| `users` | Traveller profiles, favourites, visit history, interest updates, similar-user discovery (Jaccard). |
| `recommender` | Explainable scoring. See SCORING.md. |
| `search` | Tokenised text search with prefix matching, faceted filters, tag suggestions, facet counts. |
| `geo` | Haversine distance, initial bearing, compass points, nearest neighbours, centroid, flight-time estimate. |
| `seasonal` | Best-month logic, circular distance to peak season, price and crowd multipliers. |
| `pricing` | Itemised trip estimates: lodging (tier × season × rooms), food, transport modes, activities, group discounts, currency conversion with static indicative rates. |
| `itinerary` | Greedy day packing by interest boost then rating, under per-pace item and hour budgets; arrival/departure days are lighter on longer trips. |
| `reviews` | Storage, helpful votes, per-destination summaries, keyword sentiment. |
| `booking` | Creation with hotel capacity checks per month, lifecycle transitions, revenue summaries. |
| `analytics` | Catalog statistics, value scores, rating/month distributions, platform overview. |
| `reporting` | Markdown destination/recommendation/analytics reports, CSV export, JSON formatting. |
| `storage` | Whole-state JSON persistence with schema versioning and atomic replace (temp file + rename). |
| `sample_data` | 14 destinations, generated hotels/attractions/activities, 3 users, 6 reviews. |
| `api` | `TourismAPI` facade returning JSON-ready dicts — a REST-shaped surface without a web framework. |
| `cli` | `argparse` front end over the API; exit code 2 with a clear message on unknown ids / invalid input. |

## Data flow: a recommendation request

1. CLI/API receives `user_id`, `month`, `limit`.
2. `UserStore` resolves the profile; `Catalog` supplies destinations.
3. `recommender.score_destination` computes eight factor scores, blends them
   with weights, applies safety/visited/favourite adjustments, and records
   reasons.
4. Results are sorted, truncated, and returned as dicts or rendered as
   Markdown by `reporting`.

## Design choices

- **Standard library only** — runs anywhere Python 3.9+ runs; no install step.
- **Validation at the boundary** — models validate in `__post_init__`, so an
  invalid object can never exist inside the system.
- **Explainability over black boxes** — every score decomposes into named
  factors with reasons a traveller can read.
- **Dicts at the API edge** — internal objects stay typed; the facade speaks
  JSON-ready data, ready to sit behind HTTP later.
- **Atomic persistence** — state is written to a temp file and renamed, so a
  crash mid-save cannot corrupt the previous state.
