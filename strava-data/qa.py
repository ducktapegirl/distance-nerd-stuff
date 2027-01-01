"""
Strava Dashboard — static QA script
Run: uv run python strava-data/qa.py  (from repo root)
Exit 0 = all pass, 1 = any fail

Static regression guards only — no browser, no rendering. For dynamic/rendered
issues (camera animation, timing races), see
tools/qa-checks/places-hero-dynamic.py instead.
"""
import re
import sys
from pathlib import Path

from dashboard.config import OUT_HTML
from dashboard.data import load_activities
from dashboard.charts_places import _passport_data, _away_clusters, _peaks_data
from nerd_common.segments import EXCLUDED_SEGMENTS
from nerd_common.sports import family as _sport_family
from dashboard.art_year import prepare as _art_prepare, scale_of as _art_scale_of, year_layer as _art_year_layer

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
HTML_PATH = Path(OUT_HTML)

# ---------------------------------------------------------------------------
# Loaders
# ---------------------------------------------------------------------------

def load_html() -> str:
    return HTML_PATH.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# GROUP A — Places hero: HTML/JS structure
# ---------------------------------------------------------------------------

def check_places_no_duplicate_route(rows, html):
    """
    drawGlow()'s canvas route pass must stay gated behind `if(!curActivity){`,
    or the 2D canvas overlay and the GL terrain route layer both draw the same
    track -- two overlapping lines in the activity's sport color plus the GL
    layer's accent color (fixed in d2b2fba). Regressing this means deleting
    or loosening that guard, which is a straight text match, not a rendering
    question -- no browser needed to catch it.
    """
    m = re.search(r'function drawGlow\(\)\s*\{', html)
    if m is None:
        return False, 'drawGlow() function not found in HTML'
    # Scan forward from drawGlow() to the guard, then confirm the guard
    # actually wraps the TRACKS-drawing loop (not just present somewhere later
    # in the file).
    fn_region = html[m.end(): m.end() + 4000]
    guard_m = re.search(r'if\s*\(\s*!\s*curActivity\s*\)\s*\{', fn_region)
    if guard_m is None:
        return False, 'drawGlow() no longer gates its route pass on !curActivity'
    tracks_m = re.search(r'for\s*\(\s*var\s+ti\s*=\s*0\s*;\s*ti\s*<\s*TRACKS\.length', fn_region)
    if tracks_m is None:
        return False, 'TRACKS drawing loop not found in drawGlow()'
    if tracks_m.start() < guard_m.start():
        return False, 'TRACKS loop is not inside the !curActivity guard'
    return True, 'drawGlow() route pass still gated on !curActivity'


def check_places_terrain_pitch_baked_into_fit(rows, html):
    """
    frameBounds() must set `pitch` inside the `opts` object it builds for its
    own immediate fitBounds() call, not defer to a separate easeTo() after the
    fit lands -- a standalone pitch easeTo calls stop() internally and kills
    an in-flight framing move (the "two clicks to zoom in" bug, fixed by
    folding pitch into the fit itself). Regressing this means reintroducing a
    second camera animation that races the first.

    Scoped specifically to the `var opts = {...}` object literal (not
    "somewhere in the function body") -- frameBounds() also re-sets `pitch`
    on a *held* framing move replayed later via onStyleSettled(), and a
    sabotage test showed that occurrence alone is enough to pass a looser
    "pitch: appears somewhere in this function" check even when the primary
    immediate-fit path has been broken.
    """
    m = re.search(r'function frameBounds\([^)]*\)\s*\{', html)
    if m is None:
        return False, 'frameBounds() function not found in HTML'
    fn_region = html[m.end(): m.end() + 1500]
    opts_m = re.search(r'var\s+opts\s*=\s*\{(.*?)\}\s*;', fn_region, re.DOTALL)
    if opts_m is None:
        return False, 'frameBounds() no longer builds a var opts = {...} literal'
    if not re.search(r'\bpitch\s*:', opts_m.group(1)):
        return False, 'frameBounds()\'s opts object no longer sets pitch'
    return True, 'frameBounds() bakes pitch into its opts object'


# ---------------------------------------------------------------------------
# GROUP B — Places hero: multi-day trip data integrity
# ---------------------------------------------------------------------------

# curated trip signature -> expected day count. Ground-truthed against the
# live CSV (strava-data/data/activities.csv) at the time this test was
# written: Maine Hut Trail is 3 separate day activities; Stanley Park is 2
# same-day activities (a run + a bike ride). If the roster of Strava
# activities changes (new trip days added, re-titled, etc.) these numbers
# may need updating -- that's expected drift, not a false positive.
def _trip_cluster_for(clusters, act_id):
    """The _away_clusters() cluster containing a passport slot's signature id."""
    for c in clusters:
        if any(str(r["id"]) == str(act_id) for _, _, r in c):
            return c
    return None


def check_multiday_trip_day_counts(rows, html):
    """
    A featured stamp's "days" must cover EVERY member of its _away_clusters()
    cluster -- the cluster is the trip. `sig` selects the signature activity
    whose GPS drives the thumbnail; it must never filter the route set.

    97addbf filtered days by sig, which only ever worked for Maine Hut (whose
    activities happen to be named "Maine Hut Trail Day 1/2/3"). Every other
    trip drew a subset of the ground its own camera box, date span and sport
    tags claim -- Whitney drew 1 day of 3, Stanley Park 2 of 6 (both the same
    calendar day), so a "Sep 29 - Oct 2" trip rendered as a single morning.

    Checked against the cluster rather than hardcoded per-trip counts so the
    guard keeps working as data grows; the pinned counts below are a second,
    coarser tripwire for the specific trips in the bug report.
    """
    featured, brief, pc, n_states, n_prov = _passport_data(rows)
    clusters = _away_clusters(rows)

    failures, seen = [], {}
    for f in featured:
        p = pc.get(f["slot"], {})
        days = p.get("days", [])
        caption = f.get("caption") or f["slot"]
        c = _trip_cluster_for(clusters, p.get("id"))
        if c is None:
            failures.append(f'{caption!r}: signature activity is in no away-cluster')
            continue
        seen[caption] = len(days)
        if len(days) != len(c):
            failures.append(f'{caption!r}: days={len(days)}, cluster has {len(c)} '
                            f'members -- the whole cluster is the trip')

    # Coarser tripwire for the two trips this regression was reported against.
    for sig, expected in (("Whitney", 3), ("Stanley Park", 6), ("Maine Hut", 3)):
        hit = [n for cap, n in seen.items() if sig.lower() in cap.lower()]
        if not hit:
            failures.append(f'{sig!r}: trip not found in featured passport stamps')
        elif hit[0] != expected:
            failures.append(f'{sig!r}: days={hit[0]}, expected {expected}')

    if failures:
        return False, '; '.join(failures)
    return True, f'{len(seen)} trips, every day of every cluster drawn'


def check_trip_fly_box_contains_route(rows, html):
    """
    A stamp's camera box must contain every line the hero draws for it.

    The box used to be built from activity START points, which are one END of a
    route -- so a trip could clip its own line (Whitney's route reaches
    -118.2970W; its start-point box stopped at -118.2903W). Combined with the
    sig filter this is what made the bug read as "the route didn't render":
    geometry framed off-screen looks identical to geometry that is missing.
    """
    featured, brief, pc, n_states, n_prov = _passport_data(rows)
    failures = []
    for f in featured:
        p = pc.get(f["slot"], {})
        fly, days = p.get("fly"), p.get("days", [])
        if not fly or not days:
            continue
        lats, lngs = [], []
        for d in days:
            c = d["c"]
            lngs += c[0::2]
            lats += c[1::2]
        if not lats:
            continue
        if not (fly["lat0"] <= min(lats) and fly["lat1"] >= max(lats)
                and fly["lng0"] <= min(lngs) and fly["lng1"] >= max(lngs)):
            failures.append(
                f'{(f.get("caption") or f["slot"])!r}: route lat '
                f'[{min(lats):.4f},{max(lats):.4f}] lng [{min(lngs):.4f},{max(lngs):.4f}] '
                f'escapes fly box {fly}')
    if failures:
        return False, '; '.join(failures)
    return True, f'{len(featured)} trip boxes each contain their whole route'


def check_peaks_do_not_clobber_trip_fly_box(rows, html):
    """
    Passport and peaks publish into ONE id-keyed window.placesFlyTargets and do
    collide (Mt. Whitney is both a 3-day trip and two peak rows). Peaks is
    emitted second (page.py), so before `flypri` it silently won -- a
    '#places?a=<whitney>' deep link framed the summit day alone and left the
    trip's other two days drawn but off-screen.

    Guards both halves: the payload carries a priority, and the publish loop
    actually honors it rather than last-writer-wins.
    """
    _f, _b, pc, _s, _p = _passport_data(rows)
    _pk, pd = _peaks_data(rows)

    trip_pri = {str(v["id"]): v for v in pc.values() if v.get("id") and v.get("fly")}
    peak_pri = {str(v["id"]): v for v in pd.values() if v.get("id") and v.get("fly")}
    shared = sorted(set(trip_pri) & set(peak_pri))
    if not shared:
        return False, ('No id appears in both the passport and peaks payloads -- this '
                       'guard\'s fixture assumption no longer holds; re-check against '
                       'current data rather than deleting it')

    failures = []
    for aid in shared:
        t, k = trip_pri[aid], peak_pri[aid]
        if not t.get("flypri", 0) > k.get("flypri", 0):
            failures.append(f'{aid}: passport flypri={t.get("flypri")} does not beat '
                            f'peaks flypri={k.get("flypri")}')

    if "window.placesFlyPri" not in html:
        failures.append("publish loop is not priority-gated (no window.placesFlyPri)")
    if re.search(r"var e = PC\[s\];\s*if\(e && e\.id && e\.fly\)\{\s*window\.placesFlyTargets",
                 html):
        failures.append("publish loop still does last-writer-wins on placesFlyTargets")

    if failures:
        return False, '; '.join(failures)
    return True, (f'{len(shared)} colliding id(s) ({", ".join(shared)}); '
                  f'trip box wins, loop priority-gated')


def check_places_superlatives_still_true(rows, html):
    """
    The record-book values and trip badges are hand-written copy that makes a
    claim about the data ("Northernmost · 49.3°N"). Counts are left to the build
    to compute and are never pinned; claims like these are the one kind of
    hardcoded number worth guarding, because a new trip can make them false.

    The expected values are derived from activities.csv here, then compared
    against every place the copy lives -- the dashboard's _PEAKS_DEF, the
    passport badges, the hero label detail lines, and feed/places.py's
    duplicate PEAKS list.
    """
    from dashboard import charts_places as cp
    from feed import places as feed_places

    def ft(m):
        return round(m * 3.28084)

    def num(r, k):
        return cp.mf(r.get(k)) or 0

    away = [r for r in rows if cp._act_latlng(r) and cp._act_home(r) is None]
    highest = max(rows, key=lambda r: num(r, "elev_high_m"))
    climb = max(rows, key=lambda r: num(r, "total_elevation_gain_m"))
    north = max(away, key=lambda r: cp._act_latlng(r)[0])
    east = max(away, key=lambda r: cp._act_latlng(r)[1])
    giant = cp._find_act(rows, "San Jacinto")

    truth = {
        "HIGHEST POINT": ("{:,} ft".format(ft(num(highest, "elev_high_m"))), highest),
        "LONGEST SINGLE CLIMB": ("{:,} ft".format(ft(num(climb, "total_elevation_gain_m"))), climb),
        "NORTHERNMOST": ("%.1f°N" % cp._act_latlng(north)[0], north),
        "EASTERNMOST": ("%.1f°W" % -cp._act_latlng(east)[1], east),
    }
    if giant is not None:
        truth["HOME-ADJACENT GIANT"] = (
            "{:,} ft".format(int(round(ft(num(giant, "elev_high_m")), -2))), giant)

    hint = ("edit charts_places.py (_PEAKS_DEF, _PASSPORT_TRIPS badges, _*_DETAIL) "
            "and feed/places.py PEAKS together")
    failures = []

    copies = [("_PEAKS_DEF", d["overline"], d["value"]) for d in cp._PEAKS_DEF]
    copies += [("feed PEAKS", o, v) for o, v, _t in feed_places.PEAKS]
    for where, overline, value in copies:
        if overline in truth and truth[overline][0] != value:
            want, act = truth[overline]
            failures.append(f'{where} {overline} says {value!r}, data says {want!r} '
                            f'({act.get("name")})')

    badges = {"hi": "HIGHEST POINT", "north": "NORTHERNMOST", "east": "EASTERNMOST"}
    for spec in cp._PASSPORT_TRIPS:
        if spec["badge"] and spec["badge"][0] in badges:
            want = truth[badges[spec["badge"][0]]][0]
            if want not in spec["badge"][1]:
                failures.append(f'{spec["sig"]!r} badge {spec["badge"][1]!r} lacks {want!r}')
    for name, detail, key in (("_SIERRA_DETAIL", cp._SIERRA_DETAIL, "HIGHEST POINT"),
                              ("_VANCOUVER_DETAIL", cp._VANCOUVER_DETAIL, "NORTHERNMOST")):
        if truth[key][0] not in detail:
            failures.append(f'{name} {detail!r} lacks {truth[key][0]!r}')

    if failures:
        return False, '; '.join(failures) + ' -- ' + hint
    return True, f'{len(truth)} superlatives match the data in every copy'


def check_art_theme_vars(rows, html):
    """
    The Art tab's year clock is themed by CSS custom properties (--art-*)
    cascading into an inline SVG, not by applyChartTheme() -- see
    dashboard-spec.md "Art tab" > Rules this view has that the others do not.
    A literal hex slipping back into the interactive path renders as black,
    which is nearly invisible next to the dark ground in a screenshot but
    obvious in the source, so this guards the source directly: no literal
    color attributes inside #art-svg, both theme blocks declare the same
    --art-* names (a token added to one and forgotten in the other is
    invisible in a single-theme screenshot), and the static/print path (which
    must stay literal -- rasterizers don't implement var()) never emits var(.
    """
    svg_m = re.search(r'<svg id="art-svg".*?</svg>', html, re.DOTALL)
    if not svg_m:
        return False, 'no <svg id="art-svg"> found in built HTML'
    svg = svg_m.group(0)

    style_m = re.search(r'<style>(.*?--art-run.*?)</style>', html, re.DOTALL)
    if not style_m:
        return False, 'no art <style> block found (no --art-run in any <style>)'
    style = style_m.group(1)

    failures = []

    literal = sorted(set(re.findall(r'(?:stroke|fill|stop-color)="(#[0-9a-fA-F]+)"', svg)))
    if literal:
        failures.append(f"literal hex color(s) in #art-svg: {literal}")

    if "--art-" not in svg:
        failures.append("no --art-* custom property referenced inside #art-svg")

    root_m = re.search(r':root\{([^}]*)\}', style)
    light_m = re.search(r':root\.light\{([^}]*)\}', style)
    root_names = set()
    if not root_m or not light_m:
        failures.append("could not find both :root and :root.light token blocks")
    else:
        root_names = set(re.findall(r'(--art-[\w-]+)\s*:', root_m.group(1)))
        light_names = set(re.findall(r'(--art-[\w-]+)\s*:', light_m.group(1)))
        if root_names != light_names:
            failures.append(
                f":root and :root.light --art-* sets differ -- "
                f"only in :root: {sorted(root_names - light_names)}, "
                f"only in :root.light: {sorted(light_names - root_names)}")

    if "ARTBG" in html:
        failures.append('"ARTBG" placeholder leaked into the built HTML')
    if "background:var(--art-bg)" not in html:
        failures.append("#art-svg background is not background:var(--art-bg)")

    legend_m = re.search(r'<div class="art-bar" id="art-legend">(.*?)</div>', html, re.DOTALL)
    if legend_m and 'style="background:#' in legend_m.group(1):
        failures.append("legend swatch still uses an inline literal background")

    acts = _art_prepare(list(rows))
    if not acts:
        failures.append("no activities to exercise the static year_layer() path")
    else:
        year = acts[0]["yr"]
        year_acts = [a for a in acts if a["yr"] == year]
        static = _art_year_layer(year_acts, {}, year, _art_scale_of(year_acts, {}),
                                 interactive=False, visible=True)
        if "var(" in static:
            failures.append("year_layer(interactive=False) leaked var( into its output")

    if failures:
        return False, '; '.join(failures)
    return True, f'{len(root_names)} --art-* tokens, equal in :root and :root.light'


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

def check_art_full_screen(rows, html):
    """Every Art piece is wrapped in a full-screen stage, and the shared
    CSS/JS (nerd_common.art_fullscreen) is on the page exactly once -- a second
    copy would bind the click handler twice, opening and closing in one click."""
    bad = [i for i in ("art-svg", "co-svg", "sg-svg", "tg-svg")
           if not re.search(r'<div class="afs-stage[^>]*>\s*<div class="afs-frame">\s*'
                            r'<svg id="%s"' % i, html)]
    if bad:
        return False, "not in a full-screen stage: %s" % ", ".join(bad)
    n = html.count("new CustomEvent('afs-change')")
    if n != 1:
        return False, "full-screen script on the page %d times, expected 1" % n
    return True, "all pieces wrapped, shared script present once"


def check_new_art_theme_vars(rows, html):
    """
    The same both-themes guard as check_art_theme_vars, for the three pieces
    added alongside the year clock: Contour Field (--co-*), Signature Route
    (--sg-*) and Tangle (--tg-*).

    Each ships its own <style> carrying a :root / :root.light pair. A token
    declared in only one of them is invisible in a single-theme screenshot and
    ships the light theme broken, which is exactly the failure this catches.
    Every piece must also actually reference its own custom properties in the
    SVG rather than falling back to literals.
    """
    failures = []
    for prefix, svg_id in (("co", "co-svg"), ("sg", "sg-svg"), ("tg", "tg-svg")):
        probe = "--%s-" % prefix
        style_m = re.search(r"<style>([^<]*?%s[\w-]+\s*:.*?)</style>" % probe,
                            html, re.DOTALL)
        if not style_m:
            failures.append("no <style> block declaring %s* tokens" % probe)
            continue
        style = style_m.group(1)
        root_m = re.search(r":root \{([^}]*)\}", style)
        light_m = re.search(r":root\.light \{([^}]*)\}", style)
        if not root_m or not light_m:
            failures.append("%s: missing :root or :root.light block" % prefix)
            continue
        pat = r"(--%s-[\w-]+)\s*:" % prefix
        root_names = set(re.findall(pat, root_m.group(1)))
        light_names = set(re.findall(pat, light_m.group(1)))
        if root_names != light_names:
            failures.append(
                "%s: :root and :root.light token sets differ -- "
                "only in :root: %s, only in :root.light: %s"
                % (prefix, sorted(root_names - light_names),
                   sorted(light_names - root_names)))
        if not re.search(r'<svg id="%s"' % svg_id, html):
            failures.append("no <svg id=\"%s\"> in the built HTML" % svg_id)
        elif probe not in html:
            failures.append("%s never referenced in the page" % probe)

    if failures:
        return False, "; ".join(failures)
    return True, "co/sg/tg tokens declared in both :root and :root.light"


# ---------------------------------------------------------------------------
# GROUP C — Excluded segments
# ---------------------------------------------------------------------------

def check_excluded_segments_absent(rows, html):
    """
    A segment listed in nerd_common.segments.EXCLUDED_SEGMENTS must not reach
    any built page: not the dashboard, and not the e-paper outputs when they
    have been built alongside it. The loaders drop those rows, so a hit here
    means a new reader is going straight to the CSV.
    """
    from html import escape
    out_dir = HTML_PATH.parent
    pages = {HTML_PATH.name: html}
    for name in ("feed.xml", "feed.json", "epaper.html", "epaper-all.html",
                 "epaper_xiao.html", "epaper_xiao-all.html", "feed_xiao.xml"):
        p = out_dir / name
        if p.exists():
            pages[name] = p.read_text(encoding="utf-8")
    hits = []
    for seg_name in EXCLUDED_SEGMENTS.values():
        needles = {seg_name, escape(seg_name), escape(seg_name, quote=False)}
        for page, text in pages.items():
            if any(n in text for n in needles):
                hits.append("%r in %s" % (seg_name, page))
    if hits:
        return False, "; ".join(hits)
    return True, "%d excluded segment(s) absent from %d page(s)" % (
        len(EXCLUDED_SEGMENTS), len(pages))


def check_calendar_record_marks(rows, html):
    """
    The Overview calendar marks each family's all-time longest and
    most-climbing activity (Run+TrailRun, MountainBikeRide, Hike). Recompute
    those from the CSV independently of dashboard.data.activity_records and
    require that the cells carrying data-records are exactly those days, each
    with the right metric and value, and that the retired single "longest day"
    star is gone.
    """
    from html import unescape
    # Groups of sport families (nerd_common.sports): gravel rides are "mtb".
    fams = {"run": {"run", "trail_run"}, "bike ride": {"mtb"}, "hike": {"hike"}}
    want = {}   # date -> set of "metric:value"
    for noun, types in fams.items():
        fr = [r for r in rows if _sport_family(r["sport_type"]) in types]
        for metric, col in (("dist", "distance_km"), ("elev", "total_elevation_gain_m")):
            vals = [(float(r[col] or 0), r["start_date_local"][:10], int(r["id"])) for r in fr]
            vals = [v for v in vals if v[0] > 0]
            if not vals:
                continue
            top = max(v[0] for v in vals)
            # Ties go to the earliest activity, then the lowest id.
            date = min((v for v in vals if v[0] == top), key=lambda v: (v[1], v[2]))[1]
            value = (f"{top * 0.621371:.1f} mi" if metric == "dist"
                     else f"{round(top * 3.28084):,} ft")
            want.setdefault(date, set()).add(f"{metric}:{value}")
    got = {}
    for m in re.finditer(r'data-date="([\d-]+)"[^>]*?data-records="([^"]*)"', html):
        got[m.group(1)] = {e.split(":", 1)[0] + ":" + e.rsplit(" · ", 1)[-1]
                           for e in unescape(m.group(2)).split("|")}
    problems = []
    if set(got) != set(want):
        problems.append("marked days %s, expected %s" % (sorted(got), sorted(want)))
    for d in sorted(set(got) & set(want)):
        if got[d] != want[d]:
            problems.append("%s: %s != %s" % (d, sorted(got[d]), sorted(want[d])))
    if 'class="hm-star"' in html or "(longest day)" in html:
        problems.append("retired longest-day star still present")
    if problems:
        return False, "; ".join(problems)
    n = sum(len(v) for v in want.values())
    return True, "%d record(s) on %d day(s) match the CSV" % (n, len(want))


# ---------------------------------------------------------------------------
# GROUP — Sports: one family table, friendly names
# ---------------------------------------------------------------------------

_REPO = Path(__file__).resolve().parent.parent
# Every module that groups activities by sport. nerd_common/sports.py is the one
# place a Strava sport type may be compared to a literal, so it is not scanned.
_SPORT_LINT_DIRS = ("strava-data/dashboard", "strava-data/feed", "landing")


def _plotly_specs(html):
    """{div_id: spec} for every lazily rendered Plotly chart on the page."""
    import json
    out = {}
    for div_id, payload in re.findall(
            r'<script type="application/json" data-plotly-spec="([^"]+)">(.*?)</script>',
            html, re.S):
        out[div_id] = json.loads(payload.replace("<\\/", "</"))
    return out


def _act_data(html):
    import json
    m = re.search(r"var ACT_DATA\s*=\s*(\{.*?\});\n", html, re.S)
    return json.loads(m.group(1)) if m else None


def check_sport_grouping_uses_family_table(rows, html):
    """
    Sport grouping goes through nerd_common.sports (FAMILY + named groups), never
    through a sport-type literal: a hand-written ("Run", "TrailRun") or
    == "MountainBikeRide" is how GravelRide was missed everywhere at once. Lint
    the grouping modules (Python and the page JS in template.py) for a Strava
    sport type compared with ==, !=, === or in, then confirm the built page
    gives every activity the family the table assigns it.
    """
    from nerd_common.sports import FAMILY
    names = "|".join(sorted(FAMILY, key=len, reverse=True))
    cmp_lit = re.compile(r"""(==|!=)=?\s*["'](%s)["']""" % names)
    in_lit = re.compile(r"""\bin\s*[\(\[\{]\s*["'](%s)["']""" % names)
    in_const = re.compile(r"""sport_type["']\]?\)?\s*(not\s+)?in\s+[A-Z_]*(_TYPES|_SPORTS)\b""")
    hits = []
    for d in _SPORT_LINT_DIRS:
        for path in sorted((_REPO / d).rglob("*.py")):
            for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                code = line.split("#", 1)[0] if not line.lstrip().startswith(("'", '"')) else line
                if cmp_lit.search(code) or in_lit.search(code) or in_const.search(code):
                    hits.append("%s:%d" % (path.relative_to(_REPO).as_posix(), i))
    if hits:
        return False, "sport type compared to a literal (use nerd_common.sports): " + ", ".join(hits[:8])

    acts = _act_data(html)
    if acts is None:
        return False, "ACT_DATA not found in the built page"
    wrong = [r["id"] for r in rows
             if str(r["id"]) in acts and acts[str(r["id"])].get("fam") != _sport_family(r["sport_type"])]
    if wrong:
        return False, "ACT_DATA family disagrees with FAMILY for: " + ", ".join(wrong[:8])
    return True, "no sport-type literals in %d dirs; %d activities grouped by FAMILY" % (
        len(_SPORT_LINT_DIRS), len(acts))


def check_no_raw_sport_names(rows, html):
    """
    No Strava enum ("TrailRun", "GravelRide") reaches text a person reads: the
    detail-panel / search labels in ACT_DATA, and every chart's hover text,
    text labels and legend names. One-word types (Run, Hike) are their own
    friendly name, so only multi-word types are looked for.
    """
    camel = sorted({r["sport_type"] for r in rows
                    if len(re.findall(r"[A-Z][a-z]+", r["sport_type"])) > 1})
    if not camel:
        return True, "no multi-word sport types in the data"
    pat = re.compile(r"\b(%s)\b" % "|".join(camel))
    found = {}

    def scan(where, text):
        if isinstance(text, str):
            for m in pat.findall(text):
                found.setdefault(m, where)
        elif isinstance(text, (list, tuple)):
            for t in text:
                scan(where, t)

    acts = _act_data(html) or {}
    for a in acts.values():
        scan("ACT_DATA label", a.get("label"))
    for div_id, spec in _plotly_specs(html).items():
        for tr in spec.get("data", []):
            for key in ("text", "hovertext", "name"):
                scan(div_id, tr.get(key))
    if found:
        return False, "raw sport type shown: " + ", ".join(
            "%s in %s" % (k, v) for k, v in sorted(found.items()))
    return True, "%d multi-word sport type(s) absent from labels and %d charts" % (
        len(camel), len(_plotly_specs(html)))


def check_segment_prs_top20(rows, html):
    """
    The Top-20 segments chart shows the 20 most-ridden/-run segments that it can
    chart, and no fewer. Recomputed here from the raw segments_summary.csv: a
    segment is Run when every effort's family is run/trail_run, MTB when it holds
    an mtb effort (mountain bike or gravel) and nothing but mtb/ride besides;
    ties break on segment id. Until this check, mixed lists such as
    "GravelRide,MountainBikeRide" or "Run,TrailRun" silently dropped bars.
    """
    import csv
    from dashboard.config import SEG_CSV
    from nerd_common.segments import drop_excluded
    with open(SEG_CSV, encoding="utf-8-sig") as f:
        segs = drop_excluded(csv.DictReader(f))

    def eligible(types):
        fams = {_sport_family(t) for t in (types or "").split(",") if t.strip()}
        if not fams:
            return False
        run = fams <= {"run", "trail_run"}
        mtb = "mtb" in fams and fams <= {"mtb", "ride"}
        return run or mtb

    cands = [s for s in segs if s.get("effort_count") and s.get("best_time_s")
             and eligible(s.get("sport_types"))]
    cands.sort(key=lambda s: (-int(s["effort_count"]), int(s["segment_id"])))
    want = {s["segment_name"] for s in cands[:20]}
    n_want = min(20, len(cands))

    spec = _plotly_specs(html).get("chart-segs")
    if spec is None:
        return False, "chart-segs spec not found in the built page"
    got = []
    for tr in spec.get("data", []):
        for t in tr.get("hovertext") or []:
            got.append(t.split("<br>", 1)[0])
    problems = []
    if len(got) != n_want:
        problems.append("%d bars, expected %d" % (len(got), n_want))
    missing, extra = want - set(got), set(got) - want
    if missing:
        problems.append("missing: " + ", ".join(sorted(missing)[:5]))
    if extra:
        problems.append("unexpected: " + ", ".join(sorted(extra)[:5]))
    if problems:
        return False, "; ".join(problems)
    return True, "%d bars, matching the CSV's top %d chartable segments" % (len(got), n_want)


# ---------------------------------------------------------------------------
# GROUP P — Privacy: what the public site must never carry
# ---------------------------------------------------------------------------

_NUM_ARRAY_RE = re.compile(r"\[\s*-?\d+(?:\.\d+)?(?:\s*,\s*-?\d+(?:\.\d+)?)+\s*\]")


def check_privacy_zones_respected(rows, html):
    """
    No coordinate the page publishes may fall inside a private zone
    (strava-data/data/privacy_zones.json, which lives in the private data
    repo). Scans every numeric array literal in the whole page and reads it as
    aligned pairs (items 0-1, 2-3, ...) in both (lng, lat) and (lat, lng)
    order, so it catches GEO_DATA's flat coords, PD.tracks and any future
    emitter of absolute GPS without knowing their keys.

    Pairs must be aligned: reading across pairs (one point's lat with the next
    point's lng) invents corner points that sit inside a zone near its edge
    even though no route went there. Arrays keyed `bbox` are skipped: a
    trimmed route's bbox corner can sit in a zone without the route visiting
    it, and it reveals no point the route actually passed.
    """
    from dashboard.config import PRIVACY_ZONES_JSON
    from nerd_common import geometry as G
    G.set_privacy_zones(PRIVACY_ZONES_JSON)
    if G.PRIVACY_ZONES is None:
        return False, "privacy_zones.json missing -- cannot verify the page"
    if not G.PRIVACY_ZONES:
        return True, "zone file is an explicit [] -- nothing to check"
    hits = pairs = 0
    for m in _NUM_ARRAY_RE.finditer(html):
        if re.search(r"bbox\"?\s*:\s*$", html[max(0, m.start() - 12):m.start()]):
            continue            # a box, not a point -- see the docstring
        nums = [float(x) for x in m.group()[1:-1].split(",")]
        for a, b in zip(nums[0::2], nums[1::2]):
            pairs += 1
            if G.in_privacy_zone(a, b) or G.in_privacy_zone(b, a):
                hits += 1
    if hits:
        return False, "%d coordinate pair(s) inside a privacy zone" % hits
    if pairs < 1000:
        return False, "only %d numeric pairs found -- payload shape changed?" % pairs
    return True, "%d pairs scanned, none inside %d zone(s)" % (
        pairs, len(G.PRIVACY_ZONES))


def check_no_personal_identifiers(rows, html):
    """
    Every published page (the Pages root, running-log/) is free of the
    athlete's last name and of the private words in privacy_terms.json (home
    ZIP, neighborhood). Both are read from the private data repo, so none of
    them is ever written into this public repo, this file included. The feed
    once titled its RSS with the full name and the Journey cards once started
    "out of" the ZIP.

    Fails closed like the zone check: with no privacy_terms.json there is
    nothing to check against, and a pass would be meaningless.
    """
    import json
    from dashboard.config import DATA_DIR, PRIVACY_TERMS_JSON
    try:
        with open(PRIVACY_TERMS_JSON, encoding="utf-8") as f:
            terms = [w.strip() for w in json.load(f).get("words", []) if w.strip()]
    except OSError:
        return False, "privacy_terms.json missing -- cannot verify the pages"
    try:
        with open(Path(DATA_DIR) / "athlete.json", encoding="utf-8") as f:
            last = (json.load(f).get("lastname") or "").strip()
        if last:
            terms.append(last)
    except OSError:
        pass
    if not terms:
        return False, "no private words to check -- privacy_terms.json is empty"
    # Lookarounds, not \b: a decimal point is a word boundary, so \b<zip>\b
    # would match inside a coordinate whose digits happen to contain it. The
    # trailing side allows a period, so a word that ends a sentence still counts.
    words = ["(?<![\\w.])%s(?!\\w)" % re.escape(t) for t in terms]
    pat = re.compile("|".join(words), re.IGNORECASE)
    root = HTML_PATH.parent
    exts = {".html", ".xml", ".json"}
    bad = []
    n = 0
    for p in sorted(root.rglob("*")):
        if p.suffix not in exts or not p.is_file() or "source" in p.relative_to(root).parts:
            continue
        n += 1
        if pat.search(p.read_text(encoding="utf-8", errors="replace")):
            bad.append(str(p.relative_to(root)))
    if bad:
        return False, "identifier found in: " + ", ".join(bad[:6])
    return True, "%d published page(s) clean (%d pattern(s))" % (n, len(words))


CHECKS = [
    ("Privacy",                  check_privacy_zones_respected),
    ("Privacy",                  check_no_personal_identifiers),
    ("Places Hero -- HTML/JS",   check_places_no_duplicate_route),
    ("Places Hero -- HTML/JS",   check_places_terrain_pitch_baked_into_fit),
    ("Places Hero -- Trip Data", check_multiday_trip_day_counts),
    ("Places Hero -- Trip Data", check_trip_fly_box_contains_route),
    ("Places Hero -- Trip Data", check_peaks_do_not_clobber_trip_fly_box),
    ("Places Hero -- Trip Data", check_places_superlatives_still_true),
    ("Art -- Theme",             check_art_theme_vars),
    ("Art -- Theme",             check_new_art_theme_vars),
    ("Art -- Theme",             check_art_full_screen),
    ("Segments -- Exclusions",   check_excluded_segments_absent),
    ("Overview -- Calendar",     check_calendar_record_marks),
    ("Segments -- Top 20",       check_segment_prs_top20),
    ("Sports -- Family table",   check_sport_grouping_uses_family_table),
    ("Sports -- Display names",  check_no_raw_sport_names),
]


def _print_results(results):
    width = 62
    print()
    print("+" + "-" * width + "+")
    print("|" + "  Strava Dashboard -- QA Report".center(width) + "|")
    print("+" + "-" * width + "+")

    current_group = None
    passed_count = 0
    for group, fn_name, passed, message in results:
        if group != current_group:
            print(f"\n{group}")
            current_group = group
        status = "PASS" if passed else "FAIL"
        label = fn_name.replace("check_", "")
        print(f"  {status}  {label:<38}  {message}")
        if passed:
            passed_count += 1

    total = len(results)
    print()
    print("-" * (width + 2))
    overall = "PASSED" if passed_count == total else "FAILED"
    print(f"Result: {passed_count}/{total} {overall}")
    print()


def run_all() -> bool:
    rows = load_activities()
    html = load_html()

    results = []
    all_pass = True
    for group, fn in CHECKS:
        passed, message = fn(rows, html)
        results.append((group, fn.__name__, passed, message))
        if not passed:
            all_pass = False

    _print_results(results)
    return all_pass


def main():
    all_pass = run_all()
    sys.exit(0 if all_pass else 1)


if __name__ == "__main__":
    main()
