"""Print where routes start and end most often, to choose privacy zones.

Run locally with the private data repo cloned into strava-data/data/:

    uv run python tools/find_home_clusters.py [--radius 150] [--top 8]

It reads every stream's first and last GPS point, greedily clusters them
(points within --radius meters of a cluster's running center join it), and
prints the busiest clusters to the terminal. It writes nothing: the output is
the home location, so copy what you need into strava-data/data/privacy_zones.json
(which lives in the private repo) and nowhere else.

With --check it instead reports, for the current zone file, how many route
endpoints still fall outside every zone but within 2x its radius -- a quick
sanity check that the radius covers the doorstep.

Stdlib only.
"""

import argparse
import csv
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "strava-data", "data")
STREAMS = os.path.join(DATA, "streams")
ZONES = os.path.join(DATA, "privacy_zones.json")


def _dist_m(a, b):
    k = math.cos(math.radians((a[0] + b[0]) / 2))
    return math.hypot((a[1] - b[1]) * k * 111320.0, (a[0] - b[0]) * 110540.0)


def endpoints():
    """[(lat, lng), ...] of every stream's first and last GPS point."""
    out = []
    if not os.path.isdir(STREAMS):
        sys.exit("no streams at %s -- clone the private data repo first" % STREAMS)
    for fn in sorted(os.listdir(STREAMS)):
        if not fn.endswith(".csv"):
            continue
        pts = []
        with open(os.path.join(STREAMS, fn), newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                try:
                    pts.append((float(row["lat"]), float(row["lng"])))
                except (KeyError, TypeError, ValueError):
                    pass
        if pts:
            out += [pts[0], pts[-1]]
    return out


def cluster(points, radius):
    clusters = []                       # [sum_lat, sum_lng, n]
    for p in points:
        for c in clusters:
            if _dist_m(p, (c[0] / c[2], c[1] / c[2])) <= radius:
                c[0] += p[0]; c[1] += p[1]; c[2] += 1
                break
        else:
            clusters.append([p[0], p[1], 1])
    clusters.sort(key=lambda c: (-c[2], c[0], c[1]))
    return [(c[0] / c[2], c[1] / c[2], c[2]) for c in clusters]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--radius", type=float, default=150.0)
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    pts = endpoints()
    if a.check:
        with open(ZONES, encoding="utf-8") as f:
            zones = json.load(f)
        for z in zones:
            c, r = (z["lat"], z["lng"]), z["radius_m"]
            d = [_dist_m(p, c) for p in pts]
            print("%-10s inside %4d   ring r..2r %4d" % (
                z.get("label", "?"), sum(x <= r for x in d),
                sum(r < x <= 2 * r for x in d)))
        return
    print("%d endpoints from %s" % (len(pts), STREAMS))
    for lat, lng, n in cluster(pts, a.radius)[:a.top]:
        print("%5d  %.5f, %.5f" % (n, lat, lng))


if __name__ == "__main__":
    main()
