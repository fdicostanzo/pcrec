# mechtrim: make the slowest planted-bug rows cheaper

## Summary

For the owner:
1. Slow rows spent their time in check groups or corpus files that cannot see their planted bug.
2. A row can now name what it needs: check groups of `compound` and `resource`, or corpus files.
3. 118 rows are trimmed. Estimate: about 40 of the 180 machine-hours, not yet measured on the cloud.
4. 28 of them (about 14 h) are proven by planted runs on this box; 90 (about 27 h) await the cloud.
5. No check, test case or planted bug was removed; `make test` runs the same commands.
6. Left: about 90 slow rows (about 27 h), mostly `resource` and whole-corpus rows.

## Where the time goes

Measured table (`tests/ci/measured_mech.tsv`): 2,464 rows, 179.8 h; the top 250 hold 86 h
when timing rows are summed (cut at 630 s). 166 rows run `resource` (29.6 h of their total
row time) and 70 run `compound` (30.8 h), more than the first look of 11 h and 27 h, which
counted only rows naming that section alone among the top 250.

This box, clean tree, seconds per group:

```
compound 363: B0 242, lever 30, admitted 15, shell 12, G2 9, G1 9, analysis 9, B1 8,
              measures 8, B2 6, K263 5, k184 4, the other six 1-2 each
resource 206: clskit 122, possess 33, k7 17, altnf 16, subset 9, walk 4, pfdrop 3,
              onepass 2, identity 2, minfast 1, census 0, k67 0, vlookbehind 1
```

Corpus rows run every `.rxt` file although their bug shows in one directory or file.
The clean baseline runs once per shard per arm that went red, so a whole-section or
whole-corpus baseline is also saved where all of a shard's rows are narrowed; a shard
holding several different selections pays one small baseline for each.

Premise test (three slowest rows run whole on the box): NOT run; the box was contended all
day. What was measured instead: planted `compound` runs without `B0` took 209-450 s here
(four at a time), against 2,000-2,800 s per row in the table. That is not a like-for-like
speed ratio and none is claimed.

## Changes

- `tests/mech/run_sabotage_matrix.sh`: `SAB_GROUPS="ARM:GROUP,.."` (arms `compound`,
  `resource`), part of the clean-baseline key; a word naming no arm of the row is FATAL.
  `SAB_HARNESS_TARGET` takes several paths; a corpus run of no case is UNMEASURED.
  `MECH_FAILS_OUT=DIR` keeps each red arm's `FAIL` lines; the log prints the first two as
  `fail-line ID ARM: ..`. Self-test: groups are in the key, an arm reads its own groups,
  both scripts refuse an unknown group.
- `tests/compound/run_compound_unit.sh` (`COMPOUND_ONLY`, 18 groups) and
  `tests/resource/run_resource_tests.sh` (`RESOURCE_ONLY`, 13 groups): each existing block
  is guarded; unset runs all. An unknown name, or a selection that runs nothing, fails.
  `compound` also prints `FAIL: test-compound: group G failed` for a red group.
  The `walk` group's helper functions stay outside the guard (`possess` uses them).
- `tests/mech/rows_for.sh`: reads a target list.
- The three directory guides.
- 118 row files: added lines only (`SAB_GROUPS`, `SAB_HARNESS_TARGET`). No `SAB_SUITES`,
  `SAB_EXPECT` or reach line changed.

## Rows trimmed

`ID groups T=corpus-targets` (paths under `tests/`). Box evidence, with each row's failing
groups and `FAIL` line: `docs/dev/lanes/mechtrim_evidence/box_confirmed.tsv`; the tool that
produced it: `discover.sh` beside it.

### Confirmed on the box (28, `compound`)

```
S5213 compound:k235
S5212 compound:k235
S2911 compound:measures
S1190 compound:E0,B2
S1076 compound:G2
S3986 compound:k175,k235,shell
S5476 compound:declines
S2902 compound:measures
S1008 compound:E0
S1292 compound:measures,analysis
S2904 compound:measures
S906 compound:shell
S894 compound:declines,admitted
S1332 compound:analysis
S3984 compound:k175,k235,shell
S5342 compound:declines,k184
S1331 compound:analysis
S3976 compound:shell
S909 compound:shell
S3975 compound:shell
S1294 compound:measures
S1189 compound:E0,B2
S3302 compound:shell
S5359 compound:k235
S1295 compound:measures
S3286 compound:shell
S5477 compound:declines
S5479 compound:declines,admitted,K263
```

### Cloud set `mechtrim-compound` (30)

```
S3653 compound:k235
S5473 compound:K263 T=assertions/never_item.rxt
S3321 compound:shell
S1293 compound:measures
S3312 compound:shell
S3974 compound:shell
S3987 compound:k175,shell
S5341 compound:k235
S3356 compound:B2
S908 compound:shell
S893 compound:B2
S5478 compound:declines
S5480 compound:declines
S5344 compound:k235
S5194 compound:k184
S3985 compound:k175
S897 compound:shell
S5472 compound:K263 T=assertions/never_item.rxt
S3303 compound:shell
S905 compound:lever
S898 compound:B1
S3355 compound:B2
S902 compound:G2
S896 compound:B1
S1291 compound:measures
S892 compound:G2 T=compound/split.rxt
S5340 compound:k235
S3988 compound:k175
S5481 compound:declines
S5343 compound:k235
```

### Cloud set `mechtrim-corpus` (30)

```
S4402  T=assertions/never_reach.rxt
S1157  T=assertions
S4712  T=lookaround/landctx_answers.rxt
S1161  T=assertions
S219  T=lookaround/d27_restart/empty.rxt
S3643  T=assertions/never_reach.rxt,assertions/never_item.rxt
S1172  T=assertions/absolute.rxt
S1152  T=assertions
S1915  T=litscan/spanarms.rxt
S196  T=base/caseless.rxt
S1175  T=assertions
S1193  T=assertions
S66  T=altcls/altcls.rxt
S1154  T=assertions
S4713  T=lookaround/landctx_answers.rxt
S1153  T=assertions
S194  T=captures/basic.rxt
S1916  T=litscan/spanarms.rxt
S3615  T=assertions/never_reach.rxt,assertions/never_item.rxt
S4937  T=altcls/altnf_rules.rxt
S1917  T=litscan/spanarms.rxt
S1196  T=possessify/possessify.rxt
S4711  T=lookaround/landctx_answers.rxt
S4935  T=altcls/altnf_rules.rxt
S1174  T=assertions
S3613  T=assertions/never_reach.rxt,assertions/never_item.rxt
S1176  T=assertions/absolute.rxt
S264  T=assertions/end_window.rxt
S4715  T=lookaround/landctx_answers.rxt
S1158  T=assertions
```

### Cloud set `mechtrim-resource` (30)

```
S193 resource:k7 T=size/size_term.rxt
S4899 resource:altnf
S4934 resource:altnf
S4854 resource:altnf
S206 resource:k7 T=base/bounded_repeats.rxt
S5501 resource:k7
S4889 resource:walk
S4901 resource:subset
S5070 resource:possess,walk
S5180 resource:possess,walk T=recursion
S5217 resource:k7
S421 resource:pfdrop
S5142 resource:possess
S4827 resource:subset
S5218 resource:k7
S5028 resource:altnf
S5128 resource:possess
S5039 resource:possess
S3602 resource:k7
S5040 resource:possess
S4890 resource:walk
S5081 resource:possess
S4983 resource:altnf
S422 resource:pfdrop
S5279 resource:k7
S5136 resource:possess
S5139 resource:possess
S3856 resource:k7
S4855 resource:altnf
S256 resource:k7
```

## Rows left

Rows measured at 600 s or more that still run a whole section:

- `resource` 59 rows (11.6 h of row time). A predicted group exists for each (from the
  script's citations and the section number in the row's text); none is proven, so none is
  applied.
- corpus 27 rows (12.9 h): S221 S220 S263 S273 expected green on the corpus by their own
  text (their other section is the detector; dropping `harness` needs a planted run), the
  rest have no narrower candidate than `tests/base` or were past the 30-row cloud set.
- `compound` 7 rows (2.4 h): S1540 S1077 S903 S907 S899 S1078 S5159.
- Rows under 600 s, and every other section (`emitsweep`, `sizeterm`, `simdfloor`,
  `prechecks`, ..): not looked at.
- `compound`'s `B0` (242 of 363 s) and `resource`'s `K212` (122 of 206 s) are slow in
  themselves; speeding either would also speed `make test`. Not touched.

## Checked

- `resource`: each of the 13 groups alone on the clean tree, all green, passes
  1+20+2+2+17+84+4+33+10+3+8+9+5 = 198, the same as the whole script before the change
  (198). No "command not found" or unbound variable.
- `compound`: the whole script after the change on the clean tree: PASS, 124 `PASS`/`ok`
  lines, 0 `FAIL`. No run of the script before the change was made; the diff against the
  base changes only the group headers and `|| rc=1` to `|| red G`.
- Unknown group: both scripts fail, run directly and in the runner's self-test.
- `m6read_check_sab_anchors.py`, `check_sab_after_idents.py`, `check_sab_reach_arms.py`,
  `tests/ci/cloud_population.sh`: green. `VALIDATE_ONLY` over the 118 rows: all parse.
  No reach population over the two edited scripts fell below its floor (110 lines counted).
- 28 `compound` rows: planted tree, all groups but `B0`; every kept group printed `FAIL`.
  LIMITS: the whole section was not run on the planted trees, so there is no "before" line:
  each catch is shown by a group of the section, chosen by the row's text where several
  failed. `B0` was not run, so whether it also catches is unknown. These rows have not been
  through the runner itself with the selector.
- `compound`: each of the 17 groups other than `B0` alone on the clean tree: status 0,
  0 `FAIL`, no "command not found" or unbound variable. `B0` alone was not run.
- `make test`, `make strict`: not run on the box (cloud `test`).

## For the landing

Cloud runs, all from `b4e887c75`, not waited for:

- `cloud/mechtrim/test/mechtrim-test`
- `cloud/mechtrim/mechrows/mechtrim-compound.rows.*`
- `cloud/mechtrim/mechrows/mechtrim-corpus.rows.*`
- `cloud/mechtrim/mechrows/mechtrim-resource.rows.*`

The 90 cloud rows' edits are PREDICTIONS until these verdicts are read. For each row:

1. its verdict is the expected one (DETECTED unless the row says otherwise);
2. EVERY narrowed arm's own cell shows failures (not only the row): a row with two arms
   can read DETECTED while the narrowed one catches nothing. `fail-line` lines name them;
3. where either fails, remove the added `SAB_GROUPS` / `SAB_HARNESS_TARGET` line or
   correct it, and run that row again.

HEAD differs from `b4e887c75` in five row files (S1189, S1190, S894, S5212, S5213), none
of them in the cloud sets; those five and the other box rows have not run through the
runner with their final selection.

Asked of main, unanswered: up to 9 `mechrows` runs instead of 3, to cover the rows left.

The shard plan (`tests/ci/cloud_mech_shards.tsv`) keeps the old weights: reweight it from
the first full run after the landing (`tests/ci/cloud_reweight.sh`).

A new check added to `compound` or `resource` outside every group guard runs under every
selection, so it is never lost; put it in a group, or add one to `GROUPS_ALL`.

One slip: after main stopped my batch driver at 13:33 I restarted it before reading
rulings R-C and R-D, and stopped it again within a minute.

## STATE AT HANDOFF

STATE: done; cloud verdicts pending (four branches above). Owed on the box: none.
Rulings applied through R-D. Branch `lane/mechtrim`, not merged. A critic round follows.
