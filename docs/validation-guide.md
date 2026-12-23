# Validation Guide

This guide complements the README and existing documentation for **Tourism Recommendation Platform** (explainable recommendations, itineraries, pricing, reviews and bookings). It records checks that keep changes safe and test scenarios worth adding next.

## Validation checklist

- Verify every recommendation carries an explanation tied to traveller preferences.
- Test budget filtering at exact boundary price and currency rounding.
- Check itineraries never overlap activities; review aggregation handles zero reviews.

## Suggested test additions

- Changing one preference should predictably reorder the top result.
- Cover booking cancellation and refund-state transitions.

## Running the existing tests

From the repository root, run the project's documented test command. For `unittest`-style suites:

```bash
python -m unittest discover -s tests -v
```

If `pytest` is available, `python -m pytest -q` runs the same suite. A change is ready when the full suite passes and new behaviour ships with a test that fails without the change.

## Contribution notes

- Keep examples synthetic and self-contained; do not commit real personal data, credentials or private documents.
- Prefer small, focused commits stating the behaviour changed.
- Update README/API documentation in the same change whenever public behaviour changes.
