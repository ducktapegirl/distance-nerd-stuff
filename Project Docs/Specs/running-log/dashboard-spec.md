# Running Log Dashboard — Build Spec

The single hand-off artifact for the Running Log dashboard's agentic pipeline (the
`/dashboard running-log` workflow — see the repo-root `AGENTS.md`). Read-only pipeline
agents produce spec *text*; the **orchestrator writes it here**. The `dash-developer`
agent reads this file verbatim in the Build stage; the `running-log-qa` agent checks the
built page against it in the QA stage.

This is the Running Log counterpart to `Project Docs/Specs/strava-data/dashboard-spec.md`.
It consolidates what previously lived in the design handoff
(`design_handoff_running_log/readme.md`) and the architecture notes
(`Project Docs/Handoffs/running-log/session-handoff.md`), and it is the append point for
every new view.

---

## Pipeline profile

Machine-readable facts every shared `dash-*` agent loads first when the orchestrator names
`running-log` as the target.

- **Target**: `running-log`
- **Data source**: `running-log/running_log.csv` — a **frozen** historical dataset
  (2003-08-31 → 2007-05-12, ~1,274 rows). Loaded by `dashboard.data.load_rows()`
  (UTF-8-sig). There is **no live API** and no ongoing ingest; the CSV changes only if
  `running-log/parse_log.py` is re-run against the static HTML in `running-log/source/`.
- **CSV fields (19)**: `date, year, month, day, day_of_week, week_of_year, season,
  workout_type, minutes, minutes_raw, miles, pace_min_per_mile, comments, extras,
  is_race, race_name, race_distance, race_time, source_file`.
  - `is_race` is the string `"1"` / `"0"` (not a bool).
  - There is **no `place` column** — placement, when present, lives inside free-text
    `comments` (e.g. "37/224 runners"). The design handoff's idealized `Race.place` field
    does **not** exist in the data.
  - No GPS, heart rate, elevation, cadence, power, or per-split arrays exist. This is the
    data-poverty contrast with Strava — plan views accordingly.
- **Second input**: `running-log/mit_track_laps.csv`, the hand-curated per-day tally of laps on
  MIT's indoor (200 m) and outdoor (400 m) tracks, loaded by `dashboard.data.load_track_laps()`.
  It is edited by hand, never derived from `running_log.csv`; see "Laps Around MIT's Tracks" under
  Workout Mix.
- **Build command**: `uv run python running-log/visualize_log.py` (run from repo root).
- **Output HTML**: `running-log/college.html` (gitignored — rebuilt by `deploy.yml`).
- **Static QA**: `uv run python running-log/qa.py` (exit 0 = pass, 1 = fail).
- **QA agent**: `running-log-qa` (visual/rendered pass; the counterpart to `qa.py`).
- **Module map** — `visualize_log.py` is a thin entrypoint. Add `chart_*` functions to
  `running-log/dashboard/charts.py` and `section_*` functions to
  `running-log/dashboard/sections.py`; wire new sections into `page._build_sections` and
  the `NAV_VIEWS` tuple in `page.py`. Never restructure the entrypoint. Package layout:
  - `config.py` — paths + design-token colors (imports shared dark tokens from
    `nerd_common.tokens`; running-log-specific palettes `WORKOUT_TYPE_MAP`, `TYPE_COLORS`,
    `EVENT_GROUPS`, `WORKOUT_MIX_COLORS`, `YEAR_PALETTE`, DOW/month/season orderings).
  - `data.py` — `load_rows`, `parse_time_seconds`, `fmt_time`, `map_type`,
    `classify_race`, `normalize_distance`, `season_label`; re-exports `maybe_float` /
    `fmt_pace` from `nerd_common.format`.
  - `stats.py` — `compute_stats`, `build_race_records`, `compute_pr_cards`,
    `PR_CARD_SPECS`.
  - `theme.py` — thin wrapper over `nerd_common.theme` supplying grid color + title font
    so chart builders call bare `tidy_dark(fig)` / `fig_html(fig, height, div_id=...)`.
  - `charts.py` — all Plotly `chart_*` builders (the largest logic module).
  - `components.py` — hand-rolled HTML/SVG: `stat_card_html`, `pr_card_html`,
    `race_card_html`, `heatmap_html` (SVG calendar), `build_day_index`, `notes_search_html`.
  - `sections.py` — the six `section_*` assemblers.
  - `template.py` — static `CSS` / `JS` / `THEME_INIT_JS` / `hash_init_js` /
    `view_paint_css` string constants (theme toggle, tab routing, detail panel, notes
    search, cross-chart date sync all live here).
  - `page.py` — `build_html`, `NAV_VIEWS`, the assembler.
- **Units policy**: **No conversion.** Pace is already native **min/mile**
  (`pace_min_per_mile`) and times are `M:SS` / `H:MM:SS`. There is no metric→imperial
  conversion step (unlike Strava). Use `fmt_pace` / `fmt_time` for display; never invent a
  km or km/h surface.
- **Special data seams** (secondary — primary emphasis is quantitative): *analytic* mining
  of the free-text `comments` / `extras` (themes, mood, injuries, weather, placements like
  "37/224"). Note this text is **already displayed** via the race detail panel
  (`template.py` `renderEntry()`) and the Patterns Notes search (`components.notes_search_html`),
  so any new work is aggregate analysis, not first exposure. Surface it only when the
  numbers alone don't tell the story. The `source/_archive/` folder is an unstructured old
  website dump (meet pages, photo albums, articles, loose media) — **out of scope**.
- **Data access tools**: none beyond `Read`/`Grep`/`Glob`/`Bash` over the CSV — there is
  no MCP data source for this dashboard.

---

## Global policies (apply to every view)

- **Imports**: stdlib + `plotly` + `numpy` only in the `dashboard/` package — no pandas.
  All stats are precomputed in Python. `beautifulsoup4` / `lxml` are used **only** in
  `parse_log.py` (the ingest), never in the build.
- **ASCII-only chart text**: axis titles, tick labels, hovertemplates, and annotations use
  ASCII (the CSS handles typographic niceties).
- **Theming**: charts must read in **both** light and dark. The page restyles charts at
  runtime via `applyChartTheme()` from CSS custom properties; any color you introduce must
  be covered there (the dark-token trace colors teal/amber/violet/coral/blue are
  theme-stable; text/grid/pill colors are not). Detail-panel and heatmap text use CSS
  variables (`var(--text-*)`), never baked hex — `qa.py` enforces this.
- **Chart div ids**: every `fig_html(...)` call takes an explicit `div_id`. The static
  `qa.py` `CHART_IDS` list must include any new chart id, or its structural check fails.
- **Detail-panel / cross-chart sync**: date-axis charts that should participate in the
  shared zoom register their id in `DATE_CHART_IDS`; click-to-detail charts fire
  `plotly_click` handled by `openDetail(date)`. Follow the existing wiring in
  `template.py` rather than inventing a parallel mechanism.

### Section contract (how to add a new view)

1. Add the `chart_*` builder(s) to `charts.py`, each returning a Plotly figure themed via
   `tidy_dark(fig)` then per-chart overrides.
2. Add a `section_<name>(rows, ...)` function to `sections.py` returning an HTML string of
   the exact shape:
   ```html
   <section id="view-<name>" class="view">
     <div class="page-header">
       <div class="eyebrow">EYEBROW</div>
       <h1>Section Title</h1>
     </div>
     <!-- cards; charts wrapped as: -->
     <div class="card">
       <div class="card-title">Chart Title</div>
       {fig_html(chart_x(rows), height=H, div_id="chart-x")}
     </div>
   </section>
   ```
3. Append `("<name>", "Tab Label")` to `NAV_VIEWS` in `page.py` and call the new
   `section_<name>` in `_build_sections`.
4. Add every new chart id to `CHART_IDS` in `running-log/qa.py`.

---

## Current-state views

The dashboard ships six sections. `NAV_VIEWS` (order = tab order; first is default):
`overview, volume, mix, performance, races, patterns`.

### 1. Overview — `section_overview` (eyebrow DASHBOARD)
- **Stat cards** (`stat_card_html`, from `compute_stats`): Total Miles, Avg Mi/Week, Peak
  Week, Races, Longest Streak (days), Active Days (%).
- **Training Notes search** (`notes_search_html`) — client-side filter over
  `comments`/`extras` with per-type pills + live highlighting.
- **Training calendar heatmap** (`heatmap_html`) — hand-rolled SVG, one row per year
  (2003–2007), 7×N cells, two color modes (Workout Type / Miles Intensity) toggled in JS.
- **Year Clock** (`year_clock_html`, module `dashboard/year_clock.py`) — hand-rolled SVG
  radial year-clock of running-only daily mileage (modeled on the Strava dashboard's
  `art_year.py` "Years in motion" piece, minus the GPS bloom/scrub-drag). One
  spoke per running day (cross-training — bike/elliptical/pool/swim/aquajog — excluded
  even when it carries miles), length = `sqrt(miles / max-day-across-all-years)`, angle =
  day-of-year. `#yc-svg` + year-picker bar `#yc-years` (`div_id`-equivalent ids, not a
  Plotly chart so not in `CHART_IDS`). Shares the heatmap's own Workout Type / Miles
  Intensity mode toggle (same `.hm-toggle` buttons/classes, `config.TYPE_COLORS`
  palette, and the heatmap's legend directly above — no duplicate legend on the clock
  card) — clicking either card's toggle recolors and re-presses both. Year switch is
  instant on a picker click; clicking a spoke (`.yc-hit` hit targets) highlights it and
  opens the shared detail panel via the
  existing `window.__openRaceDetail` bridge; selecting a date anywhere else on the page
  (calendar cell, `plotly_click` on a date chart) drives the clock back via
  `window.__yearClockGoTo`, called from `openDetail()` — fading to the right year first
  (`fadeToYear`) if the picked date isn't in the year currently shown.
- **Cumulative Mileage** — `chart_cumulative`, `div_id="chart-cumulative"`, h=280.

### 2. Volume — `section_volume` (eyebrow TRAINING)
- **Weekly Mileage** — `chart_weekly`, `div_id="chart-weekly"`, h=320.
- **Average Weekly Mileage by Season** — 4 sparkline cards (`chart_seasonal_sparklines`),
  div ids `spark-fall` / `spark-winter` / `spark-spring` / `spark-summer`.
- **Monthly Mileage by Year** — `chart_monthly_mileage_by_year`,
  `div_id="chart-monthly-by-year"`, h=340.

### 3. Workout Mix — `section_workout_mix` (eyebrow TRAINING)
- **Workout donut** — `chart_workout_donut(rows, races_by_cat)`, `div_id="chart-donut"`
  (easy/long/tempo/workout/race split, `TYPE_COLORS`).
- **Easy Run Pace Over Time** — `chart_easy_pace`, `div_id="chart-easy-pace"` (area line;
  **no `fill:tozeroy`** — `qa.py` asserts this).
- **Miles by Workout Type per Season** — `chart_workout_mix_by_season`, fine-grained
  stacked types (`WORKOUT_MIX_COLORS`).
- **Laps Around MIT's Tracks** — `track_laps_card_html(summary)` in `components.py`, placed
  directly after the "Miles by Workout Type per Season" card (before Easy Run Pace). Plain HTML/CSS card (**not Plotly**, so no chart id,
  no `applyChartTheme()` entry, no mobile JS).
  - **Data:** `running-log/mit_track_laps.csv` — a **hand-curated input**, not derived from
    `running_log.csv`. Columns `date,track,meters,laps,kind,note`; `track` ∈ `indoor|outdoor`,
    `kind` ∈ `workout|race|easy`; one row per counted day (one per event on a race day). It
    records judgment calls the build cannot make from log text (Fenway/BU/home sessions
    excluded; season decides indoor vs. outdoor unless the log says otherwise). The owner
    confirmed it entry by entry on 2026-09-30. Edit rows by hand; never regenerate it from the log.
  - **Units:** indoor laps are **200 m** (MIT's indoor track), outdoor laps are **400 m**. Only the
    hard running counts: no warm-ups, cool-downs or recovery; races count at race distance.
  - **Transform:** `data.load_track_laps()` (`[]` if the file is missing) →
    `stats.compute_track_laps(rows)` → per track: total laps (sum of `laps`, rounded to an
    integer for display), miles (`meters / 1609.344`, one decimal place), and laps by `kind`; plus
    a per-school-year breakdown (Aug–Jul, labeled `2003–04` … `2006–07`) of indoor/outdoor laps.
    Deterministic: rows are sorted by date before summing, and years are emitted in fixed order.
  - **Layout:** card title "Laps Around MIT's Tracks". Two figures side by side: **Indoor · 200 m**
    and **Outdoor · 400 m**, indoor in violet `var(--long)` and outdoor in amber
    `var(--tempo)`. Each track's color is used identically for its big number, a 10 px swatch
    before its label, and its bar segment, so text and bars pair up at a glance; the label text
    itself is `var(--text-secondary)`. Chosen by the owner on 2026-10-03 from a four-option proof
    sheet, knowing violet and amber also mean Long and Tempo elsewhere on the page.
    Indoor segments have a 2 px gap before outdoor. Each figure is a large mono
    number with "≈ N mi" and a small "workouts · races · easy" split beneath. Below the figures,
    one row per school year: label, a horizontal bar whose indoor and outdoor segments are
    widths proportional to laps (scaled to the largest year's total), and the year total. Caption:
    "Hard running only, with no warm-ups or recovery; tallied from the log by hand."
    Figures stack to one column at ≤ 640 px. Colors come only from existing tokens that are
    defined in both `:root` and `:root.light`.
  - **Empty state:** if the CSV is missing or empty, the card is omitted entirely.
  - **QA:** `qa.py` asserts that the card is present and that its two rendered totals equal the
    CSV sums.

### 4. Performance — `section_performance` (eyebrow RACING)
- **Combined pace-over-time / season-best** — `chart_pace_timeline`,
  `div_id="chart-pace-timeline"`, colored by `EVENT_GROUPS`.
- **PR progression small-multiples** — `chart_pr_progression` per `PR_PROGRESSION_SPECS`;
  div ids `chart-pr-800m`, `chart-pr-mile`, `chart-pr-5k-xc`, `chart-pr-5k-track`,
  `chart-pr-3k-steeple`.
- **PR timeline strip** — `chart_pr_timeline`, `div_id="chart-pr-timeline"`.
- **PR cards** — `pr_card_html` from `compute_pr_cards` / `PR_CARD_SPECS` (7 cards: 800m,
  Mile, 1500m, 3k Steeple, 5k Track, 5k XC, 6k XC).

### 5. Races — `section_races` (eyebrow RACING)
- **Category tabs** — Cross Country / Indoor Track / Outdoor Track (pill switcher).
- **Race cards** (`race_card_html`) with PR badges; counts 31 XC / 29 Indoor / 39 Outdoor
  (Mud Run omitted). Classification rules live in `data.classify_race`:
  - **Cross country**: `month in {9,10}` or (`month==11 and day<25`).
  - **Indoor track**: `month==12` or `month<=2` or (`month==3 and day<28`).
  - **Outdoor track**: (`month==3 and day>=28`) or `month in {4,5}`.
  - **Omitted**: `2004-06-06` (Camp Pendleton Mud Run).

### 6. Patterns — `section_patterns` (eyebrow ANALYSIS)
- **Avg Miles by Day of Week** — `chart_dow`, `div_id="chart-dow"` (7 bars, opacity scales
  with value).
- **Avg Weekly Miles by Month** — `chart_monthly_avg`, `div_id="chart-month"` (12 bars).
- **Streak analysis** — stat grid from `compute_stats`.

### Design tokens (shared)
Dark tokens (`ACCENT #58a6ff`, `BG_*`, `BORDER_*`, `TEXT_*`, Geist / Geist Mono fonts)
come from `nerd_common.tokens` — **shared verbatim with the Strava dashboard**. Running-log
workout-type colors (local to `config.py`): easy `#2dd4bf`, tempo `#f59e0b`, long
`#a78bfa`, race `#f87171`, workout `#60a5fa`. Light-mode palette and the runtime toggle are
in `template.py`.

---

## New views

<!-- The orchestrator appends verified view specs here, one block per view, in the
     Section-contract shape above. Each block: Type / Data (file + columns + transform
     recipe from dash-analyst) / X axis / Y axis / Color by / Interactivity / Edge cases /
     Verify vs recipe (pinned spot-check values dash-developer confirms and running-log-qa
     asserts). Leave nothing "TBD." -->

### Year Clock (Overview, above Cumulative Mileage)

- **Type**: Hand-rolled SVG radial "year clock" (one `<g class="yc-year">` per year,
  toggled by the year picker), not a Plotly chart. Modeled on the Strava dashboard's
  `art_year.py` year-clock, with the GPS bloom and scrub-drag removed.
- **Data**: `running_log.csv` `date`/`workout_type`/`miles`/`is_race`. Per-day running
  miles are **summed** (not maxed, unlike the heatmap — a two-a-day should add up),
  after excluding cross-training `workout_type`s (`bike`, `elliptical`, `pool`, `swim`,
  `aquajog`, `aqua jog`) even on the rare day one of those carries a nonzero `miles`
  value (3 rows total in the CSV, ~2.5 mi combined). A day is admitted if
  `miles > 0` or `is_race == "1"` (matches `heatmap_html`/`chart_cumulative`'s rule).
- **X axis**: day-of-year angle (`(day_of_year - 1) / days_in_year * 360 - 90`,
  leap-year-aware so Dec 31 lands at the same angle every year).
- **Y axis**: spoke length from the inner ring, `sqrt(miles / mx)` where `mx` is the
  single largest day's mileage **across every year** (one shared scale, so the year
  picker is comparing like for like — a 5-miler in a lean year can't out-draw a
  15-miler in a heavy one). A race day with a blank `miles` field gets a short tick
  just inside the ring instead of a zero-length spoke (still counted in the center
  subtitle).
- **Color by**: Two modes, shared with the Training Calendar heatmap's own toggle
  (same `.hm-toggle` buttons/classes on both cards — clicking either one drives both):
  **Miles Intensity** (default) — every spoke `var(--accent)` via CSS, no per-day
  distinction; **Workout Type** — each spoke's `stroke` is set inline to
  `config.TYPE_COLORS[type]` (easy/long/tempo/workout/race), where `type` is the
  design-type of that day's single biggest entry (same tie-break `heatmap_html` uses,
  so the two views agree on a day's color). No legend on the clock card itself — the
  heatmap's legend directly above already explains the same palette in the same mode.
- **Interactivity**: Year picker (`#yc-years` buttons) — instant `display:none`/`''`
  layer swap + `aria-pressed` update, no animation (same behavior as the Strava art
  clock's picker). Clicking a spoke's hit target highlights it (`.on` class, dims the
  rest via `#yc-svg.sel`) and opens the shared detail panel through the existing
  `window.__openRaceDetail` global. Selecting a date anywhere else on the page (a
  Training Calendar cell, or a `plotly_click` on any date-axis chart) calls
  `window.__yearClockGoTo(dateStr)` from inside `openDetail()`: if that date's year
  isn't the one currently shown, the clock **fades** to it (`fadeToYear`, ~220ms
  opacity crossfade) before highlighting the day; if it's already the visible year,
  only the highlight moves. The two directions are mutually idempotent (each of
  `select`/`setYear`/`fadeToYear` no-ops when its target is already current), so a
  clock click round-tripping through `openDetail` back to `__yearClockGoTo` cannot
  loop or fight the highlight it just set.
- **Default year and deep link**: opens on the **latest** year in the log (2007 —
  partial, ending 12 May). `college.html#art?year=YYYY` opens on that year instead
  (an unknown year keeps the default), a later hash edit re-selects it, and clicking
  a year button writes `#art?year=YYYY` back with `replaceState` so the address bar
  is always a shareable link. `__yearClockGoTo` does not write the hash — it fires
  from other tabs.
- **Edge cases**: A calendar-selected date with no running spoke (a cross-training-only
  or rest day) clears any existing highlight but shows nothing new — there's no bar to
  light up, by design. Partial years (2003 starts 31 Aug, 2007 ends 12 May) get a
  `partial-year` note in the center subtitle and a `•` marker on their picker button,
  with a `title` tooltip naming the actual date range — same convention as
  `art_year.py`. Below 480px wide, picker buttons shrink (padding/font-size) so all
  five years still fit on one line inside the pill without clipping against the
  card's `overflow: hidden`.
- **Verify vs recipe**: `2004-10-14` (elliptical, 1.0 mi) produces **no** spoke;
  `2004-10-11`/`2004-10-16` (adjacent real running days) do. `running-log/qa.py`'s
  `check_year_clock_present` asserts `#yc-svg`/`#yc-years` exist in the built HTML;
  `check_year_clock_css_vars` asserts `.yc-month`/`.yc-num`/`.yc-sub` use
  `var(--text-*)` rather than hardcoded hex (mirrors `check_heatmap_css_vars`).


---

## Art view — a seventh view, and two pieces promoted from the landing-art proofs (2026-09-09)

Built from `Project Docs/Specs/art-sections.md`, which was the seed spec for this. The Running Log
previously had six views and no Art among them; it now has **seven**, with `("art", "Art")`
appended to `NAV_VIEWS` in `running-log/dashboard/page.py`. `VIEW_NAMES`, `hash_init_js` and
`view_paint_css` all derive from that list, so nothing else needed touching.

**The Year Clock moved.** It used to render inside `section_overview`; it is the log's original art
piece and now sits as the first card of the Art view, mirroring the Strava dashboard where "Years
in Motion" lives in that page's own Art view. Overview keeps its stat grid, notes search, heatmap
and cumulative chart. Both `#overview` and `#art` deep-link correctly. The clock's CSS
(`template.py`) and JS were left where they are — the three-file split is what the packaging rule
says not to *inherit* for new pieces, not a mandate to refactor the existing one.

Art view order: **Year Clock &middot; Woven Weeks &middot; Constellation**.

**Full screen (2027-01-01).** Every piece has a full screen button, shared with the Strava page
through `nerd_common/art_fullscreen.py`. Woven Weeks and Constellation put it in the card's title row
(`afs-above`) because their marks reach the corner. The Year Clock carries a second copy of its color
toggle for full screen, and there a touch drag scrubs the year; inline, a touch still scrolls the page.

Both new pieces follow the `art_year.py` packaging pattern rather than the Year Clock's: one
self-contained fragment carrying its own `<style>`, markup and `<script>`, in its own module beside
`year_clock.py`. Neither is a Plotly figure, so `tidy_dark()` / `fig_html()` do not apply and
`applyChartTheme()` must not touch them; theme is pure CSS cascade with a literal hex fallback in
every `var()`, and every token has a value in **both** the `:root` and `:root.light` blocks.

The five workout-type colors are **not** redefined by either piece: they reuse the page's existing
`--easy` / `--long` / `--tempo` / `--workout` / `--race` custom properties, which `template.py`
already declares in both themes.

### Woven Weeks — `dashboard/art_weave.py`, prefix `aw-`

**Recipe.** A warp of seven day-of-week columns against a weft of **193 ISO-week rows**, at
S = 900. Each run with `miles > 0` is a slub whose length is its mileage and whose color is
`data.map_type()` — the raw `workout_type` is free text with 52 distinct values and must never be
encoded directly. Marks ship as **one `<path>` per workout type** (five paths, not ~1,138
elements); stroke width is constant, so grouping by type costs nothing over grouping by width and
buys the coloring and the filter for free.

- **The fine 193-row version is the right one here.** The proof was forced to a coarse
  two-weeks-to-a-row variant because 193 rows over 440 tile units is 2.29 units a row — a moire at
  240 px. At S = 900 a row is ~4.1 units.
- **The weft must be a real, continuous thread** at `min(rowheight * 0.34, 1.2)`, and it must be
  *visible* where no run crosses it. Drawn at `#2a3344` it vanished against the card and the seven
  day columns read as seven separate barcodes with dark gutters — the exact opposite of cloth.
  `--aw-weft` is `#44536b` / `#c2cad8`.
- **Slubs must overrun their column.** The proof's curve (`0.15*colw` floor, exponent 0.75) only
  overran for the very longest runs, so at dashboard size the gutters were still visible.
  `ln = 0.34*colw + 0.95*colw * (mi/mx) ** 0.6` puts a *typical* run at roughly one column width,
  which is where the cloth closes up.
- The left margin is **118 units**, not 56: the academic-year labels ("2003–04") clipped off the
  frame at the narrower margin.
- **The gap between the year labels and the cloth is derived, not hardcoded.** A max-length
  Monday slub starts at `L + (colw - ln_max)/2 ≈ L - 15`, and with the round cap reaches ≈ `L - 17`;
  at the original fixed `L - 12` a long Monday run crossed "2005–06". The labels now sit at
  `L - (max(0, (ln_max - colw)/2) + sw/2) - 10` — the worst-case overrun plus half the stroke plus
  10 units of air, ≈ 91 — so re-tuning the length curve or stroke width can never push a thread
  back over them. Drawing labels after the threads only decides who paints on top. The
  exploration that surfaced this, and the redesigns it tried, are pinned under
  `Project Docs/Plans/running-log/woven update/`.
- **Weeks are ISO weeks** (Monday-anchored). A1 Ring of Seasons buckets by academic-year week and
  gets a slightly different peak, so state the bucketing wherever a number is shown — the caption
  does.

**Interaction.** Hover/drag → date, distance, mapped type. Per-type filter buttons.

### Constellation — `dashboard/art_constellation.py`, prefix `ac-`

**Recipe.** A dot per run at **(day of year, miles)**, sized by miles, all four years overlaid on
one calendar. Dots ship as `<use>` of five `<symbol>`s — 1,138 `<circle>` elements is ~57 KB, and
even without a byte budget a small DOM is what keeps the page responsive. Races (`is_race == "1"`)
are ringed as a highlight layer.

- **y is miles, not minutes, and this is the piece's most important decision.** The proof plotted
  minutes and in doing so silently dropped **340 of the 1,138** runs — only 798 recorded a
  duration. Every run has a distance, so every run appears. Do not "fix" this back; the caption
  states the reason.
- **Threads are gated on both axes**, not on date proximity alone. The proof's 34 units was ~10
  minutes on a 120-minute axis; 34 units here is only ~0.7 mi, which almost no consecutive pair
  clears, so at that gate **no thread draws at all**. Opened to 62 they came back as exactly the
  failure the proof describes — long near-vertical drips, because a three-day span is under 7 units
  wide so every link is nearly vertical by construction. **44 units (~0.94 mi)** is where they read
  as connective texture. The date test (&le; 3 days) still applies on top.
- The y axis is clamped at a **16 mi ceiling** rather than the raw maximum: a handful of very long
  runs would otherwise push the median run into the bottom fifth of the frame.
- The subject is the **voids** — the summer break shows as a clean vertical gap, and the races
  cluster into spring and fall.

**Interaction.** Hover/drag → that run's `comments` field. 968 of the 1,138 runs left a note; this
is the log's least-exploited asset and a far better reveal than a mileage.

### Mobile

Both pieces put ~1,138 marks on one canvas, where a mark is well under a tap target at 375 px.
Neither attaches a handler per mark — there is nothing per-run in the DOM to attach to. Both run a
**nearest-mark search in JS** against an embedded array, backing mouse hover and a touch drag-scrub
from the same code path. Verified: 8/8 synthetic probes resolve to a run on each piece, both SVGs
fill their card at 375 px, and neither page scrolls horizontally.

_This section grows as the pipeline builds new views._
