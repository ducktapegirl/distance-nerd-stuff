# Future work: how plain rides and gravel rides are classified

**Status:** open question, to revisit as gravel rides accumulate · **Created:** 2026-12-07 · **Owner:** the athlete

## Why

The first gravel ride arrived on 29 Nov 2026. Strava logged it with `sport_type` "GravelRide", a type
no code knew, so it fell through every sport list at once: the e-paper card lost its bike glyph and
printed a run pace. The fix grouped gravel rides with mountain biking everywhere, and replaced the
eight scattered sport lists with one table so the next new type is a one-line change.

That fix deliberately decided nothing else. More gravel riding is coming, and two questions are still
open. This note records them, and the current behavior, so they can be answered with real data.

## How classification works today

`nerd_common/sports.py` is the single source:

- **`FAMILY`** maps every Strava `sport_type` to a fine-grained family. `MountainBikeRide` and
  `GravelRide` → `mtb`, plain `Ride` → `ride`, `EBikeRide` → `ebike`, `Run` → `run`,
  `TrailRun` → `trail_run`, and so on. `sport_type` itself is never changed, so "GravelRide" is still
  on every gravel ride, ready for a separate analysis.
- **Named groups** are sets of families, and each surface counts through one:
  - `MTB = {mtb}`: the Strava dashboard's mountain-bike charts, stats, records and calendar color
  - `ANY_BIKE = {mtb, ride, ebike}`: the e-paper feed (`is_bike`, the bike glyph, bike totals) and
    the Places views' bike bucket
  - `ART_FAMILY`: the Art views and the landing tile, which color `mtb`, `ride` and `ebike` alike
  - the Top-20 segments chart, which charts a segment as MTB when it has a mountain-bike or gravel
    effort and otherwise only plain rides, so pure road-ride segments are left out

**E-bike handling is confirmed correct** (owner, 2026-12-07): e-bike rides stay out of the dashboard's
MTB charts and segment charts, and count as bikes in the feed and Places. That is not part of this
question.

## The open questions

1. **Should plain `Ride` join the dashboard's MTB group?** Today the handful of plain rides (park cruises,
   family rides) count as bikes on the e-paper panels and in Places, but not in the dashboard's MTB charts. If
   gravel and road riding grow into a real share of riding, "MTB" may want to become "bike".
   - To change it, edit `MTB` in `nerd_common/sports.py`, or add a `BIKE` group and point the dashboard
     at it. Labels such as "Mountain bike ride" and "Longest MTB" would need renaming to match.
2. **When should gravel become its own family?** Once there are enough gravel rides to say something on
   their own (speed against MTB, seasonality, terrain), give `GravelRide` its own `gravel` family and
   decide, group by group, whether it stays in `MTB`/`ANY_BIKE`. Nothing has to be re-fetched: every
   row still carries `sport_type` "GravelRide".
3. **Should the segment chart's groups follow whichever answer 1 gets?**

## Why not use Strava's `type` field

Every activity row also carries Strava's older `type` column. It is coarser than `sport_type`:
- `Ride` covers MountainBikeRide, GravelRide and plain Ride.
- `Run` covers Run and TrailRun.
- `Workout` covers Pickleball, Pilates, part of RockClimbing, and Workout.

Grouping by it would answer question 1 ("yes, all rides together") by accident, and would merge sports
the dashboard keeps apart. `segment_efforts.csv` has no `type` column at all. So `type` is fetched but
unused, and `FAMILY` makes the grouping explicit instead.

## Done when

The owner has picked an answer for 1 and 2, and the change is one edit to a group or a `FAMILY` row,
plus any label wording. The QA lint (`check_sport_grouping_uses_family_table`) keeps the grouping in
that one table.
