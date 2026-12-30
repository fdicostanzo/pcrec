# shown7pins: re-pin the corpus counts after lane/shown7 (2026-12-29, sonnet)

## Cause

Confirmed. The only `.rxt` difference from `d78dd57ee^1` to main is the added `tests/shown/group_shapes.rxt`
(76 blocks, 964 expectation lines, 742 of them in `# pcre2-only` blocks). The merge did not re-pin.

- rxtsource: files +1, blocks +76, lines +964, C3 pcre2-only +742, C3 PASS +222 = 964 - 742. Exact.
- startset: all 58 movers are rows of that file (`manifest_s2_vm_forced`); none gone or re-keyed.
  The list's rule: a block is in it when `--engine=vm` gives it a start-set seek (a prefilter-less,
  unanchored, handoff-free VM artifact whose table is its `start_set` fact). `[vm-iff]`, `[vm-route]`,
  `[vm-table]`, `[vm-deny]` and `[vm-movers]` pass over the whole corpus with the new rows.
- D3 floor (outside `make test`, so CI could not show it): stale too. 22 census members gained, all patterns
  of the new file; compiles +37 per cell (38 distinct patterns, `(?:|(?<=aaa))a{1,4}$` already in the corpus).

## Fixed

`scripts/regen_pins.py --base d78dd57ee^1` (lost=0, problems=0): `tests/rxtsource/run_rxtsource_tests.sh`
(10 counts), `tests/startset/manifests/manifest_s2_vm_forced.tsv` (+58), `tests/memfn/d3_census.tsv` and
`d3_floor.tsv`. By hand only: the four D3 hand notes it marked `[RE-READ]`.

## Checked

- `make test-startset` rc=0, `[vm-movers]` 0 off-diagonal (6302 forced, 1128 auto rows).
- `make test-rxtsource` rc=0, 404 files / 9625 blocks / 137323 lines.
- `tests/compound/check_admitted.py`: 0 failures, 105 admitted, manifest unchanged.
- `run_axes.sh`, `AXES=--engine=dfa`, the new file: 0 mismatches, 0 undocumented refusals; its K35 floors
  red as expected on a one-file subset.
- `summary_lint.py --drift`: `docs/summary/search_kit.md` drifted (D240), not this lane's.

## Sibling pins

- Moved: rxtsource counts, `manifest_s2_vm_forced`, D3 census and floor.
- Unchanged: `manifest_s2_vm_auto`, `manifest_s3_dfa`, `tests/compound/admitted.tsv`.
- Not moved by this file: the lookaround `po:` count (that directory only).
- Other corpus walkers: `grep -rlE -- "--include='\*\.rxt'|-name '\*\.rxt'|\*\*/\*\.rxt|tests/\*/\*\.rxt" tests scripts`
  names 41 files. CI ran the `make test` ones under `make -k` and only these two sections were red. Full-suite-only kinds are left to the cloud run.
- Defect class: a corpus file merged without the regen step. Rule broken: BOILERPLATE "ADDING OR CHANGING A
  .rxt FILE" (D94 addendum). Fix shape: the landing of a change touching `*.rxt` runs
  `regen_pins.py --check --base <pre-merge main>`, made to exit non-zero when any pin would move (today
  only a loss does); that one command covers all three corpus pins, including the one CI cannot see.

## STATE AT HANDOFF

Branch `lane/shown7pins`, committed. Rulings file: empty, nothing applied. No `src/` change.
OWED: none
Cloud run: full test `shown7pins`, sent at this branch's tip (the sha is in the handback).
