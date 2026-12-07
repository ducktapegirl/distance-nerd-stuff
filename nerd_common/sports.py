"""Strava sport types: the one table that groups them, and their display names.

``sport_type`` is never modified. Every row keeps Strava's own value exactly as
the CSV has it ("GravelRide", "TrailRun"), so it is always the label and the
record. Two things are derived from it, both here:

**Grouping** — ``FAMILY`` maps every sport type to one fine-grained family, and
the named groups below are sets of families. A gravel ride is in the ``mtb``
family because its row says so, not because anything renamed it. Code that
groups activities calls ``family_of(row)`` and tests membership in a group;
nothing outside this module compares ``sport_type`` to a literal
(``strava-data/qa.py`` lints for that). The groups, and who reads them:

- ``RUNNING``   — every run-vs-bike split: the dashboard's Running category and
  run records, the feed's ``is_run``, the segment charts' Run group
- ``MTB``       — the dashboard's mountain-bike charts, stats and records
- ``ANY_BIKE``  — the e-paper feed's ``is_bike`` and bike glyph, the Places
  views' bike bucket
- ``PLACES_RUN``, ``SNOW``, ``FOOT`` — the Places buckets and the walker glyph
- ``COURT``     — the e-paper latest card's "on court" label for a spot session
- ``ART_FAMILY`` — the five-color palette of the Art views and the landing tile

The surfaces disagree on purpose about plain ``Ride`` (a bike in the feed and
Places, not on the dashboard's MTB charts); see
``Project Docs/Plans/strava-data/ride-classification-future-work.md``.

To classify a new Strava type, add one row to ``FAMILY``. To change what a
surface counts, edit its group — never add a sport-type list anywhere else.

**Display** — ``sport_name(sport_type)`` is the friendly name every chart,
hover and page shows ("Gravel ride", "Mountain bike ride", "Trail run").

Dependency rule: stdlib only (the landing page and the e-paper feed import it).
"""

import re

# Strava sport_type -> family. Families are fine-grained so that every
# distinction any surface draws today survives; groups below combine them.
FAMILY = {
    "Run": "run",
    "TrailRun": "trail_run",
    "MountainBikeRide": "mtb",
    "GravelRide": "mtb",          # analyzed as mountain biking; label stays "Gravel ride"
    "Ride": "ride",
    "EBikeRide": "ebike",
    "Hike": "hike",
    "Walk": "walk",
    "AlpineSki": "alpine",
    "Snowboard": "snowboard",
    "NordicSki": "nordic",
    "IceSkate": "skate",
    "RockClimbing": "climb",
    "WeightTraining": "weights",
    "Workout": "workout",
    "Pickleball": "pickleball",
    "StandUpPaddling": "paddle",
    "Pilates": "pilates",
}
# A type Strava adds later is its own family (its lowercased name) until it gets
# a row here, so it is never silently merged into another sport.
OTHER = "other"   # the palette bucket for every family ART_FAMILY doesn't list

RUNNING    = frozenset({"run", "trail_run"})
MTB        = frozenset({"mtb"})
ANY_BIKE   = frozenset({"mtb", "ride", "ebike"})
PLACES_RUN = RUNNING | {"walk"}
SNOW       = frozenset({"alpine", "snowboard", "nordic"})
FOOT       = frozenset({"hike", "walk"})
COURT      = frozenset({"pickleball"})   # the latest card says "on court", not "total"

# Family -> one of the five palette families the Art views and landing tile color by.
ART_FAMILY = {
    "run": "run", "trail_run": "run",
    "mtb": "mtb", "ride": "mtb", "ebike": "mtb",
    "hike": "foot", "walk": "foot",
    "alpine": "snow", "snowboard": "snow", "nordic": "snow",
}


def family(sport_type):
    """The family of one Strava sport type (an unlisted type is its own family)."""
    st = (sport_type or "").strip()
    return FAMILY.get(st) or st.lower() or OTHER


def family_of(row):
    """The family of an activity (or segment-effort) row."""
    return family(row.get("sport_type", ""))


def families_of_list(joined):
    """The set of families in a comma-joined sport list, as
    ``segments_summary.csv`` stores it: "GravelRide,MountainBikeRide" -> {"mtb"}."""
    return {family(s) for s in (joined or "").split(",") if s.strip()}


def art_family(row):
    """The palette family (run / mtb / foot / snow / other) of a row."""
    return ART_FAMILY.get(family_of(row), OTHER)


# Strava sport_type -> the name a person reads. Anything unlisted falls back to
# its CamelCase split into a sentence-case phrase, so a new Strava type degrades
# to readable English rather than leaking the enum.
SPORT_NAMES = {
    "Run": "Run",
    "TrailRun": "Trail run",
    "MountainBikeRide": "Mountain bike ride",
    "GravelRide": "Gravel ride",
    "EBikeRide": "E-bike ride",
    "Ride": "Ride",
    "Hike": "Hike",
    "Walk": "Walk",
    "AlpineSki": "Alpine ski",
    "NordicSki": "Nordic ski",
    "BackcountrySki": "Backcountry ski",
    "Snowboard": "Snowboard",
    "IceSkate": "Ice skate",
    "RockClimbing": "Rock climbing",
    "WeightTraining": "Weight training",
    "StandUpPaddling": "Stand-up paddling",
    "Pickleball": "Pickleball",
    "Pilates": "Pilates",
    "Workout": "Workout",
    "VirtualRide": "Virtual ride",
    "VirtualRun": "Virtual run",
}

# "MountainBikeRide" -> "Mountain", "Bike", "Ride". Also splits a run of
# capitals off cleanly, so "SUPRide" would give "SUP", "Ride".
_CAMEL = re.compile(r"[A-Z]+(?![a-z])|[A-Z][a-z]*|[0-9]+")


def sport_name(sport_type):
    """Friendly name for one Strava sport type: "Gravel ride", "Trail run"."""
    st = (sport_type or "").strip()
    if not st:
        return "Activity"
    if st in SPORT_NAMES:
        return SPORT_NAMES[st]
    words = _CAMEL.findall(st)
    if not words:
        return st
    return " ".join([words[0].capitalize()] + [w.lower() for w in words[1:]])


def sport_names(joined):
    """Friendly names for a comma-joined sport list, in the list's order."""
    return ", ".join(sport_name(s) for s in (joined or "").split(",") if s.strip())
