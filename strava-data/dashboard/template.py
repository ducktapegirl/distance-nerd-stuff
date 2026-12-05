"""CSS, JS, and theme-toggle SVG string constants for the dashboard HTML shell."""

import json

from .charts_production import _mark_icon

from .config import (
    ACCENT, ACCENT_DIM, ACCENT_GLOW, BG_BASE, BG_ELEVATED, BG_GLASS, BG_SURFACE,
    BORDER, BORDER_SUBTLE, ELEVATION_COLOR, FASTER, GRID, MAPTILER_KEY, SLOWER,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_TERTIARY,
)

# ─── CSS ──────────────────────────────────────────────────────────────────────

CSS = f"""
:root {{
  --bg-base: {BG_BASE};
  --bg-surface: {BG_SURFACE};
  --bg-elevated: {BG_ELEVATED};
  --bg-glass: {BG_GLASS};
  --topnav-bg: rgba(13, 17, 23, 0.7);
  --border: {BORDER};
  --border-subtle: {BORDER_SUBTLE};
  --text-primary: {TEXT_PRIMARY};
  --text-secondary: {TEXT_SECONDARY};
  --text-tertiary: {TEXT_TERTIARY};
  --grid: {GRID};
  --ann-pill-bg: rgba(13, 17, 23, 0.65);
  --bg-gradient-1: rgba(88, 166, 255, 0.06);
  --bg-gradient-2: rgba(245, 158, 11, 0.04);
  --accent: {ACCENT};
  --accent-glow: {ACCENT_GLOW};
  --accent-dim: {ACCENT_DIM};
  --running: #2dd4bf;
  --mtb: #f59e0b;
  --other: #8b949e;
  --elevation: {ELEVATION_COLOR};
  --faster: {FASTER};
  --slower: {SLOWER};
}}

:root.light {{
  --bg-base: #ffffff;
  --bg-surface: #f3f4f6;
  --bg-elevated: #ffffff;
  --bg-glass: rgba(255, 255, 255, 0.94);
  --topnav-bg: rgba(255, 255, 255, 0.8);
  --border: rgba(140, 149, 159, 0.55);
  --border-subtle: rgba(140, 149, 159, 0.3);
  --text-primary: #11161d;
  --text-secondary: #424a53;
  --text-tertiary: #424a53;
  --grid: rgba(140, 149, 159, 0.35);
  --ann-pill-bg: rgba(255, 255, 255, 0.75);
  --bg-gradient-1: rgba(9, 105, 218, 0.09);
  --bg-gradient-2: rgba(194, 113, 12, 0.07);
  --accent: #0550ae;
  --accent-glow: rgba(5, 80, 174, 0.18);
  --accent-dim: rgba(5, 80, 174, 0.10);
  --running: #0d9488;
  --mtb: #c2710c;
  --other: #475569;
  --elevation: #6d28d9;
  --faster: #0d9488;
  --slower: #c81e1e;
}}

* {{ box-sizing: border-box; }}

html, body {{
  margin: 0; padding: 0;
  background: var(--bg-base);
  color: var(--text-primary);
  font-family: 'Geist', system-ui, -apple-system, sans-serif;
  font-size: 14px;
  min-height: 100vh;
  background-image:
    radial-gradient(ellipse 80% 50% at 20% -10%, var(--bg-gradient-1) 0%, transparent 60%),
    radial-gradient(ellipse 60% 40% at 80% 110%, var(--bg-gradient-2) 0%, transparent 60%);
}}

.shell {{ display: flex; flex-direction: column; min-height: 100vh; }}

/* Top nav */
.topnav {{
  position: sticky; top: 0; z-index: 50;
  background: var(--topnav-bg);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border-bottom: 1px solid var(--border-subtle);
}}
.topnav-row {{
  max-width: 1100px; margin: 0 auto;
  padding: 0 32px;
  display: flex; align-items: center; justify-content: space-between;
  gap: 12px;
}}
.topnav-row.row1 {{ height: 48px; }}
.topnav-row.row2 {{ padding-top: 10px; padding-bottom: 11px; flex-wrap: wrap; }}

.wordmark {{ display: flex; align-items: baseline; gap: 10px; }}
.wordmark-name {{
  font-size: clamp(22px, 6vw, 34px); font-weight: 700;
  letter-spacing: -0.03em;
  color: var(--text-primary);
}}
.wordmark-meta {{ font-family: 'Geist Mono', monospace; font-size: 13px; color: var(--text-tertiary); }}

.topnav-actions {{ display: inline-flex; align-items: center; gap: 10px; }}

/* Back link to College Running Log */
.back-link {{
  display: inline-flex; align-items: center; gap: 6px;
  font-family: 'Geist', sans-serif;
  font-size: 11px; font-weight: 600;
  background: var(--bg-glass);
  border: 1px solid var(--border-subtle);
  color: var(--text-secondary);
  padding: 6px 12px; border-radius: 7px;
  cursor: pointer; text-decoration: none;
  transition: all 120ms cubic-bezier(0.16, 1, 0.3, 1);
}}
.back-link:hover {{
  color: var(--accent);
  border-color: var(--accent);
  background: var(--accent-dim);
}}

/* Theme toggle (3-state: dark / system / light) */
.theme-toggle {{
  display: inline-flex; align-items: center;
  background: var(--bg-glass);
  border: 1px solid var(--border-subtle);
  border-radius: 7px;
  padding: 2px; gap: 0;
}}
.theme-toggle button {{
  display: inline-flex; align-items: center; justify-content: center;
  width: 26px; height: 22px;
  background: transparent; border: none;
  color: var(--text-secondary);
  cursor: pointer; border-radius: 5px;
  padding: 0;
  transition: all 120ms cubic-bezier(0.16, 1, 0.3, 1);
}}
.theme-toggle button:hover {{ color: var(--text-primary); }}
.theme-toggle button.active {{
  background: var(--accent-dim);
  color: var(--accent);
}}
.theme-toggle button svg {{
  width: 13px; height: 13px;
  stroke: currentColor; fill: none;
  stroke-width: 2; stroke-linecap: round; stroke-linejoin: round;
}}

/* Section nav */
.tabnav {{
  display: flex; gap: 4px;
  flex-wrap: nowrap; overflow-x: auto;
  scroll-snap-type: x proximity;
  -webkit-overflow-scrolling: touch;
  scrollbar-width: none;
}}
.tabnav::-webkit-scrollbar {{ display: none; }}
.tab {{
  background: none; border: none;
  border-bottom: 2px solid transparent;
  color: var(--text-secondary);
  font-family: 'Geist', sans-serif;
  font-size: 13px;
  padding: 8px 12px;
  cursor: pointer; text-decoration: none;
  transition: all 120ms cubic-bezier(0.16, 1, 0.3, 1);
  scroll-snap-align: start; flex-shrink: 0;
}}
.tab:hover {{ color: var(--text-primary); }}
.tab.active {{
  color: var(--text-primary);
  border-bottom-color: var(--accent);
}}

/* Page routing */
.view {{ display: none; }}
.view.active {{ display: block; }}

/* Main content */
main {{
  flex: 1;
  max-width: 1100px; width: 100%;
  margin: 0 auto;
  padding: 32px 32px 80px;
}}

.page-header {{ margin-bottom: 24px; }}
.page-header h1 {{
  margin: 0;
  font-size: clamp(20px, 4.5vw, 26px); font-weight: 700;
  letter-spacing: -0.03em;
  color: var(--text-primary);
}}
.page-header .date-range {{
  font-family: 'Geist Mono', monospace;
  font-size: 13px;
  color: var(--text-tertiary);
  margin-top: 6px;
}}

.section-anchor {{
  font-size: 12px; font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--text-secondary);
  margin: 28px 0 14px;
}}

@keyframes fadeUp {{
  from {{ opacity: 0; transform: translateY(12px); }}
  to   {{ opacity: 1; transform: translateY(0); }}
}}

.card {{
  background: var(--bg-glass);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid var(--border-subtle);
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 20px;
  animation: fadeUp 240ms cubic-bezier(0.16, 1, 0.3, 1);
  overflow: hidden;
  min-width: 0;
}}
.card .plotly-graph-div {{ max-width: 100%; }}
.card-title {{
  font-size: 12px; font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--text-secondary);
  margin-bottom: 20px;
}}
.card-header {{
  display: flex; align-items: center; justify-content: space-between;
  margin-bottom: 16px;
}}
.card-header .card-title {{ margin: 0; }}
.attribution {{ font-size:13.5px; color:var(--text-secondary); line-height:1.65; margin:0; }}
.plot-caption {{ font-size:13.5px; color:var(--text-secondary); line-height:1.65; margin:12px 0 0; }}

/* Activity calendar (hand-built SVG, ported from the College Running Log) */
.hm-grid {{ display: flex; flex-direction: column; gap: 10px; overflow-x: auto; }}
.hm-year-row {{ display: flex; align-items: center; gap: 8px; }}
.hm-year {{
  font-family: 'Geist Mono', monospace;
  font-size: 11px;
  color: var(--text-tertiary);
  width: 36px; flex-shrink: 0;
}}
.hm-year-row svg {{ flex: 1; min-width: 800px; }}
.hm-cell {{ transition: transform 120ms cubic-bezier(0.16, 1, 0.3, 1); transform-origin: center; transform-box: fill-box; }}
.hm-cell[data-date]:hover {{ transform: scale(1.4); }}
.hm-cell[data-date] {{ cursor: pointer; }}
.hm-month {{ fill: var(--text-tertiary); font-size: 9px; font-family: 'Geist Mono', monospace; }}
.hm-dow   {{ fill: var(--text-tertiary); font-size: 9px; font-family: 'Geist Mono', monospace; }}
/* Record marks (star = distance, peak = climb): fixed (non-theme) colors so
   they read on any cell fill -- accent blue in Mileage mode, or any sport color
   in Activity Type mode. */
.hm-mark {{ fill: #fff; stroke: #0d1117b0; stroke-width: 0.6; pointer-events: none; }}
/* Both records on one day: the star is cut into the peak in dark ink. */
.hm-mark.hm-mark-inset {{ fill: #0d1117; stroke: none; }}
.hm-mark-icon {{ vertical-align: -2px; }}
/* Off the grid (legend, hover card, panel chips) the glyph takes the text color. */
.hm-mark-icon .hm-mark {{ fill: currentColor; stroke: none; }}
/* Calendar hover card (mouse only; touch taps open the day panel instead). */
.hm-tip {{
  position: fixed; z-index: 60; pointer-events: none;
  max-width: 260px; padding: 8px 10px;
  background: var(--bg-elevated); color: var(--text-primary);
  border: 1px solid var(--border-subtle); border-radius: 8px;
  box-shadow: 0 6px 20px rgba(0,0,0,0.28);
  font-size: 12px; line-height: 1.45;
  opacity: 0; transition: opacity 90ms;
}}
.hm-tip.show {{ opacity: 1; }}
.hm-tip-date {{ font-family: 'Geist Mono', monospace; font-size: 11px; color: var(--text-tertiary); }}
.hm-tip-rec {{ font-weight: 600; margin-top: 3px; display: flex; gap: 6px; align-items: center; }}
.hm-legend {{
  margin-top: 4px; margin-bottom: 14px;
  display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
  font-size: 10px; color: var(--text-tertiary);
  font-family: 'Geist Mono', monospace;
}}
.hm-legend-meta {{ color: var(--text-secondary); }}
.hm-legend-mark-note {{ color: var(--text-secondary); font-weight: 600; margin-left: 4px;
  display: inline-flex; gap: 5px; align-items: center; }}
.hm-legend-hint {{ color: var(--text-tertiary); font-weight: 400; }}
.hm-legend-grad {{
  display: inline-block;
  width: 140px; height: 10px; border-radius: 3px;
  background: linear-gradient(
    to right,
    color-mix(in srgb, var(--accent) 10%, transparent),
    var(--accent)
  );
}}
.hm-legend[hidden] {{ display: none; }}
.hm-legend-item {{ display: inline-flex; gap: 6px; align-items: center; }}
.hm-legend-item .swatch {{ width: 12px; height: 12px; border-radius: 2px; display: inline-block; }}

/* Stat cards */
.stat-grid {{
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10px;
  margin-bottom: 20px;
}}
.stat-card {{
  background: var(--bg-glass);
  border: 1px solid var(--border-subtle);
  border-radius: 12px;
  padding: 18px 20px;
  transition: all 120ms cubic-bezier(0.16, 1, 0.3, 1);
}}
.stat-num {{
  font-family: 'Geist Mono', monospace;
  font-size: clamp(18px, 4.5vw, 24px); font-weight: 600;
  letter-spacing: -0.03em;
  color: var(--text-primary);
  line-height: 1.1;
}}
.stat-label {{
  margin-top: 6px;
  font-size: 11px; font-weight: 400;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--text-secondary);
}}

/* Segment consistency cardlets (Section 1) */
.seg-cons-grid {{
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}}
.seg-cardlet {{
  background: var(--bg-glass);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid var(--border-subtle);
  border-radius: 14px;
  padding: 18px 18px 14px;
  min-width: 0;
  animation: fadeUp 240ms cubic-bezier(0.16, 1, 0.3, 1);
}}
.seg-cardlet .plotly-graph-div {{ max-width: 100%; }}
.seg-cardlet-head {{ display: flex; align-items: center; gap: 8px; margin-bottom: 6px; }}
.seg-emoji {{ font-size: 17px; line-height: 1; }}
.seg-cardlet-tag {{
  font-size: 11px; font-weight: 600;
  letter-spacing: 0.06em; text-transform: uppercase;
  color: var(--text-secondary);
}}
.seg-cardlet-name {{
  font-size: 15px; font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 2px;
  overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}}
.seg-cardlet-meta {{
  font-family: 'Geist Mono', monospace;
  font-size: 11px; color: var(--text-tertiary);
  margin-top: 2px;
}}

/* Fastest-segment stat cards (Section 2) */
.fast-grid {{
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-bottom: 20px;
}}
.fast-card {{
  background: var(--bg-glass);
  border: 1px solid var(--border-subtle);
  border-radius: 12px;
  padding: 16px 18px;
  min-width: 0;
  animation: fadeUp 240ms cubic-bezier(0.16, 1, 0.3, 1);
}}
.fast-rank {{
  font-family: 'Geist Mono', monospace;
  font-size: 12px; font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: 6px;
}}
.fast-name {{
  font-size: 15px; font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 14px;
  line-height: 1.3;
  min-height: 2.6em;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical;
  overflow: hidden;
}}
.fast-stats {{ display: flex; gap: 8px; }}
.fast-stat {{ flex: 1 1 0; text-align: center; }}
.fast-val {{
  font-family: 'Geist Mono', monospace;
  font-size: 17px; font-weight: 600;
  color: var(--text-primary);
  line-height: 1.1;
  white-space: nowrap;
}}
.fast-val .u {{
  font-size: 0.62em; color: var(--text-tertiary);
  margin-left: 2px; letter-spacing: 0;
}}
.fast-lbl {{
  margin-top: 4px;
  font-size: 9.5px; letter-spacing: 0.04em; text-transform: uppercase;
  color: var(--text-secondary);
}}
.fast-foot {{
  margin-top: 12px;
  font-family: 'Geist Mono', monospace;
  font-size: 10.5px; color: var(--text-tertiary);
}}

/* Segment filter pills */
.seg-filter {{
  display: inline-flex; align-items: center;
  background: var(--bg-glass);
  border: 1px solid var(--border-subtle);
  border-radius: 7px;
  padding: 2px; gap: 0;
  margin-bottom: 14px;
}}
.seg-btn {{
  background: transparent; border: none;
  color: var(--text-secondary);
  font-family: 'Geist', sans-serif; font-size: 11px;
  padding: 4px 12px; border-radius: 5px;
  cursor: pointer;
  transition: all 120ms cubic-bezier(0.16, 1, 0.3, 1);
}}
.seg-btn:hover {{ color: var(--text-primary); }}
.seg-btn.active {{
  background: var(--accent-dim);
  color: var(--accent);
}}

/* Detail panel */
.detail-backdrop {{
  position: fixed; inset: 0;
  background: rgba(0, 0, 0, 0.45);
  opacity: 0; pointer-events: none;
  transition: opacity 200ms ease;
  z-index: 90;
}}
.detail-backdrop.open {{ opacity: 1; pointer-events: auto; }}
.detail-panel {{
  position: fixed; top: 0; right: 0; bottom: 0;
  width: 420px; max-width: 100vw;
  background: var(--bg-surface);
  border-left: 1px solid var(--border);
  box-shadow: -10px 0 30px rgba(0, 0, 0, 0.5);
  transform: translateX(100%);
  transition: transform 240ms cubic-bezier(0.16, 1, 0.3, 1);
  z-index: 100;
  display: flex; flex-direction: column;
  overflow: hidden;
}}
.detail-panel.open {{ transform: translateX(0); }}
.detail-header {{
  display: flex; align-items: center; justify-content: space-between;
  padding: 18px 20px;
  border-bottom: 1px solid var(--border-subtle);
  flex-shrink: 0;
}}
.detail-title {{
  font-family: 'Geist', sans-serif;
  font-size: 14px; font-weight: 600;
  color: var(--text-primary);
}}
.detail-close {{
  background: none; border: none;
  color: var(--text-secondary);
  font-size: 22px; line-height: 1;
  cursor: pointer; padding: 4px 12px;
  border-radius: 6px;
  transition: background 150ms, color 150ms;
}}
.detail-close:hover {{ background: var(--bg-elevated); color: var(--text-primary); }}
.detail-body {{ flex: 1; overflow-y: auto; padding: 20px; }}
.d-name {{
  font-size: 15px; font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 6px;
}}
.d-date {{
  font-family: 'Geist Mono', monospace;
  font-size: 12px;
  color: var(--text-tertiary);
  margin-bottom: 18px;
}}
.d-stats {{ display: flex; flex-wrap: wrap; gap: 10px; }}
/* All-time record chips at the top of an activity in the detail panel. */
.d-records {{ display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }}
.d-record {{
  display: inline-flex; align-items: center; gap: 6px;
  padding: 3px 9px; border-radius: 999px;
  background: var(--accent-dim); color: var(--text-primary);
  border: 1px solid var(--border-subtle);
  font-size: 12px; font-weight: 600;
}}
.d-desc {{
  margin-top: 14px;
  font-size: 13px;
  line-height: 1.5;
  color: var(--text-secondary);
  white-space: pre-wrap;
}}
.d-sep {{ height: 1px; background: var(--border-subtle); margin: 20px 0; }}
/* Detail-panel mini-map: route over a MapLibre Glow basemap (with a tile-free
   SVG fallback), plus a violet elevation profile. */
.mm-wrap {{ margin-top: 16px; }}
.mm-map {{
  position: relative; overflow: hidden;
  width: 100%; aspect-ratio: 3 / 2;
  background: var(--bg-elevated);
  border: 1px solid var(--border-subtle);
  border-radius: 8px;
}}
/* MapLibre canvas + the SVG fallback both fill the rounded box. */
.mm-map .maplibregl-map {{ position: absolute; inset: 0; }}
.mm-fallback {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
/* Compact, quiet attribution (required by MapTiler/OSM ToS — keep it). */
.mm-map .maplibregl-ctrl-attrib {{ font-size: 10px; }}
.mm-cas, .mm-route {{
  fill: none; vector-effect: non-scaling-stroke;
  stroke-linejoin: round; stroke-linecap: round;
}}
.mm-cas {{ stroke: rgba(13, 17, 23, 0.85); stroke-width: 4; }}
:root.light .mm-cas {{ stroke: rgba(255, 255, 255, 0.9); }}
.mm-route {{ stroke-width: 2.2; }}
.mm-run {{ stroke: var(--running); }}
.mm-mtb {{ stroke: var(--mtb); }}
.mm-elev {{ display: block; width: 100%; height: 40px; margin-top: 8px; }}
.mm-elev-fill {{ fill: var(--elevation); fill-opacity: 0.16; stroke: none; }}
.mm-elev-line {{
  fill: none; stroke: var(--elevation); stroke-width: 1.4; stroke-opacity: 0.7;
  vector-effect: non-scaling-stroke; stroke-linejoin: round;
}}
.d-stat {{
  flex: 1 1 100px;
  background: var(--bg-elevated);
  border: 1px solid var(--border-subtle);
  border-radius: 8px;
  padding: 12px 14px;
  text-align: center;
}}
.d-stat-val {{
  font-family: 'Geist Mono', monospace;
  font-size: 18px; font-weight: 600;
  color: var(--text-primary);
  line-height: 1.1;
}}
.d-stat-lbl {{
  font-size: 10px;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  color: var(--text-tertiary);
  margin-top: 4px;
}}
.d-hint {{
  font-size: 13px;
  color: var(--text-tertiary);
  text-align: center;
  margin-top: 12px;
  padding: 18px;
  border: 1px dashed var(--border-subtle);
  border-radius: 8px;
}}

/* Rangeslider cursor (Plotly) */
.rangeslider-slidebox,
.rangeslider-handle-min,
.rangeslider-handle-max {{ cursor: grab; }}
.rangeslider-slidebox:active,
.rangeslider-handle-min:active,
.rangeslider-handle-max:active {{ cursor: grabbing; }}

/* Rangeslider bg/border: Plotly bakes these dark from charts_production.py's
   BG_GLASS/BORDER_SUBTLE at build time, and applyChartTheme()'s Plotly.relayout
   retint can't reliably win against Plotly's own lazy-render redraw -- override
   via CSS instead (always wins the cascade, no timing dependency). Plotly bakes
   the rgba's alpha as a separate fill-opacity/stroke-opacity next to an opaque
   fill/stroke, so both must be forced to 1 or it multiplies against these vars'
   own alpha. */
.rangeslider-bg {{
  fill: var(--bg-glass) !important;
  fill-opacity: 1 !important;
  stroke: var(--border-subtle) !important;
  stroke-opacity: 1 !important;
}}

/* Annotation "pill" backgrounds (Exploratory R-value/symbol-key pills, the
   HR-vs-Temp caveat pill, the segment-grade-crossover pill): baked dark from
   three independent but byte-identical rgba(13,17,23,0.65) definitions
   (charts_exploratory.py's X_ANN_BG, charts_production.py's chart_run_hr_vs_temp-
   local DARK_PILL, rollups_cards.py's reuse of X_ANN_BG) at build time. Same
   failure mode as the rangeslider above -- applyChartTheme()'s Plotly.relayout
   retint can't reliably win against Plotly's own lazy-render redraw -- so
   override via CSS instead. Every annotation's background rect shares the
   generic class "bg" (confirmed in the vendored Plotly source: annotations are
   the ONLY DOM elements using this literal class), so scope through the
   ".annotation" ancestor and further qualify on the exact baked fill-opacity,
   so annotations with no visible pill (bgcolor rgba(0,0,0,0), e.g. V8's
   risk-band edge labels) are left alone. fill-opacity is forced to 1 so it
   doesn't multiply against --ann-pill-bg's own alpha (same reasoning as the
   rangeslider fix). */
.annotation .bg[style*='fill-opacity: 0.65;'] {{
  fill: var(--ann-pill-bg) !important;
  fill-opacity: 1 !important;
}}

/* Activity search (Overview, above the calendar) */
.act-search-bar {{ position: relative; margin-bottom: 12px; }}
.act-search-bar input {{
  width: 100%;
  background: linear-gradient(180deg, var(--bg-elevated) 0%, var(--bg-surface) 100%);
  border: 1px solid var(--border-subtle);
  border-radius: 8px;
  padding: 9px 34px 9px 12px;
  min-height: 40px;
  font-family: 'Geist', sans-serif;
  font-size: 13px;
  color: var(--text-primary);
  outline: none;
  transition: border-color 120ms;
}}
.act-search-bar input:focus {{ border-color: var(--accent); }}
.act-search-bar input::placeholder {{ color: var(--text-tertiary); }}
.act-search-bar #act-search-clear {{
  position: absolute; right: 8px; top: 50%; transform: translateY(-50%);
  background: none; border: none; color: var(--text-secondary);
  font-size: 18px; line-height: 1; cursor: pointer; padding: 4px 8px;
}}
.act-search-bar #act-search-clear:hover {{ color: var(--text-primary); }}

.act-search-count {{
  font-family: 'Geist Mono', monospace;
  font-size: 11px;
  color: var(--text-tertiary);
}}

.act-search-list {{
  max-height: 340px; overflow-y: auto;
  display: flex; flex-direction: column; gap: 6px;
  padding-right: 4px;
}}
.act-search-list::-webkit-scrollbar {{ width: 8px; }}
.act-search-list::-webkit-scrollbar-thumb {{ background: var(--border-subtle); border-radius: 4px; }}

.act-search-empty {{
  font-size: 13px;
  color: var(--text-tertiary);
  text-align: center;
  padding: 18px 12px;
}}

.act-search-row {{
  background: var(--bg-elevated);
  border-radius: 8px;
  padding: 10px 12px;
  cursor: pointer;
  transition: background 120ms;
}}
.act-search-row:hover {{ background: color-mix(in srgb, var(--bg-elevated) 70%, var(--bg-surface)); }}

.act-search-row-top {{ display: flex; align-items: center; gap: 8px; }}
.act-search-dot {{ width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }}
.act-search-dot-run   {{ background: var(--running); }}
.act-search-dot-mtb   {{ background: var(--mtb); }}
.act-search-dot-other {{ background: var(--other); }}

.act-search-name {{
  flex: 1; min-width: 0;
  font-size: 13px; font-weight: 600;
  color: var(--text-primary);
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}}
.act-search-date {{
  font-family: 'Geist Mono', monospace;
  font-size: 11px; color: var(--text-tertiary);
  white-space: nowrap; flex-shrink: 0;
}}
.act-search-meta {{
  font-family: 'Geist Mono', monospace;
  font-size: 11px; color: var(--text-secondary);
  margin-top: 3px;
}}
.act-search-desc {{
  font-size: 12px; color: var(--text-secondary);
  margin-top: 3px;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}}
.act-search-name mark,
.act-search-desc mark {{
  background: color-mix(in srgb, var(--accent) 35%, transparent);
  color: var(--text-primary);
  border-radius: 2px;
}}

/* Calendar dimming while an activity search is active */
.hm-grid.hm-searching .hm-cell {{ opacity: 0.12; transition: opacity 140ms; }}
.hm-grid.hm-searching .hm-mark {{ opacity: 0.12; transition: opacity 140ms; }}
.hm-grid.hm-searching .hm-cell.hm-match {{ opacity: 1; }}

/* ── Responsive / mobile (kept last so overrides win by source order) ── */
@media (max-width: 900px) {{
  .stat-grid {{ grid-template-columns: repeat(3, 1fr); }}
}}
@media (max-width: 640px) {{
  .stat-grid {{ grid-template-columns: repeat(2, 1fr); }}
  .seg-cons-grid {{ grid-template-columns: 1fr; }}
  .fast-grid {{ grid-template-columns: 1fr; }}
  main {{ padding: 20px 14px 60px; }}
  .theme-toggle button {{ width: 36px; height: 36px; }}
  .tab {{ min-height: 44px; padding: 10px 12px; }}
  .seg-btn {{ min-height: 40px; padding: 6px 14px; }}
  .js-plotly-plot {{ max-width: 100%; }}
  .act-search-list {{ max-height: 280px; }}
  .act-search-bar input {{ min-height: 44px; font-size: 14px; padding-right: 52px; }}
  .act-search-bar #act-search-clear {{
    min-width: 40px; min-height: 40px;
    padding: 10px;
    display: inline-flex; align-items: center; justify-content: center;
  }}
  .act-search-row {{ padding: 12px 14px; }}

  /* #1 Topnav: stack title over date, compact switch button */
  .topnav-row {{ padding: 0 14px; }}
  /* Three controls (home / college log / theme) plus the wordmark no longer fit
     on one 375px line, and space-between pushed the actions past the right edge
     rather than shrinking anything. Let them drop to a second line instead. */
  .topnav-row.row1 {{ height: auto; min-height: 48px; padding-top: 8px; padding-bottom: 8px;
                      flex-wrap: wrap; row-gap: 8px; }}
  .topnav-row.row1 .topnav-actions {{ margin-left: auto; }}
  .wordmark {{ flex-direction: column; align-items: flex-start; gap: 1px; }}
  .wordmark-name {{ font-size: clamp(15px, 4.2vw, 20px); }}
  .wordmark-meta {{ font-size: 11px; }}
  .back-link {{ white-space: nowrap; font-size: 10px; padding: 5px 9px; }}
  /* Narrow nav: two back-links won't both fit their labels — the Home arrow
     alone carries it, so the College Running Log link keeps its words. */
  .back-link .home-label {{ display: none; }}

  /* #4 Bottom sheet */
  .detail-panel {{
    top: auto; left: 0;
    width: 100%; max-width: none; max-height: 85vh;
    transform: translateY(100%);
    border-left: none;
    border-top: 1px solid var(--border);
    border-radius: 20px 20px 0 0;
    box-shadow: 0 -10px 30px rgba(0,0,0,0.5);
  }}
  .detail-panel.open {{ transform: translateY(0); }}
  .detail-panel::before {{
    content: '';
    display: block;
    width: 36px; height: 4px;
    background: var(--border);
    border-radius: 2px;
    margin: 8px auto 0;
    flex-shrink: 0;
  }}
}}
"""


# ─── Pre-paint theme init ─────────────────────────────────────────────────────
# Runs synchronously in <head> BEFORE first paint, so the correct light/dark
# class is on <html> before the body renders — this eliminates the theme flash
# on refresh. The full theme IIFE at the end of <body> (which also retints the
# Plotly charts) still runs later and re-applies the same class idempotently.
# Plain (non-f) string: the braces below are literal JS.
THEME_INIT_JS = """<script>
(function () {
  try {
    var K = 'dns-theme';
    var v = localStorage.getItem(K);
    if (v == null) {
      // Migrate from the old per-dashboard keys (same origin, shared storage).
      var old = localStorage.getItem('strava-theme') || localStorage.getItem('theme');
      if (old === 'light' || old === 'dark' || old === 'system') { v = old; localStorage.setItem(K, v); }
    }
    var mode = (v === 'light' || v === 'dark' || v === 'system') ? v : 'system';
    var light = mode === 'light' ||
      (mode === 'system' && window.matchMedia('(prefers-color-scheme: light)').matches);
    document.documentElement.classList.toggle('light', light);
  } catch (e) {}
})();
</script>"""


def hash_init_js(view_names):
    """Pre-paint section resolver: mirrors THEME_INIT_JS. Runs synchronously in
    <head> so the correct section is chosen from the URL hash BEFORE first paint,
    driving VIEW_PAINT_CSS. Without this the server-rendered 'active' section
    (overview) paints first and the end-of-body router swaps it a beat later —
    the "wrong section, then it corrects" flash. Falls back to the first view for
    a missing/unknown hash; the '?...' sub-state suffix is stripped before match."""
    views = json.dumps(list(view_names))
    default = view_names[0]
    return f"""<script>
(function () {{
  try {{
    var V = {views};
    var h = (location.hash || '').replace('#', '').split('?')[0];
    document.documentElement.setAttribute('data-view', V.indexOf(h) !== -1 ? h : '{default}');
  }} catch (e) {{ document.documentElement.setAttribute('data-view', '{default}'); }}
}})();
</script>"""


def view_paint_css(view_names):
    """Per-view CSS that shows the section matching <html data-view> BEFORE the
    router's .view.active toggles run. activateView keeps data-view in sync on
    every switch, so this and .view.active always point at the same section."""
    return "".join(
        f'html[data-view="{v}"] #view-{v}{{display:block}}'
        f'html[data-view="{v}"] .tab[data-view="{v}"]'
        f'{{color:var(--text-primary);border-bottom-color:var(--accent)}}'
        for v in view_names
    )


# ─── JS ───────────────────────────────────────────────────────────────────────

def build_js(act_json, geo_json, sync_ids, click_ids, heat_air_text, heat_app_text,
             mirage_air_text, mirage_app_text, hr_temp_meta,
             heatsun_temp_text, heatsun_uv_text):
    # json.dumps produces safely-escaped JS string literals (handles quotes,
    # backslashes) for the build-time-computed annotation strings/arrays.
    heat_air_js = json.dumps(heat_air_text)
    heat_app_js = json.dumps(heat_app_text)
    mirage_air_js = json.dumps(mirage_air_text)
    mirage_app_js = json.dumps(mirage_app_text)
    hr_temp_js = json.dumps(hr_temp_meta)
    heatsun_temp_js = json.dumps(heatsun_temp_text)
    heatsun_uv_js = json.dumps(heatsun_uv_text)
    rec_icons_js = json.dumps({"dist": _mark_icon("dist"), "elev": _mark_icon("elev")})
    return f"""
// Record glyphs (star = distance, peak = climb), same paths as the calendar.
var REC_ICONS = {rec_icons_js};
var ACT_DATA  = {act_json};
var GEO_DATA  = {geo_json};
// MapTiler key for the detail mini-map basemap (Glow only). Empty -> the mini-map
// keeps its tile-free SVG fallback, exactly like the Places hero degrades.
var MM_KEY     = "{MAPTILER_KEY}";
var MM_TILES_OK = !!window.maplibregl && MM_KEY.length > 0;
var SYNC_IDS  = {json.dumps(sync_ids)};
var CLICK_IDS = {json.dumps(click_ids)};
var syncing   = false;

// Date (YYYY-MM-DD) → [activity ids], built from ACT_DATA for the calendar.
var DAY_INDEX = {{}};
Object.keys(ACT_DATA).forEach(function(id) {{
  var d = ACT_DATA[id].date;
  (DAY_INDEX[d] = DAY_INDEX[d] || []).push(id);
}});

// ─── Detail panel ───────────────────────────────────────────────────────────
// Escapes only < and > (deliberately) so emoji keep rendering. Top-level so the
// activity-search renderer (below) can share it -- one escaping path, not two.
function esc(s) {{ return String(s).replace(/</g,'&lt;').replace(/>/g,'&gt;'); }}
function closeDetail() {{
  document.getElementById('detail-panel').classList.remove('open');
  document.getElementById('detail-backdrop').classList.remove('open');
  destroyMiniMaps();   // free WebGL contexts from any open mini-maps
}}
function renderActivity(a) {{
  var html = '';
  if (a.records && a.records.length) {{
    html += '<div class="d-records">' + a.records.map(function(r) {{
      return '<span class="d-record">' + (REC_ICONS[r.metric] || '') +
             esc(r.label) + ' \u00b7 ' + esc(r.value) + '</span>';
    }}).join('') + '</div>';
  }}
  html += '<div class="d-name">' + esc(a.name) + '</div>';
  html += '<div class="d-date">' + a.date + ' · ' + esc(a.label || a.sport) + '</div>';
  html += '<div class="d-stats">';
  html += '<div class="d-stat"><div class="d-stat-val">' + a.dist_mi.toFixed(1) + '</div><div class="d-stat-lbl">mi</div></div>';
  if (a.hr)      html += '<div class="d-stat"><div class="d-stat-val">' + a.hr + '</div><div class="d-stat-lbl">avg bpm</div></div>';
  if (a.elev_ft) html += '<div class="d-stat"><div class="d-stat-val">' + a.elev_ft.toLocaleString() + '</div><div class="d-stat-lbl">elev ft</div></div>';
  html += '<div class="d-stat"><div class="d-stat-val">' + a.elapsed + '</div><div class="d-stat-lbl">time</div></div>';
  if (a.pace)    html += '<div class="d-stat"><div class="d-stat-val">' + esc(a.pace) + '</div><div class="d-stat-lbl">pace/speed</div></div>';
  html += '</div>';
  html += miniMap(a);
  if (a.desc)    html += '<div class="d-desc">' + esc(a.desc) + '</div>';
  return html;
}}
// Route mini-map + violet elevation profile for GPS activities. The `.mm-map`
// container holds a tile-free SVG route as the always-safe fallback; when a
// MapTiler key + MapLibre are present, initMiniMaps() lazily layers a real Glow
// basemap over it (see below). Returns '' for indoor/no-GPS (absent from
// GEO_DATA), so the panel then shows stats only.
function miniMap(a) {{
  var g = GEO_DATA[a.id];
  if (!g || !g.path || g.path.length < 4) return '';
  var p = g.path, pts = '';
  for (var i = 0; i < p.length; i += 2) pts += (i ? ' ' : '') + p[i] + ',' + p[i + 1];
  var cls = (g.sport === 'MountainBikeRide') ? 'mm-mtb' : 'mm-run';
  var svg = '<div class="mm-wrap">';
  svg += '<div class="mm-map" data-mm="' + a.id + '">';
  // Fallback: aspect-preserved, centered 0..1 path, undistorted; non-scaling-stroke
  // keeps px widths. Hidden by initMiniMaps() once a MapLibre basemap takes over.
  svg += '<svg class="mm-fallback" viewBox="0 0 1 1" preserveAspectRatio="xMidYMid meet">';
  svg += '<polyline class="mm-cas" points="' + pts + '"/>';
  svg += '<polyline class="mm-route ' + cls + '" points="' + pts + '"/>';
  svg += '</svg>';
  svg += '</div>';
  var e = g.elev;
  if (e && e.length >= 2) {{
    var n = e.length, ep = '';
    for (var j = 0; j < n; j++) ep += (j ? ' ' : '') + (j / (n - 1)).toFixed(4) + ',' + (1 - e[j]).toFixed(3);
    svg += '<svg class="mm-elev" viewBox="0 0 1 1" preserveAspectRatio="none">';
    svg += '<polygon class="mm-elev-fill" points="0,1 ' + ep + ' 1,1"/>';
    svg += '<polyline class="mm-elev-line" points="' + ep + '"/>';
    svg += '</svg>';
  }}
  svg += '</div>';
  return svg;
}}
// ── MapLibre basemap layer (glow only, static) ───────────────────────────────
// Reuses the Places hero's style scheme (charts_places.py): backdrop-v4-dark in
// dark, the custom Glow-light style in light. Per-panel maps are tracked so they
// can be torn down on close (browsers cap live WebGL contexts ~16), and lazily
// initialized so a showDay stack only spins up the maps actually scrolled into view.
var MM_MAPS = [];
function mmStyleUrl() {{
  var slug = document.documentElement.classList.contains('light')
    ? '019f7141-13e8-7ca3-bd1d-c8bc1184f396' : 'backdrop-v4-dark';
  return 'https://api.maptiler.com/maps/' + slug + '/style.json?key=' + MM_KEY;
}}
function mmColors(sport) {{
  var cs = getComputedStyle(document.documentElement);
  var light = document.documentElement.classList.contains('light');
  var v = cs.getPropertyValue(sport === 'MountainBikeRide' ? '--mtb' : '--running').trim();
  return {{ route: v || '#2dd4bf', casing: light ? 'rgba(255,255,255,0.9)' : 'rgba(13,17,23,0.85)' }};
}}
function mmAddRoute(map) {{
  var coords = map.__mmCoords, line = [];
  for (var i = 0; i < coords.length; i += 2) line.push([coords[i], coords[i + 1]]);
  var col = mmColors(map.__mmSport);
  if (map.getLayer('mm-cas')) map.removeLayer('mm-cas');
  if (map.getLayer('mm-rt'))  map.removeLayer('mm-rt');
  if (map.getSource('mm-src')) map.removeSource('mm-src');
  map.addSource('mm-src', {{ type: 'geojson',
    data: {{ type: 'Feature', geometry: {{ type: 'LineString', coordinates: line }} }} }});
  map.addLayer({{ id: 'mm-cas', type: 'line', source: 'mm-src',
    paint: {{ 'line-color': col.casing, 'line-width': 6 }},
    layout: {{ 'line-join': 'round', 'line-cap': 'round' }} }});
  map.addLayer({{ id: 'mm-rt', type: 'line', source: 'mm-src',
    paint: {{ 'line-color': col.route, 'line-width': 3 }},
    layout: {{ 'line-join': 'round', 'line-cap': 'round' }} }});
}}
function mmInit(el) {{
  var g = GEO_DATA[el.getAttribute('data-mm')];
  if (!g || !g.coords || g.coords.length < 4) return;
  el.__mmInited = true;
  // Set the camera to the track's bounds AT CONSTRUCTION (like the Places hero),
  // so the first paint is already in the right place -- otherwise MapLibre renders
  // its default world view (center [0,0], "over Africa") and then visibly jumps
  // when fitBounds runs on load.
  var map = new maplibregl.Map({{
    container: el, style: mmStyleUrl(), interactive: false,
    attributionControl: {{ compact: true }}, dragRotate: false,
    renderWorldCopies: false, fadeDuration: 0,
    bounds: g.bbox, fitBoundsOptions: {{ padding: 24, animate: false }}
  }});
  map.__mmCoords = g.coords; map.__mmSport = g.sport; map.__mmBbox = g.bbox;
  MM_MAPS.push(map);
  map.on('load', function() {{
    mmAddRoute(map);
    var fb = el.querySelector('.mm-fallback'); if (fb) fb.style.display = 'none';
  }});
  // Theme toggle swaps the style, which drops all layers -> re-add on reload.
  map.on('style.load', function() {{ if (map.isStyleLoaded()) mmAddRoute(map); }});
}}
function initMiniMaps() {{
  if (!MM_TILES_OK) return;   // no key / no MapLibre -> keep the SVG fallback
  var els = document.querySelectorAll('#detail-body .mm-map[data-mm]');
  if (!('IntersectionObserver' in window)) {{
    els.forEach(function(el) {{ if (!el.__mmInited) mmInit(el); }});
    return;
  }}
  var io = new IntersectionObserver(function(entries) {{
    entries.forEach(function(en) {{
      if (en.isIntersecting && !en.target.__mmInited) {{ mmInit(en.target); io.unobserve(en.target); }}
    }});
  }}, {{ root: document.getElementById('detail-body'), rootMargin: '80px' }});
  els.forEach(function(el) {{ if (!el.__mmInited) io.observe(el); }});
}}
function destroyMiniMaps() {{
  MM_MAPS.forEach(function(m) {{ try {{ m.remove(); }} catch (e) {{}} }});
  MM_MAPS = [];
}}
// Re-style open mini-maps on theme toggle (called from applyChartTheme).
window.__miniMapRestyle = function() {{
  MM_MAPS.forEach(function(m) {{ try {{ m.setStyle(mmStyleUrl()); }} catch (e) {{}} }});
}};
function openPanel(html) {{
  destroyMiniMaps();   // tear down maps from a previously-open panel before replacing DOM
  document.getElementById('detail-body').innerHTML = html;
  document.getElementById('detail-panel').classList.add('open');
  document.getElementById('detail-backdrop').classList.add('open');
  initMiniMaps();
}}
function showDetail(actId) {{
  var a = ACT_DATA[String(actId)];
  if (!a) return;
  openPanel(renderActivity(a));
}}
function showDay(dateStr) {{
  var ids = DAY_INDEX[dateStr] || [];
  if (!ids.length) return;
  openPanel(ids.map(function(id) {{ return renderActivity(ACT_DATA[id]); }})
               .join('<div class="d-sep"></div>'));
}}

// ─── Calendar heatmap: mileage-intensity ↔ activity-type toggle ────────────
function toggleCalMode(mode, btn) {{
  document.querySelectorAll('.hm-cell[data-date]').forEach(function(c) {{
    c.setAttribute('fill', mode === 'type' ? c.getAttribute('data-type-color') : 'var(--accent)');
  }});
  var intensityLegend = document.querySelector('.hm-legend-intensity');
  var typeLegend = document.querySelector('.hm-legend-type');
  if (intensityLegend) intensityLegend.hidden = (mode === 'type');
  if (typeLegend) typeLegend.hidden = (mode !== 'type');
  var grp = btn ? btn.parentNode : null;
  if (grp) grp.querySelectorAll('.seg-btn').forEach(function(b) {{
    b.classList.remove('active');
  }});
  if (btn) btn.classList.add('active');
}}

// ─── Segment filter (trace 0 = Running, trace 1 = MTB) ─────────────────────
function filterSegs(type, btn) {{
  var el = document.getElementById('chart-segs');
  if (!el) return;
  var vis = type === 'all'  ? [true,  true]  :
            type === 'run'  ? [true,  false] :
                              [false, true];
  Plotly.restyle(el, {{visible: vis}}, [0, 1]);
  // Scope active-state reset to this control's own group — the page now has
  // more than one .seg-filter (heat toggle), so a global reset would clear it.
  var grp = btn ? btn.parentNode : null;
  if (grp) grp.querySelectorAll('.seg-btn').forEach(function(b) {{
    b.classList.remove('active');
  }});
  if (btn) btn.classList.add('active');
}}

// ─── Heat chart: air-temp ↔ apparent-temp toggle ──────────────────────────
// Traces 0-4 = air-temp view, 5-9 = apparent-temp view (5 each: 4 violin + HR
// line). Annotation index 1 = the bottom stat line (index 0 = "teal line" note).
var HEAT_ANN = {{
  air: {heat_air_js},
  app: {heat_app_js}
}};
function toggleHeat(view, btn) {{
  var el = document.getElementById('chart-x-heat');
  if (!el) return;
  var vis = view === 'app'
    ? [false,false,false,false,false, true,true,true,true,true]
    : [true,true,true,true,true, false,false,false,false,false];
  Plotly.restyle(el, {{visible: vis}}, [0,1,2,3,4,5,6,7,8,9]);
  Plotly.relayout(el, {{'annotations[1].text': HEAT_ANN[view]}});
  var grp = btn ? btn.parentNode : null;
  if (grp) grp.querySelectorAll('.seg-btn').forEach(function(b) {{
    b.classList.remove('active');
  }});
  if (btn) btn.classList.add('active');
}}

// ─── Mirage chart: air-temp ↔ apparent-temp toggle ─────────────────────────
// Traces 0-2 = raw (always visible); 3-4 = air-adjusted, 5-6 = apparent-adjusted.
// Only the adjusted pair swaps; annotation index 0 holds the raw/adjusted r/p.
var MIRAGE_ANN = {{
  air: {mirage_air_js},
  app: {mirage_app_js}
}};
function toggleMirage(view, btn) {{
  var el = document.getElementById('chart-x-mirage');
  if (!el) return;
  var vis = view === 'app'
    ? [false, false, true, true]
    : [true, true, false, false];
  Plotly.restyle(el, {{visible: vis}}, [3, 4, 5, 6]);
  Plotly.relayout(el, {{'annotations[0].text': MIRAGE_ANN[view]}});
  var grp = btn ? btn.parentNode : null;
  if (grp) grp.querySelectorAll('.seg-btn').forEach(function(b) {{
    b.classList.remove('active');
  }});
  if (btn) btn.classList.add('active');
}}

// ─── HR vs Temp chart: air-temp ↔ apparent-temp toggle ─────────────────────
// Trace counts can vary, so Python supplies per-view visibility arrays + the
// trace index list. Annotations: index 0 Run R², 1 TrailRun R², 2 caveat.
var HRTEMP = {hr_temp_js};
function toggleHrTemp(view, btn) {{
  var el = document.getElementById('chart-run-hr-temp');
  if (!el) return;
  var vis = view === 'app' ? HRTEMP.app_vis : HRTEMP.air_vis;
  Plotly.restyle(el, {{visible: vis}}, HRTEMP.trace_idx);
  var anns = view === 'app' ? HRTEMP.app_anns : HRTEMP.air_anns;
  var rl = {{}};
  for (var i = 0; i < anns.length; i++) rl['annotations[' + i + '].text'] = anns[i];
  Plotly.relayout(el, rl);
  var grp = btn ? btn.parentNode : null;
  if (grp) grp.querySelectorAll('.seg-btn').forEach(function(b) {{
    b.classList.remove('active');
  }});
  if (btn) btn.classList.add('active');
}}

// ─── Heat & Sun chart (V9): air-temp ↔ UV toggle ───────────────────────────
// Traces 0-1 = temp scatter+fit, 2-3 = UV scatter+fit. The y-axis (residualized
// pace) never moves; only the x-axis title, autorange, and the stat annotation
// (index 0) swap per view.
var HEATSUN_ANN = {{
  temp: {heatsun_temp_js},
  uv:   {heatsun_uv_js}
}};
function toggleHeatSun(view, btn) {{
  var el = document.getElementById('chart-x-heatsun');
  if (!el) return;
  var vis = view === 'uv'
    ? [false, false, true, true]
    : [true, true, false, false];
  Plotly.restyle(el, {{visible: vis}}, [0, 1, 2, 3]);
  Plotly.relayout(el, {{
    'xaxis.title.text': view === 'uv' ? 'UV index' : 'Air temperature (°F)',
    'annotations[0].text': HEATSUN_ANN[view]
  }});
  var grp = btn ? btn.parentNode : null;
  if (grp) grp.querySelectorAll('.seg-btn').forEach(function(b) {{
    b.classList.remove('active');
  }});
  if (btn) btn.classList.add('active');
}}

// ─── Activity search (Overview) ────────────────────────────────────────────
// Reuses ACT_DATA (already loaded for the detail panel) -- no new data blob.
(function() {{
  var input = document.getElementById('act-search-input');
  var clear = document.getElementById('act-search-clear');
  var list  = document.getElementById('act-search-list');
  var count = document.getElementById('act-search-count');
  if (!input || !list || !count) return;

  var ACT_LIST = Object.keys(ACT_DATA)
    .map(function(id) {{ return ACT_DATA[id]; }})
    .sort(function(a, b) {{ return a.date < b.date ? 1 : (a.date > b.date ? -1 : 0); }});
  var TOTAL = ACT_LIST.length;

  function dotClass(sport) {{
    return (sport === 'MountainBikeRide') ? 'act-search-dot-mtb'
         : (sport === 'Run' || sport === 'TrailRun') ? 'act-search-dot-run'
         : 'act-search-dot-other';
  }}
  function highlight(s, q) {{
    var e = esc(s);
    if (!q) return e;
    var re = new RegExp(q.replace(/[.*+?^${{}}()|[\\]\\\\]/g, '\\\\$&'), 'ig');
    return e.replace(re, function(m) {{ return '<mark>' + m + '</mark>'; }});
  }}
  function descPreview(desc) {{
    var collapsed = desc.replace(/\\s*\\n+\\s*/g, ' ').trim();
    return collapsed.length > 110 ? collapsed.slice(0, 110) + '…' : collapsed;
  }}
  function matchDays(hits) {{
    var days = {{}};
    hits.forEach(function(a) {{ days[a.date] = true; }});
    return days;
  }}

  // Dims the Activity Calendar to background and lights only the days
  // containing a matching activity. Class-based opacity only (never touches
  // `fill`, which toggleCalMode() owns) so the mileage/type toggle and the
  // theme toggle can't fight it.
  function paintCalendar(days, q) {{
    var grid = document.querySelector('.hm-grid');
    if (!grid) return;
    if (!q) {{
      grid.classList.remove('hm-searching');
      grid.querySelectorAll('.hm-cell.hm-match').forEach(function(c) {{
        c.classList.remove('hm-match');
      }});
      return;
    }}
    grid.classList.add('hm-searching');
    grid.querySelectorAll('.hm-cell[data-date]').forEach(function(c) {{
      c.classList.toggle('hm-match', !!days[c.getAttribute('data-date')]);
    }});
  }}

  function render() {{
    var q = input.value.trim();
    var ql = q.toLowerCase();
    clear.hidden = !q;

    if (!q) {{
      count.textContent = TOTAL + ' activities';
      list.innerHTML = '';
      paintCalendar([], q);
      return;
    }}

    var hits = ACT_LIST.filter(function(a) {{
      return a.name.toLowerCase().includes(ql)
        || (a.desc && a.desc.toLowerCase().includes(ql));
    }});

    if (!hits.length) {{
      count.textContent = '0 results';
      list.innerHTML = '<div class="act-search-empty">No activities match &ldquo;'
        + esc(q) + '&rdquo;.</div>';
      paintCalendar(matchDays(hits), q);
      return;
    }}

    var days = matchDays(hits);
    var d = Object.keys(days).length;
    count.textContent = hits.length + (hits.length === 1 ? ' result' : ' results')
      + ' · ' + d + (d === 1 ? ' day' : ' days');

    list.innerHTML = hits.map(function(a) {{
      var metaParts = [esc(a.label || a.sport)];
      if (a.dist_mi > 0) metaParts.push(a.dist_mi.toFixed(1) + ' mi');
      if (a.pace) metaParts.push(esc(a.pace));
      var descHtml = a.desc
        ? '<div class="act-search-desc">' + highlight(descPreview(a.desc), q) + '</div>'
        : '';
      return '<div class="act-search-row" data-id="' + a.id + '">'
        + '<div class="act-search-row-top">'
        +   '<span class="act-search-dot ' + dotClass(a.sport) + '"></span>'
        +   '<span class="act-search-name">' + highlight(a.name, q) + '</span>'
        +   '<span class="act-search-date">' + a.date + '</span>'
        + '</div>'
        + '<div class="act-search-meta">' + metaParts.join(' · ') + '</div>'
        + descHtml
        + '</div>';
    }}).join('');

    list.querySelectorAll('.act-search-row').forEach(function(row) {{
      row.addEventListener('click', function() {{ showDetail(row.getAttribute('data-id')); }});
    }});

    paintCalendar(days, q);
  }}

  input.addEventListener('input', render);
  input.addEventListener('keydown', function(ev) {{
    if (ev.key === 'Escape' && input.value) {{ input.value = ''; render(); }}
  }});
  clear.addEventListener('click', function() {{ input.value = ''; render(); input.focus(); }});
  render();
}})();

// ─── Cross-chart date sync ─────────────────────────────────────────────────
function syncRange(sourceId, ed) {{
  if (syncing) return;
  var x0   = ed['xaxis.range[0]'];
  var x1   = ed['xaxis.range[1]'];
  var auto = ed['xaxis.autorange'];
  if (x0 === undefined && x1 === undefined && !auto) return;
  syncing = true;
  var promises = [];
  SYNC_IDS.forEach(function(id) {{
    if (id === sourceId) return;
    var el = document.getElementById(id);
    if (!el) return;
    if (auto) {{
      promises.push(Plotly.relayout(el, {{'xaxis.autorange': true}}));
    }} else {{
      var upd = {{}};
      if (x0 !== undefined) upd['xaxis.range[0]'] = x0;
      if (x1 !== undefined) upd['xaxis.range[1]'] = x1;
      promises.push(Plotly.relayout(el, upd));
    }}
  }});
  Promise.all(promises).then(function() {{ syncing = false; }});
}}

// ─── Theme toggle (light / dark / system) ──────────────────────────────────
(function() {{
  var root = document.documentElement;
  var mq = window.matchMedia('(prefers-color-scheme: light)');
  var STORAGE_KEY = 'dns-theme';

  function getStoredMode() {{
    var v = localStorage.getItem(STORAGE_KEY);
    return (v === 'light' || v === 'dark' || v === 'system') ? v : 'system';
  }}
  function effectiveTheme(mode) {{
    if (mode === 'system') return mq.matches ? 'light' : 'dark';
    return mode;
  }}
  function cssVar(name) {{
    return getComputedStyle(root).getPropertyValue(name).trim();
  }}
  // Dark-theme gray text hexes baked into figures by tidy_dark / chart builders.
  // Annotations using THESE are re-colored on theme change to the current
  // secondary text color.
  // Includes the light-theme --text-secondary/--text-tertiary gray (#424a53 ==
  // rgb(66,74,83)) so that once an annotation has been retinted to the light
  // gray, switching back to dark still matches and retints to #8b949e. Without
  // it the light->dark transition was one-way (label stuck at low-contrast light
  // gray on the dark plot).
  var GRAY_TEXT = ['#8b949e', '#e6edf3', '#424a53', 'rgb(66,74,83)'];
  // Brand-colored annotation text (teal/amber/violet) is baked with the DARK
  // palette hex by the chart builders, but the dark variants are low-contrast on
  // white (amber 2.15, violet 2.72). Each pair maps both palette variants of a
  // brand color to the CSS var, so the text is retinted to the current theme's
  // variant (keeping brand identity while fixing contrast) and toggling back to
  // dark restores the bright variant automatically.
  var BRAND_TEXT = [
    {{ cssVar: '--running',   variants: ['#2dd4bf', '#0d9488'] }},
    {{ cssVar: '--mtb',       variants: ['#f59e0b', '#c2710c'] }},
    {{ cssVar: '--elevation', variants: ['#a78bfa', '#6d28d9'] }},
  ];
  function normColor(c) {{ return (c == null ? '' : ('' + c)).toLowerCase().replace(/\\s+/g, ''); }}
  function isGrayText(c) {{
    var n = normColor(c);
    for (var i = 0; i < GRAY_TEXT.length; i++) {{ if (n === GRAY_TEXT[i]) return true; }}
    return false;
  }}
  function brandTextVar(c) {{
    var n = normColor(c);
    for (var i = 0; i < BRAND_TEXT.length; i++) {{
      var variants = BRAND_TEXT[i].variants;
      for (var j = 0; j < variants.length; j++) {{
        if (n === normColor(variants[j])) return BRAND_TEXT[i].cssVar;
      }}
    }}
    return null;
  }}
  function applyChartTheme() {{
    var textPrimary   = cssVar('--text-primary');
    var textSecondary = cssVar('--text-secondary');
    var textTertiary  = cssVar('--text-tertiary');
    var grid          = cssVar('--grid');
    var bgElevated    = cssVar('--bg-elevated');
    var border        = cssVar('--border');
    // Current-theme brand variants for retinting brand-colored annotation text.
    var brandColors   = {{}};
    for (var bi = 0; bi < BRAND_TEXT.length; bi++) {{
      brandColors[BRAND_TEXT[bi].cssVar] = cssVar(BRAND_TEXT[bi].cssVar);
    }}
    document.querySelectorAll('.plotly-graph-div').forEach(function(el) {{
      if (!el || !el._fullLayout || !window.Plotly) return;
      var fl  = el._fullLayout;
      var upd = {{
        'font.color': textSecondary,
        'legend.font.color': textSecondary,
        'hoverlabel.font.color': textPrimary,
        'hoverlabel.bgcolor': bgElevated,
        'hoverlabel.bordercolor': border,
        // chart titles are baked #e6edf3 by tidy_dark -> invisible on white.
        'title.font.color': textPrimary,
      }};
      // 1. Every x/y axis (incl. subplot axes xaxis2, yaxis2, ... matched dynamically).
      Object.keys(fl).forEach(function(k) {{
        if (/^[xy]axis\\d*$/.test(k)) {{
          upd[k + '.tickfont.color']    = textTertiary;
          upd[k + '.title.font.color']  = textSecondary;
          upd[k + '.gridcolor']         = grid;
          upd[k + '.zerolinecolor']     = grid;
        }}
      }});
      // 3 & 5. Annotations: recolor gray-text ones to secondary text; retint
      //        brand-colored ones to the current theme's brand variant. (Pill
      //        bg retinting now lives in a CSS rule next to .rangeslider-bg --
      //        this relayout call couldn't reliably win the same lazy-render
      //        race that hit the rangeslider.)
      if (fl.annotations) {{
        for (var i = 0; i < fl.annotations.length; i++) {{
          var a = fl.annotations[i];
          if (a && a.font && isGrayText(a.font.color)) {{
            upd['annotations[' + i + '].font.color'] = textSecondary;
          }} else if (a && a.font) {{
            var bvar = brandTextVar(a.font.color);
            if (bvar) {{
              upd['annotations[' + i + '].font.color'] = brandColors[bvar];
            }}
          }}
        }}
      }}
      try {{ Plotly.relayout(el, upd); }} catch (e) {{ /* chart may not be ready */ }}
      // 4. Colorbars (V6 "Avg HR") are baked per-trace via marker.colorbar.
      try {{
        var data = el.data || [];
        var tIdx = [];
        for (var t = 0; t < data.length; t++) {{
          if (data[t] && data[t].marker && data[t].marker.colorbar) tIdx.push(t);
        }}
        if (tIdx.length) {{
          Plotly.restyle(el, {{
            'marker.colorbar.tickfont.color': textTertiary,
            'marker.colorbar.title.font.color': textSecondary,
          }}, tIdx);
        }}
      }} catch (e) {{ /* no colorbar on this chart */ }}
    }});
    // Places hero is a bespoke canvas (not Plotly) -- retint it here too so the
    // theme toggle and tab activation both re-ink it (Places build delta 2).
    if (window.__placesHeroRedraw) window.__placesHeroRedraw();
    // Swap the basemap style on any open detail mini-maps (route/elevation theme
    // via CSS vars; only the MapLibre basemap needs an explicit restyle).
    if (window.__miniMapRestyle) window.__miniMapRestyle();
  }}
  // Reachable from the separate tab-routing IIFE so hidden-tab charts get
  // retinted (not just resized) when their tab is first shown.
  window.__applyChartTheme = applyChartTheme;
  function setActiveButton(mode) {{
    document.querySelectorAll('.theme-toggle button').forEach(function(b) {{
      b.classList.toggle('active', b.dataset.theme === mode);
    }});
  }}
  function applyTheme(mode) {{
    var eff = effectiveTheme(mode);
    root.classList.toggle('light', eff === 'light');
    setActiveButton(mode);
    applyChartTheme();
  }}

  var current = getStoredMode();
  applyTheme(current);

  document.querySelectorAll('.theme-toggle button').forEach(function(b) {{
    b.addEventListener('click', function() {{
      current = b.dataset.theme;
      localStorage.setItem(STORAGE_KEY, current);
      applyTheme(current);
    }});
  }});

  mq.addEventListener('change', function() {{
    if (current === 'system') applyTheme('system');
  }});
}})();

// ─── Wire listeners ─────────────────────────────────────────────────────────
// Runs immediately: this script is the last node in <body>, so the whole DOM
// (every section's placeholder divs + inert chart specs) has been parsed. The
// Plotly bundle is a render-blocking <head> script, so window.Plotly is ready;
// the charts themselves are plotted lazily per section by renderView(), not at
// parse time. Do NOT gate this on the window `load` event: `load` also waits for
// web fonts, the map chart's tiles and the analytics script, so tab routing /
// the detail panel / calendar clicks would be dead until all of those finish
// (and forever if one hangs). Every Plotly call below is also guarded so a
// blocked CDN (ad-blocker / privacy filter / offline) can't throw and take the
// whole interactive UI down along with the charts.
(function() {{
  // ─── Lazy chart rendering ─────────────────────────────────────────────
  // Charts are emitted (fig_html) as an inert placeholder div plus a
  // <script type="application/json"> spec, NOT an inline Plotly.newPlot. We
  // plot each section's charts the first time that section is shown, so a
  // direct link / tab switch no longer stalls behind every other section's
  // charts, and each chart is plotted while its container is visible (correct
  // width, no 0-width-then-resize snap). Because the charts aren't rendered at
  // boot, the SYNC/CLICK plotly event listeners can't be wired up front — they
  // attach per chart in wireChart(), right after that chart's newPlot.
  function wireChart(el) {{
    if (!el || typeof el.on !== 'function') return;
    if (SYNC_IDS.indexOf(el.id) !== -1) {{
      el.on('plotly_relayout', function(ed) {{ syncRange(el.id, ed); }});
    }}
    if (CLICK_IDS.indexOf(el.id) !== -1) {{
      el.on('plotly_click', function(data) {{
        if (!data.points || !data.points.length) return;
        var pt = data.points[0];
        if (pt.customdata) showDetail(String(pt.customdata));
      }});
    }}
  }}
  function renderView(name) {{
    if (!window.Plotly) return;
    var view = document.getElementById('view-' + name);
    if (!view) return;
    view.querySelectorAll('[data-plotly]:not([data-rendered])').forEach(function(div) {{
      var spec = document.querySelector('[data-plotly-spec="' + div.id + '"]');
      if (!spec) return;
      var fig;
      try {{ fig = JSON.parse(spec.textContent); }} catch (e) {{ return; }}
      try {{ Plotly.newPlot(div.id, fig.data, fig.layout, fig.config); }}
      catch (e) {{ return; }}
      div.setAttribute('data-rendered', '1');
      wireChart(div);
    }});
  }}
  window.__renderView = renderView;

  // Calendar cells are hand-built SVG (not Plotly) — wire them to the day view.
  document.querySelectorAll('.hm-cell[data-date]').forEach(function(c) {{
    c.addEventListener('click', function() {{ showDay(c.getAttribute('data-date')); }});
  }});

  // Calendar hover card -- mouse only. Touch is left alone so a tap still
  // opens the day panel, which shows the same record chips.
  (function() {{
    var tip = document.createElement('div');
    tip.className = 'hm-tip';
    tip.setAttribute('aria-hidden', 'true');
    document.body.appendChild(tip);
    function hide() {{ tip.classList.remove('show'); }}
    function show(c) {{
      var html = '<div class="hm-tip-date">' + esc(c.getAttribute('data-date')) +
                 ' \u00b7 ' + esc(c.getAttribute('data-mi')) + ' mi \u00b7 ' +
                 esc(c.getAttribute('data-acts')) + '</div>';
      var recs = c.getAttribute('data-records');
      if (recs) recs.split('|').forEach(function(r) {{
        var i = r.indexOf(':');
        html += '<div class="hm-tip-rec">' + (REC_ICONS[r.slice(0, i)] || '') +
                esc(r.slice(i + 1)) + '</div>';
      }});
      tip.innerHTML = html;
      var b = c.getBoundingClientRect();
      tip.classList.add('show');
      var w = tip.offsetWidth, h = tip.offsetHeight;
      var x = Math.min(Math.max(8, b.left + b.width / 2 - w / 2), window.innerWidth - w - 8);
      var y = b.top - h - 8;
      if (y < 8) y = b.bottom + 8;
      tip.style.left = x + 'px';
      tip.style.top = y + 'px';
    }}
    document.querySelectorAll('.hm-cell[data-date]').forEach(function(c) {{
      c.addEventListener('pointerenter', function(e) {{
        if (e.pointerType === 'mouse') show(c);
      }});
      c.addEventListener('pointerleave', hide);
    }});
    window.addEventListener('scroll', hide, true);
  }})();

  // Close detail panel on backdrop click or Escape
  var bd = document.getElementById('detail-backdrop');
  if (bd) bd.addEventListener('click', closeDetail);
  document.addEventListener('keydown', function(e) {{
    if (e.key === 'Escape') closeDetail();
  }});

  // ─── Page/tab routing ─────────────────────────────────────────────────
  (function() {{
    var tabs = document.querySelectorAll('.tab[data-view]');
    function activateView(name, skipHash) {{
      tabs.forEach(function(t) {{
        t.classList.toggle('active', t.dataset.view === name);
      }});
      // Keep the pre-paint attribute (set by HASH_INIT_JS, which drives the
      // "which section shows before JS runs" CSS) in sync with runtime switches.
      document.documentElement.setAttribute('data-view', name);
      document.querySelectorAll('.view').forEach(function(v) {{
        v.classList.toggle('active', v.id === 'view-' + name);
      }});
      // Plot this section's charts on first activation (they ship as inert JSON,
      // not inline newPlot — see renderView above). Rendering here, while the
      // section is visible, gives each chart its real container width up front.
      renderView(name);
      // A chart plotted the instant its view flips to display:block can still
      // read a 0 width before the browser lays the card out. Wait one frame for
      // layout, THEN resize each chart to its container. (Don't autorange --
      // several charts set intentional fixed ranges.) Retint AFTER resize, not
      // before (spec R6) -- a retint issued right after a lazily-rendered
      // chart's still-in-flight initial draw can get clobbered by that chart's
      // own later redraw.
      if (window.Plotly) {{
        requestAnimationFrame(function() {{
          var view = document.getElementById('view-' + name);
          if (view) view.querySelectorAll('.js-plotly-plot').forEach(function(el) {{
            Plotly.Plots.resize(el);
          }});
          if (window.__applyChartTheme) window.__applyChartTheme();
          // Apply mobile simplifications + thin crowded axes now that the view's
          // charts exist with real width (charts render lazily, so the boot-time
          // mobile pass couldn't reach a not-yet-shown section's charts).
          if (window.__applyMobile) window.__applyMobile();
          else if (window.__thinTicks) window.__thinTicks();
        }});
      }} else if (window.__applyChartTheme) {{
        window.__applyChartTheme();
      }}
      // Boot-time activation reads FROM the hash to pick `name` -- writing a
      // bare '#name' back immediately would strip any section-specific
      // sub-state suffix (e.g. Places' '?v=sd&b=terrain') before that
      // section's own script gets a chance to read it, breaking restore on
      // a SECOND reload (the first reload still works off the pre-strip
      // hash, but the strip happens during that same load, so a follow-up
      // reload sees only the bare hash). A real tab CLICK still normalizes
      // to the bare section name -- that's a deliberate "go to this section
      // fresh" action, not a restore.
      if (!skipHash) history.replaceState(null, '', '#' + name);
      var at = document.querySelector('.tab[data-view="' + name + '"]');
      if (at) at.scrollIntoView({{behavior: 'smooth', block: 'nearest', inline: 'center'}});
    }}
    tabs.forEach(function(t) {{
      t.addEventListener('click', function() {{ activateView(t.dataset.view); }});
    }});
    // The hash may carry a section-specific sub-state after '?' (e.g. the
    // Places hero's View/Map selection, '#places?v=sd&b=terrain') -- strip it
    // before matching a view id, or the lookup below always misses and falls
    // back to 'overview'. Each section's own script (if any) re-reads
    // location.hash itself to restore its sub-state; this routing IIFE only
    // owns the section-level part.
    function viewFromHash() {{
      var h = (location.hash || '').replace('#', '').split('?')[0];
      return document.getElementById('view-' + h) ? h : 'overview';
    }}
    // Direct hash edits / browser back-forward now route to the right section
    // (previously the hash was read only once, at boot). pushState/replaceState
    // don't fire 'hashchange', so Places' sub-state writes won't re-trigger this.
    window.addEventListener('hashchange', function() {{ activateView(viewFromHash(), true); }});
    activateView(viewFromHash(), true);
  }})();

  // ─── Mobile: re-fit charts, thin crowded axes, simplify ──────────────────
  (function() {{
    var mq = window.matchMedia('(max-width:640px)');
    // Dense time/numeric charts: thin ticks to ~1 per 100px (x) / 80px (y).
    // Categorical charts are excluded — nticks can drop their category labels.
    var DENSE = [
      {{id: 'chart-volume', dual: false}},
      {{id: 'chart-elevation', dual: false}},
      {{id: 'chart-hr', dual: false}},
      {{id: 'chart-pace', dual: true}},
      {{id: 'chart-run-pace-hr', dual: false}},
      {{id: 'chart-run-hr-temp', dual: false}}
    ];
    function thinTicks() {{
      if (!window.Plotly) return;
      var mobile = mq.matches;
      DENSE.forEach(function(c) {{
        var el = document.getElementById(c.id);
        if (!el || !el._fullLayout) return;
        var w = el.clientWidth || 0, h = el.clientHeight || 0;
        if (w === 0) return;  // hidden view — recomputed on activation
        var nx = mobile ? Math.max(2, Math.floor(w / 100)) : 0;  // 0 = auto
        var ny = mobile ? Math.max(2, Math.floor(h / 80)) : 0;
        var upd = {{'xaxis.nticks': nx, 'yaxis.nticks': ny}};
        if (c.dual) upd['yaxis2.nticks'] = ny;
        Plotly.relayout(el, upd);
      }});
    }}
    window.__thinTicks = thinTicks;
    function simplify(mobile) {{
      if (!window.Plotly) return;
      var vol = document.getElementById('chart-volume');
      if (vol && vol._fullLayout) Plotly.relayout(vol, {{'xaxis.rangeslider.visible': !mobile}});
      var segs = document.getElementById('chart-segs');
      if (segs && segs._fullLayout) Plotly.relayout(segs, {{'xaxis.tickfont.size': mobile ? 8 : 10}});
      var arch = document.getElementById('chart-x-archetypes');
      if (arch && arch._fullLayout) {{
        var upd = {{}};
        for (var i = 0; i < 8; i++) upd['annotations[' + i + '].visible'] = !mobile;
        Plotly.relayout(arch, upd);
      }}
    }}
    function applyMobile() {{ simplify(mq.matches); thinTicks(); }}
    // Reachable from activateView so a lazily-rendered section's charts get the
    // mobile simplifications (rangeslider off, thinned ticks) on first show.
    window.__applyMobile = applyMobile;
    // Debounced resize → re-fit active charts, then re-thin ticks for new width.
    var t;
    function onResize() {{
      clearTimeout(t);
      t = setTimeout(function() {{
        if (!window.Plotly) return;
        document.querySelectorAll('.view.active .js-plotly-plot').forEach(function(el) {{
          Plotly.Plots.resize(el);
        }});
        thinTicks();
      }}, 150);
    }}
    window.addEventListener('resize', onResize);
    if (window.visualViewport) window.visualViewport.addEventListener('resize', onResize);
    mq.addEventListener('change', applyMobile);
    applyMobile();
  }})();

  // ─── Bottom-sheet swipe-to-dismiss ───────────────────────────────────────
  (function() {{
    var panel = document.getElementById('detail-panel');
    if (!panel) return;
    var sy = 0, drag = false;
    panel.addEventListener('touchstart', function(e) {{
      if (!window.matchMedia('(max-width:640px)').matches) return;
      sy = e.touches[0].clientY; drag = true;
    }}, {{passive: true}});
    panel.addEventListener('touchmove', function(e) {{
      if (!drag) return;
      var dy = e.touches[0].clientY - sy;
      if (dy > 0) panel.style.transform = 'translateY(' + dy + 'px)';
    }}, {{passive: true}});
    panel.addEventListener('touchend', function(e) {{
      if (!drag) return;
      drag = false;
      var dy = e.changedTouches[0].clientY - sy;
      if (dy > 80) {{
        panel.style.transform = 'translateY(100%)';
        setTimeout(function() {{ panel.style.transform = ''; closeDetail(); }}, 240);
      }} else {{
        panel.style.transform = '';
      }}
    }});
  }})();
}})();
"""


# ─── Theme toggle SVGs ──────────────────────────────────────────────────────

THEME_TOGGLE_SVGS = {
    "light":  '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/></svg>',
    "dark":   '<svg viewBox="0 0 24 24"><path d="M21 12.79A9 9 0 1 1 11.21 3a7 7 0 0 0 9.79 9.79z"/></svg>',
    "system": '<svg viewBox="0 0 24 24"><rect x="2" y="4" width="20" height="14" rx="2"/><path d="M8 21h8M12 18v3"/></svg>',
}
