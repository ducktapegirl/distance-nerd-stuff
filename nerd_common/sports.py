"""Strava sport types that are analyzed as another sport.

Strava keeps adding finer sport types. A ``GravelRide`` is, for every chart,
card, record and color on these pages, a mountain bike ride — but the label is
worth keeping, so a later view can split gravel out once there are enough of
them. This is the one list of those folds. The raw CSVs under
``strava-data/data/`` keep Strava's own value (the fetch layer is never edited);
each reader canonicalizes rows at load time instead:

- ``strava-data/dashboard/data.py`` (``load_activities``, ``load_segment_efforts``,
  ``load_segments``) — and so every chart, the Art views and ``strava-data/qa.py``
- ``strava-data/dashboard/art_year.py`` (``load``, the standalone proof reader)
- ``strava-data/feed/metrics.py`` (``load``, for both e-paper panels)
- ``landing/data.py`` (``load_strava``)

After ``canonicalize``, ``row["sport_type"]`` is the canonical sport, which is
what every comparison and family map reads, and ``row["sport_type_raw"]`` is
Strava's value. Anything that *names* one activity's sport (a detail panel, a
hover, a haiku's tag line) should read ``sport_type_raw`` so the label survives.

To fold another sport type, add it here — nowhere else.
"""

# Strava sport_type -> the sport it is analyzed as.
SPORT_ALIASES = {
    "GravelRide": "MountainBikeRide",
}


def canonical_sport(sport_type):
    """The sport ``sport_type`` is analyzed as (itself when not aliased)."""
    return SPORT_ALIASES.get(sport_type, sport_type)


def canonicalize(rows):
    """Fold aliased sport types in place, keeping Strava's value in
    ``sport_type_raw``. Idempotent: a row that already carries
    ``sport_type_raw`` is left alone. Returns ``rows``."""
    for r in rows:
        if "sport_type" in r and "sport_type_raw" not in r:
            r["sport_type_raw"] = r["sport_type"]
            r["sport_type"] = canonical_sport(r["sport_type"])
    return rows


def canonical_sport_list(joined):
    """Canonicalize a comma-joined sport list, as ``segments_summary.csv``
    stores it: ``"GravelRide,MountainBikeRide"`` -> ``"MountainBikeRide"``."""
    parts = {canonical_sport(s.strip()) for s in (joined or "").split(",") if s.strip()}
    return ",".join(sorted(parts))


def sport_label(row):
    """Strava's own sport type for one activity, for display."""
    return row.get("sport_type_raw") or row.get("sport_type", "")
