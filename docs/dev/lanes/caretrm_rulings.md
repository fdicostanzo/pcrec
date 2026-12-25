# caretrm: rulings (main, 2026-12-25, recorded by the lane)
- **R-1 "dead branch": (b).** A branch that cannot match is no way to match, so the walk skips it; the gate stays 0 movers, the
  7 included. "Cannot match" comes from the one never propagation (kindrow.def's NEVER column, `pcrec_never_by_row`), not from a
  second list of dead shapes. If the walk cannot ask it in a few lines without a new pass: stop and tell. (c) stays out.
  STATUS: built, measured, STOPPED: it moves more patterns than it cures (caretrm_report.md). A new ruling is needed.
- **R-2 the `used` column: ask plainly.** The listing then says `yes`, which facts_listing.md §4.1 means. C text must not move.
  STATUS: done.
- Bytes again tonight with one process; the sections not before 02:50 on 2026-12-26; no shell variable N in a job that runs make.
  Main sends the cloud test and mechrows runs.
