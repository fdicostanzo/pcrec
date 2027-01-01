# mechtrimfix: r446's fixes to the trimmed planted-bug rows

## Summary

1. All review fixes are in (F1 to F10); the review is filed with its rulings.
2. The runner now reads a trimmed compound arm, and the five empty corpus targets are replaced.
3. 116 rows stay trimmed, and in each the trimmed part itself fails on its planted bug (counts below).
4. One row (S194) went back to its full run: its corpus arm cannot fail at any size.
5. A renamed group or test file is now refused before a run, and an undeclared group fails the section.
6. Two new rows (S6083, S6084) keep that last guard in place.
7. An ordinary `make test` runs the same checks: compound 124 and resource 198 result lines, before and after.

## Fixes by finding

Commits: a08adcee4 (F1 to F10), 485d1d7df (self-test of the zero-arm list, shard weights), 9e383b313 (locale prefix
on two new `sort` lines), then S194 and this report.

| finding | what changed | shown red on a planted mistake |
|---|---|---|
| F1 | the runner reads the exact `test-compound: PASS|FAIL` line, the last one; the closing lines moved to `tests/compound/verdict_lines.sh`, which the runner's self-test calls and reads | old reader put back: self-test FATAL, read '' for '2' |
| F2 | S1175 to revend/stage2_captures.rxt; S3613 to utf8/wide_share.rxt; S3615 to utf8/fold.rxt + axis02_class_boundary.rxt; S3643 to uprops/size_ladder_prefilter_drop.rxt; S264 to assertions/rev_end + multiline + kreset | the counts below |
| F3 | the run's summary lists, by row, each arm of a DETECTED row that caught nothing | self-test: recording removed or misnamed is FATAL |
| F4 | `group` fails on a name not in GROUPS_ALL, in both scripts; groups_sum.sh's header corrected | guard renamed in each script: FAIL |
| F5 | the runner's field check and the anchor tripwire require each group to be declared and each target file to exist | renamed group and missing file: refused by both |
| F6 | a selection whose cases are all unjudged prints no failure count | `minfast`, `vlookbehind` with a spinning compiler and the load guard tripped |
| F7 | groups_sum.sh judges sums on a green run only | stub script that fails: FAIL |
| F8 | both make recipes set the selector empty; resource's Summary names a selection | read, not planted |
| F9 | witness and section words in S5342, S5194, S5070, S5081, S5128, S5136, S5142, S5180; S5342's reach probe points at check_declines.py; the field name in run_compound_unit.sh | S5342 reads DETECTED in the cloud |
| F10 | the MECH_FAILS_OUT block is guarded on SAB_ID | not planted |
| F11, F12, F3 per-row | one paragraph on [SAB-WITNESS-LINE] | |
| process | setup_code.md SC-63 (narrowed rows) and one sentence in SC-45 (the cap wrapper) | |

K35 (the cloud `test` red on 485d1d7df): the two lines are prefixed; the check alone passes on the box
(336 sites, 368 scripts).

S194: the brief's stop rule. Its failing arm is `rxtsource` (1 failure); `harness` read 0 with the trimmed target,
and the review found it cannot fail on the whole corpus either (dropped expectations only shrink the count). The row
is byte-equal to main's again.

Arms that caught nothing in the runs: only arms this work did not trim (`asrt`, `possdiff`, `searchpinned`), and
S194's.

## Every trimmed arm

Measured at 485d1d7df, `mechrows`, all four runs green, no anomaly, nothing undetected. A row with two trimmed
arms has two lines.

| row | arm | groups or corpus target (under tests/) | failures | cloud run |
|---|---|---|---|---|
| S66 | corpus | altcls/altcls.rxt | 18 | 53057825383 |
| S193 | resource | k7 | 9 | 53057607882 |
| S196 | corpus | base/caseless.rxt | 3 | 53057607882 |
| S219 | corpus | lookaround/d27_restart/empty.rxt | 4 | 53057607882 |
| S256 | resource | alloc | 2 | 53057678830 |
| S264 | corpus | assertions/rev_end.rxt assertions/multiline.rxt assertions/kreset.rxt | 3 | 53057678830 |
| S421 | resource | pfdrop | 4 | 53057678830 |
| S422 | resource | pfdrop | 2 | 53057678830 |
| S892 | compound | G2 | 18 | 53057825383 |
| S893 | compound | B2 | 12 | 53057825383 |
| S894 | compound | declines,admitted | 68 | 53057825383 |
| S896 | compound | B1 | 42 | 53057825383 |
| S897 | compound | shell | 2 | 53057825383 |
| S898 | compound | B1 | 28 | 53057825383 |
| S902 | compound | G2 | 25 | 53057825383 |
| S905 | compound | lever | 23 | 53057825383 |
| S906 | compound | shell | 2 | 53057825383 |
| S908 | compound | shell | 2 | 53057825383 |
| S909 | compound | shell | 2 | 53057825383 |
| S1008 | compound | E0 | 118 | 53057607882 |
| S1076 | compound | G2 | 33 | 53057607882 |
| S1152 | corpus | assertions | 541 | 53057607882 |
| S1153 | corpus | assertions | 45 | 53057607882 |
| S1154 | corpus | assertions | 480 | 53057607882 |
| S1157 | corpus | assertions | 3654 | 53057607882 |
| S1158 | corpus | assertions | 460 | 53057607882 |
| S1161 | corpus | assertions | 3 | 53057607882 |
| S1172 | corpus | assertions/absolute.rxt | 5 | 53057607882 |
| S1174 | corpus | assertions | 202 | 53057607882 |
| S1175 | corpus | revend/stage2_captures.rxt | 14 | 53057607882 |
| S1176 | corpus | assertions/absolute.rxt | 193 | 53057607882 |
| S1189 | compound | E0,B2 | 30 | 53057607882 |
| S1190 | compound | E0,B2 | 50 | 53057607882 |
| S1193 | corpus | assertions | 120 | 53057607882 |
| S1196 | corpus | possessify/possessify.rxt | 10 | 53057607882 |
| S1291 | compound | measures | 3 | 53057607882 |
| S1292 | compound | measures,analysis | 9 | 53057607882 |
| S1293 | compound | measures | 6 | 53057607882 |
| S1294 | compound | measures | 3 | 53057607882 |
| S1295 | compound | measures | 6 | 53057607882 |
| S1331 | compound | analysis | 4 | 53057607882 |
| S1332 | compound | analysis | 4 | 53057607882 |
| S1915 | corpus | litscan/spanarms.rxt | 129 | 53057607882 |
| S1916 | corpus | litscan/spanarms.rxt | 82 | 53057607882 |
| S1917 | corpus | litscan/spanarms.rxt | 109 | 53057607882 |
| S2902 | compound | measures | 3 | 53057678830 |
| S2904 | compound | measures | 3 | 53057678830 |
| S2911 | compound | measures | 4 | 53057678830 |
| S3286 | compound | shell | 2 | 53057678830 |
| S3302 | compound | shell | 2 | 53057678830 |
| S3303 | compound | shell | 3 | 53057678830 |
| S3312 | compound | shell | 3 | 53057678830 |
| S3321 | compound | shell | 2 | 53057678830 |
| S3355 | compound | B2 | 3 | 53057678830 |
| S3356 | compound | B2 | 7 | 53057678830 |
| S3602 | resource | alloc | 1 | 53057678830 |
| S3613 | corpus | utf8/wide_share.rxt | 15 | 53057678830 |
| S3615 | corpus | utf8/fold.rxt utf8/axis02_class_boundary.rxt | 5 | 53057678830 |
| S3643 | corpus | uprops/size_ladder_prefilter_drop.rxt | 38 | 53057678830 |
| S3653 | compound | k235 | 2 | 53057678830 |
| S3856 | resource | alloc | 1 | 53057678830 |
| S3974 | compound | shell | 7 | 53057678830 |
| S3975 | compound | shell | 6 | 53057678830 |
| S3976 | compound | shell | 3 | 53057678830 |
| S3984 | compound | k175,k235,shell | 23 | 53057678830 |
| S3985 | compound | k175 | 1 | 53057678830 |
| S3986 | compound | k175,k235,shell | 17 | 53057678830 |
| S3987 | compound | k175,shell | 3 | 53057678830 |
| S3988 | compound | k175 | 1 | 53057678830 |
| S4402 | corpus | assertions/never_reach.rxt | 9 | 53057678830 |
| S4711 | corpus | lookaround/landctx_answers.rxt | 42 | 53057678830 |
| S4712 | corpus | lookaround/landctx_answers.rxt | 14 | 53057752724 |
| S4713 | corpus | lookaround/landctx_answers.rxt | 7 | 53057752724 |
| S4715 | corpus | lookaround/landctx_answers.rxt | 6 | 53057752724 |
| S4827 | resource | subset | 5 | 53057752724 |
| S4854 | resource | altnf | 1 | 53057752724 |
| S4855 | resource | altnf | 2 | 53057752724 |
| S4889 | resource | walk | 2 | 53057752724 |
| S4890 | resource | walk | 2 | 53057752724 |
| S4899 | resource | altnf | 1 | 53057752724 |
| S4901 | resource | subset | 1 | 53057752724 |
| S4934 | resource | altnf | 9 | 53057752724 |
| S4935 | corpus | altcls/altnf_rules.rxt | 4 | 53057752724 |
| S4937 | corpus | altcls/altnf_rules.rxt | 2 | 53057752724 |
| S4983 | resource | altnf | 2 | 53057752724 |
| S5028 | resource | altnf | 1 | 53057752724 |
| S5039 | resource | possess | 3 | 53057752724 |
| S5040 | resource | possess | 4 | 53057752724 |
| S5070 | resource | possess,walk | 1 | 53057752724 |
| S5081 | resource | possess | 1 | 53057752724 |
| S5128 | resource | possess | 9 | 53057752724 |
| S5136 | resource | possess | 1 | 53057752724 |
| S5139 | resource | possess | 1 | 53057752724 |
| S5142 | resource | possess | 1 | 53057752724 |
| S5180 | resource | possess,walk | 17 | 53057752724 |
| S5194 | compound | k184 | 43 | 53057752724 |
| S5212 | compound | k235 | 3 | 53057752724 |
| S5213 | compound | k235 | 3 | 53057752724 |
| S5217 | resource | alloc | 1 | 53057752724 |
| S5218 | resource | alloc | 2 | 53057752724 |
| S5279 | resource | alloc | 1 | 53057752724 |
| S5340 | compound | k235 | 3 | 53057825383 |
| S5341 | compound | k235 | 3 | 53057825383 |
| S5342 | compound | declines,k184 | 12 | 53057825383 |
| S5343 | compound | k235 | 3 | 53057825383 |
| S5344 | compound | k235 | 5 | 53057825383 |
| S5359 | compound | k235 | 2 | 53057825383 |
| S5472 | compound | K263 | 32 | 53057825383 |
| S5473 | compound | K263 | 14 | 53057825383 |
| S5476 | compound | declines | 10 | 53057825383 |
| S5477 | compound | declines | 7 | 53057825383 |
| S5478 | compound | declines | 7 | 53057825383 |
| S5479 | compound | declines,admitted,K263 | 75 | 53057825383 |
| S5480 | compound | declines | 16 | 53057825383 |
| S5481 | compound | declines | 6 | 53057825383 |
| S5501 | resource | alloc | 1 | 53057825383 |
| S6083 (new) | resource | census | 1 | 53057825383 |
| S6084 (new) | compound | measures | 1 | 53057825383 |

## Tests

- Cloud `mechrows` 53057607882, 53057678830, 53057752724, 53057825383 at 485d1d7df: 119 rows, all DETECTED.
- Cloud `test` 53057897329 at 485d1d7df: red in shard 5 only, [K35] as above.
- Section counts, main's CI run 53017707460 (af99e4aae) against that `test`: compound 67 PASS + 57 ok, 0 FAIL, both;
  resource `checks passed: 198`, 0 failed, both.
- Box: the anchor tripwire, the reach-arm lint and its self-test, the cloud population check, VALIDATE_ONLY on
  the changed rows, the K35 check. `make test` and `make strict` were not run on the box.
- Dispatched from the final commit, verdicts not read here: `cloud/mechtrimfix/test/mechtrimfix-final` and
  `cloud/mechtrimfix/mechrows/mechtrimfix-s194.rows.S194`.

## For the landing

- Read the two final runs first. S194 should read DETECTED by `rxtsource`, with `harness` in the caught-nothing list.
- `tests/ci/cloud_mech_shards.tsv` was reweighted for the two new rows; on a conflict, `make cloud-reweight KIND=mech`.
- The other rows still running whole sections are listed in mechtrim_report.md, "Rows left".

## STATE AT HANDOFF

STATE: done
OWED: none
Rulings applied through R-F (2026-12-31 18:38). Branch `lane/mechtrim`, not merged. The two final cloud runs are
dispatched for the landing to read.
