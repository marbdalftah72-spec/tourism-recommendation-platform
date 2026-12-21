# Recommendation Scoring

Every destination is scored 0–100 for a given traveller and travel month.
The score is a weighted blend of eight transparent factors, each itself
scored 0–100:

| Factor | Default weight | How it is computed |
|---|---|---|
| interests | 30 | Share of the traveller's interests present in the destination's tags. |
| budget | 20 | Full marks at/under the daily budget (cheaper scores slightly higher); decays as cost exceeds budget. |
| season | 15 | 100 in a best month; decays by circular distance to the nearest best month. |
| climate | 10 | 100 if the climate is preferred, 25 if not, 60 when no preference is set. |
| rating | 10 | Destination rating / 5. |
| safety | 8 | Safety rating / 5. |
| language | 4 | 100 on a shared language, else 30. |
| crowd | 3 | 100 at/under the traveller's crowd tolerance, decaying above it. |

Adjustments applied after blending (things a weighted average would hide):

- **−10** if safety is below the traveller's minimum.
- **−5** if the traveller has already visited.
- **+3** if the destination is in the traveller's favourites.

Weights are configurable per call:

```python
from tourism_platform.recommender import recommend
recs = recommend(user, destinations, month=10,
                 weights={"interests": 50, "budget": 5})
```

Each `Recommendation` carries `score`, a `breakdown` dict of weighted
per-factor contributions, and `reasons` — short human-readable strings such
as "Matches interests: history, food", "October is a best month to visit",
or "Above daily budget". `recommender.explain(rec)` renders all of it as text.

## Related calculations

- **Seasonal price multiplier**: 1.25× in peak months, 1.10× shoulder,
  1.0× mid, 0.85× off-season (`seasonal.price_multiplier`).
- **Value score**: `rating / avg_cost_per_day × 100` (`analytics.value_score`).
- **Similarity**: Jaccard overlap of tags plus climate and cost closeness
  (`recommender.similar_destinations`).
