# pinregen report ([CORPUS-PIN-REGEN])

## Summary
DESIGN. The command is `scripts/regen_pins.py` (a script, not a make target: it is lane-run, ~3 min, takes the box lock
from its caller, and has no place in `make test`; census_s1.py and run_d3floor.sh are already env-driven scripts).
It runs the three existing generators concurrently, then edits each pin in place: (1) the rxtsource script gained a
measure mode (`RXTSOURCE_MEASURE_OUT=FILE`: stop after C3, write NAME=value lines; RUNSH = census - known_fail - findings,
the reconciliation identity); (2) `census_s1.py` gained `NO_BENCH=1` and its corpus rows are merged into the three
manifests keyed by (id, options), bench rows and comments kept, gained rows appended; (3) `run_d3floor.sh` with
`D3FLOOR_REPIN=1`, restored byte-for-byte when only the provenance text moved. Loss detection: a count that fell
(CENSUS_*, RUNSH_*, C3_PASS, C3_VERIFIABLE), a manifest row gone with no same-(options, pattern) twin (those are
"re-keyed"), a D3 census member lost (`D3-REPIN ... -`), a `.rxt` deleted against the merge-base with main, C3 unhealthy
or a health count (timeouts) moved; any of these exits 1 (files are still written so the diff is readable).

## The three pins
PREMISE TEST on main's tree (453e9c3f4): rxtsource passes (351/7943/119782; 1m46); census_s1.py reproduces all three
manifests row-for-row by (id, options): 890 / 5049 / 53 corpus rows. NOT byte-for-byte: 26 rows (12 spanarms.rxt, 14
lookaround/d27_l1/l1d27_witnesses.rxt, in auto/forced) have a doubled backslash in the committed hex column
(`5c5c78` vs the generated `5c78`); the checks read (id, options) only, so the command ignores the hex column and leaves
those lines alone (reported, not fixed). run_d3floor.sh REPIN reproduces d3_census/d3_floor exactly modulo the provenance text.
Bench rows (17/274/18) are kept, never refreshed.

## The command
`python3 -I scripts/regen_pins.py [--check] [--only rxtsource,startset,d3] [--note LANE]`; under `scripts/boxlock run --`.
Edits: tests/rxtsource/run_rxtsource_tests.sh (measure hook only, plus `# pinregen` lead-ins when it writes),
docs/design/startset/s1/census_s1.py (NO_BENCH), scripts/INDEX.md, docs/testing.md ("Regenerating the corpus pins"),
BOILERPLATE.md (one line), docs/dev/plan.md (status line; STATE left not-started: plan_lint refuses `started` in Backlog and
the manager moves the row on landing). scripts/CLAUDE.md is at its 4 KB cap, so no line there (INDEX.md carries it).

## Validation
- `--check` on main's tree: no change on all three pins, lost=0, rc 0, 2m38 (log: scratch/pinregen/regen1.log).
- Plant (a throwaway 3-block lookaround .rxt, removed after): all three pins moved: CENSUS +1/+3/+4 and RUNSH, C3_PASS and
  C3_VERIFIABLE +4 (once the plant parsed; a first malformed plant correctly left C3 unhealthy-gated after I added
  the health gate), startset forced +3 / auto +1 rows, D3 census +4 members (c-vm cells), compiles +3 each; lost=0, rc 0.
  A second pass over the already-moved pins showed re-keyed rows (line shifts) as `~`, not LOST.
- NOT separately exercised: a deliberate loss exit (the exit-1 paths are straight-line; the rxtsource C3-unhealthy
  gate was seen only in design); worth one sabotage in review.
- `make strict` clean; `make -s test-plan-lint`, `test-doc-lint`, `entry --lint-scripts`, `test-claudemd-size` pass;
  `make test-rxtsource test-startset` green (rc 0) with the final tree. No full make test.

## STATE AT HANDOFF
Last ruling applied: none (rulings file empty). Branch lane/pinregen committed. Nothing owed. Plan row STATE is not-started
with a status line; the manager closes/moves it at landing.
