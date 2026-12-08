"""Track reading, simplification and fitting — shared by every art surface.

This is the canonical home for the cos-lat projection and the geometry helpers
the hand-built SVG artwork is made of. Before this module existed the same
`track()` / `simplify()` / `path()` lived in three places at once
(`strava-data/dashboard/art_year.py`, `landing/geometry.py`,
`strava-data/tools/poster_40for40.py`), each copy justified by the fact that
importing `dashboard.art_year` drags in `dashboard.config`, which calls
`load_dotenv()` and reads `MAPTILER_KEY`.

`nerd_common` is the designated shared package and both dashboards already
import it, so the duplication is retired here rather than extended.

⚠ Why this module cannot import a path config of its own: `running-log/` and
`strava-data/` each ship a package literally named `dashboard`, and each build
puts its own parent on `sys.path[0]`. `nerd_common` is installed and has no
notion of repo layout. So the per-activity stream directory is **injected** —
call `set_streams_dir(path)` once at import time, or pass `streams_dir=` per
call. There is no default and no guess.

`poster_40for40.py` deliberately still keeps its own copy: it is a standalone
print tool outside every build, and folding it in is a separate change.

Reads use `csv.reader` with header indices rather than `csv.DictReader`. The
art touches every stream on every build (378 files, ~700k rows) and DictReader
builds a dict per row for columns nobody asked for. Output is identical.

Dependency rule: stdlib only. Nothing here may import plotly, numpy, or either
dashboard package.
"""

import csv
import math
import os

# Set by whichever build is running; see the module docstring. Deliberately
# None rather than a guessed path — a wrong default reads as "no streams", and
# every caller here degrades silently on a missing file, so a bad guess would
# surface as art with no marks rather than as an error.
STREAMS_DIR = None


def set_streams_dir(path):
    """Point the stream readers at strava-data/data/streams for this process."""
    global STREAMS_DIR
    STREAMS_DIR = path


# --- privacy zones -----------------------------------------------------------
# Any surface that publishes ABSOLUTE coordinates (the Strava Places hero, the
# Activity Details mini-map) must pass each track through apply_privacy_zones()
# first. Without it ~150 routes start and end on the same doorstep, and the
# page source names the house. Start-shifted art (track() above, the landing
# Route Grid, the e-paper route cards) carries no absolute position and does
# not need it.
#
# The zones themselves are private: privacy_zones.json lives in the private
# data repo (strava-data/data/, see .gitignore), never in this public one. Its
# shape is [{"label": "sd", "lat": .., "lng": .., "radius_m": 500}, ...]. Set
# each center deliberately off the true point (100-200 m): a circle trimmed
# exactly around a house can be reverse-fitted from where the routes are cut,
# which is why Strava offsets its own zones too.
#
# Fail closed. Until set_privacy_zones() has loaded a file, apply_privacy_zones
# raises rather than returning the track untouched, so a build with streams but
# no zone file stops instead of publishing the doorstep. An empty list in the
# file is an explicit "no zones" and is honored.
PRIVACY_ZONES = None


def set_privacy_zones(path):
    """Load privacy_zones.json for this process; a missing file leaves zones unset."""
    global PRIVACY_ZONES
    if not path or not os.path.exists(path):
        PRIVACY_ZONES = None
        return
    import json
    with open(path, encoding="utf-8") as f:
        zones = json.load(f)
    PRIVACY_ZONES = [(float(z["lat"]), float(z["lng"]), float(z["radius_m"]))
                     for z in zones]


# Trimming cuts this far past each radius, so the 5-decimal (~1 m) rounding the
# payloads apply afterwards can never nudge a kept point back inside a zone.
PRIVACY_MARGIN_M = 5.0


def in_privacy_zone(lng, lat, zones=None, margin=0.0):
    """True when (lng, lat) falls inside any zone (cos-lat meters), each
    radius grown by ``margin`` meters."""
    for zlat, zlng, r in (PRIVACY_ZONES if zones is None else zones):
        k = math.cos(math.radians(zlat))
        dx = (lng - zlng) * k * 111320.0
        dy = (lat - zlat) * 110540.0
        rr = r + margin
        if dx * dx + dy * dy <= rr * rr:
            return True
    return False


def apply_privacy_zones(pts):
    """Drop every point inside a zone. Points are sequences whose first two
    items are (lng, lat); anything after is carried through untouched.

    That trims a route's start and end, and a mid-route pass-by just loses the
    points inside (the polyline bridges the gap). Returns None when fewer than
    two points survive, so callers skip the track. Raises if no zone file was
    loaded (see the block comment above).
    """
    if PRIVACY_ZONES is None:
        raise RuntimeError(
            "privacy zones not loaded: strava-data/data/privacy_zones.json is "
            "missing, so absolute GPS would be published untrimmed. Clone the "
            "private data repo (it carries the file) or write [] to opt out.")
    if not PRIVACY_ZONES:
        return list(pts) if len(pts) >= 2 else None
    out = [p for p in pts
           if not in_privacy_zone(p[0], p[1], margin=PRIVACY_MARGIN_M)]
    return out if len(out) >= 2 else None


# One color per palette family (run / mtb / foot / snow / other). Which sport
# is in which family is nerd_common.sports.art_family -- the one sport table.
COLOR = {"run": "#2dd4bf", "mtb": "#f59e0b", "foot": "#a3e635",
         "snow": "#60a5fa", "other": "#f472b6"}


# --- route or spot ----------------------------------------------------------
# Some activities record GPS without going anywhere: a pickleball session is a
# court-sized scribble, a skate is a rink. Drawn as a route they read as noise,
# so every route surface drops them. The test is the track's *spread* -- the
# RMS distance of its points from their centroid -- not a list of sport types,
# so a court or rink sport added later is excluded with no code change.
#
# Measured on every stream when this was set (2026-12): pickleball 3-11 m, a
# pond skate 20 m, the shortest real route (a single stride) 27 m, track repeats
# 61-64 m, every other run / ride / hike / ski 73 m and up. A distance-normalized
# ratio separated worse (track repeats sat near pickleball), so the cut is an
# absolute radius.
SPOT_RADIUS_M = 25.0


def spread_m(pts):
    """RMS distance (meters) of points in meters from their centroid."""
    if not pts:
        return 0.0
    n = len(pts)
    cx = sum(p[0] for p in pts) / n
    cy = sum(p[1] for p in pts) / n
    return math.sqrt(sum((x - cx) ** 2 + (y - cy) ** 2 for x, y in pts) / n)


def latlng_spread_m(lnglats):
    """``spread_m`` for raw ``(lng, lat)`` pairs, via the cos-lat projection."""
    if not lnglats:
        return 0.0
    lat0 = sum(p[1] for p in lnglats) / len(lnglats)
    k = math.cos(math.radians(lat0))
    return spread_m([(lng * k * 111320.0, lat * 110540.0) for lng, lat in lnglats])


def is_route(pts):
    """True when a track in meters goes somewhere (see SPOT_RADIUS_M)."""
    return len(pts) >= 4 and spread_m(pts) >= SPOT_RADIUS_M


def is_route_lnglat(lnglats):
    """``is_route`` for raw ``(lng, lat)`` pairs."""
    return len(lnglats) >= 4 and latlng_spread_m(lnglats) >= SPOT_RADIUS_M


def _open_stream(aid, *want, streams_dir=None):
    """(rows_iter, [column indices]) for one stream, or (None, None).

    A missing stream is normal, not exceptional — callers degrade to fewer
    marks rather than raising.
    """
    base = streams_dir or STREAMS_DIR
    if not base:
        return None, None
    fp = os.path.join(base, str(aid) + ".csv")
    if not os.path.exists(fp):
        return None, None
    f = open(fp, newline="", encoding="utf-8-sig")
    rd = csv.reader(f)
    try:
        hdr = next(rd)
        idx = [hdr.index(c) for c in want]
    except (StopIteration, ValueError):
        f.close()
        return None, None
    return (rd, f), idx


def track(aid, step=6, streams_dir=None, routes_only=True):
    """Lat/lng track projected to local meters, recentered on its own start.

    y is negated so the result is already in SVG's y-down space. Returns [] for
    anything with fewer than four usable points, and -- unless ``routes_only``
    is False -- for a spot activity that never went anywhere (``is_route``).
    """
    handle, idx = _open_stream(aid, "lat", "lng", streams_dir=streams_dir)
    if handle is None:
        return []
    rd, f = handle
    ilat, ilng = idx
    pts = []
    try:
        for i, row in enumerate(rd):
            if i % step or len(row) <= ilng or not row[ilat]:
                continue
            try:
                pts.append((float(row[ilat]), float(row[ilng])))
            except ValueError:
                pass
    finally:
        f.close()
    if len(pts) < 4:
        return []
    lat0 = sum(q[0] for q in pts) / len(pts)
    k = math.cos(math.radians(lat0))
    out = [((lng - pts[0][1]) * k * 111320.0, -(lat - pts[0][0]) * 110540.0)
           for lat, lng in pts]
    if routes_only and not is_route(out):
        return []
    return out


def altitude(aid, n=48, streams_dir=None):
    """A stream's `altitude_m` column resampled to n evenly spaced points.

    Never parses lat/lng — an elevation-only direction should not pay for the
    projection. Nearest-neighbor rather than averaging: a ridgeline wants its
    peaks kept, and an averaging resample rounds them off.
    """
    handle, idx = _open_stream(aid, "altitude_m", streams_dir=streams_dir)
    if handle is None:
        return []
    rd, f = handle
    ia = idx[0]
    vals = []
    try:
        for row in rd:
            if len(row) > ia and row[ia]:
                try:
                    vals.append(float(row[ia]))
                except ValueError:
                    pass
    finally:
        f.close()
    if len(vals) < n:
        return []
    last = len(vals) - 1
    return [vals[round(i * last / (n - 1))] for i in range(n)]


def simplify(pts, eps=0.5):
    """Douglas-Peucker, iterative so a long track cannot blow the stack.

    Must run on points already projected into the units they are drawn in — a
    tolerance means nothing until the points are in that space.
    """
    n = len(pts)
    if n < 3 or eps <= 0:
        return pts
    keep = [False] * n
    keep[0] = keep[n - 1] = True
    stack = [(0, n - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        x1, y1 = pts[i]
        x2, y2 = pts[j]
        dx, dy = x2 - x1, y2 - y1
        norm = math.hypot(dx, dy) or 1e-9
        far, fi = -1.0, -1
        for k in range(i + 1, j):
            x, y = pts[k]
            d = abs(dy * x - dx * y + x2 * y1 - y2 * x1) / norm
            if d > far:
                far, fi = d, k
        if far > eps:
            keep[fi] = True
            stack.append((i, fi))
            stack.append((fi, j))
    return [p for p, k in zip(pts, keep) if k]


def thin(pts, cap):
    """Evenly drop points until at most `cap` remain, always keeping the ends.

    Runs after simplify(): Douglas-Peucker removes what is geometrically
    redundant, this enforces a hard byte budget on what survives.
    """
    n = len(pts)
    if n <= cap or cap < 2:
        return pts
    return [pts[round(i * (n - 1) / (cap - 1))] for i in range(cap)]


def path(pts, nd=1):
    """"M x y L x y …" at `nd` decimal places."""
    if not pts:
        return ""
    fmt = "%%.%df %%.%df" % (nd, nd)
    return "M" + "L".join(fmt % (x, y) for x, y in pts)


def bbox(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def fit(pts, x0, y0, w, h, pad=0.0):
    """Scale points into a box, preserving aspect and centering.

    Aspect is preserved rather than stretched: a route squashed to fill a
    non-square cell stops being the shape that was actually run.
    """
    if not pts:
        return []
    minx, miny, maxx, maxy = bbox(pts)
    sw, sh = max(maxx - minx, 1e-9), max(maxy - miny, 1e-9)
    s = min((w - 2 * pad) / sw, (h - 2 * pad) / sh)
    cx, cy = (minx + maxx) / 2, (miny + maxy) / 2
    return [(x0 + w / 2 + (x - cx) * s, y0 + h / 2 + (y - cy) * s) for x, y in pts]


def rotate(pts, rad):
    c, s = math.cos(rad), math.sin(rad)
    return [(x * c - y * s, x * s + y * c) for x, y in pts]
