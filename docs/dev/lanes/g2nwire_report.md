# g2nwire report: G2-N wired as `test-memfn-g2n` and as a mech detector

## Summary

G2-N (branch `g2n` @ 80e6f9519, merged ALONE as 9c80c2ba8) is wired as make section `test-memfn-g2n` and as mech suite `g2n`. On the Mac it is green (reach 152 >= 137, answered runs 143828 >= 129400, 0 failing patterns). Under S4500-S4503 G2-N alone turns red on every one: no finding. S4506 lost its `SAB_FAMILY=arm64` tag and is DETECTED on the Mac. No expectation, space, oracle or floor of the blinded author was edited.

## Placement and wiring

- Premise: after the merge `git log -1 g2n` = 80e6f9519; run_g2n.sh runs.
- Makefile: `test-memfn-g2n: all` (touches its trailer marker first, then `bash memfn/tests/g2n/run_g2n.sh`), added to TEST_SECTIONS and to the .PHONY list. The trailer counts a section by its marker, touched before the script runs, so a SKIP on a non-arm64 host is counted as "ran" and run_g2n.sh prints `g2n: SKIP ...` and `g2n: DONE rc=0 skipped=1` (loud, never silent).
- tests/ci/cloud_test_shards.tsv: exactly one row (shard 5, weight 5 s ESTIMATE: it skips in about a second on x86 CI runners); header `unmeasured` 6 -> 7. `make test-ci-shards test-cloud-population`: green.
- run_g2n.sh edits (path/header only): `ROOT=$(cd "$HERE/../../.." ...)` (was `$HERE/..`, so build/pcrec resolves at the repo root, like run_g2.sh's `root`); a header paragraph naming the wiring; the usage line's path. Nothing else.
- memfn/tests/g2n/CLAUDE.md (D209 shape) added; one line in memfn/tests/CLAUDE.md. `check_claudemd_size.sh --all`: no g2n or memfn/tests/CLAUDE.md line (the existing warnings and tests/memfn/CLAUDE.md "file not named" lines are older).

## G2-N as detector

- run_sabotage_matrix.sh: vocabulary entry and case arm `g2n` (runs the sabotaged tree's run_g2n.sh; the failure count is the trailer's `failing_patterns`, or 1 on a red rc with 0, no trailer = unmeasured ANOMALY).
- S4500-S4503: `SAB_SUITES='g2v g2n'`; "lands later" prose replaced.
- G2-N ALONE (copies of the rows with `SAB_SUITES='g2n'` via `MECH_SAB_DIR`, on the Mac, at 8f3d2c8c9): 

| row | g2n result |
|---|---|
| S4500 | DETECTED, 151 failing patterns |
| S4501 | DETECTED, 152 |
| S4502 | DETECTED, 152 |
| S4503 | DETECTED, 96 |

Trailer: 4 rows, unexpected 0, undetected 0, anomalies 0.

## S4506

`SAB_FAMILY=arm64` dropped (and its DOC_FIGURE wording). On the Mac without the tag: DETECTED, `simdfloor:1fail/37525pass`, reach ok (at f4b45a06c). Its two-line... C4 allowlist class-6 row for S4506 removed (the tag was its only hit); `C4_ALLOW_FLOOR` 149 -> 148 in the same commit.

## Validation

- `make CC=gcc-16 test-memfn-g2n`: green, `reach=152 reach_floor=137 answered_reach=143828/143828 runs_floor=129400 failing_patterns=0`.
- S4500-S4503 alone and S4506: above.
- `make CC=gcc-16 strict`: rc 0. A plain `make CC=gcc-16` ran first.
- `bash tests/memfn/run_arch_blind.sh`: checks failed 0 (32 passed), allowlist total 148 >= floor 148. (The first run had 3 FAILs: my vocabulary comment used arch words, and S4506's stale row; both fixed.)
- `m6read_check_sab_anchors.py`: all anchors resolve, 0 stale. `cloud_population.sh`: PASS. No row was added or removed and no SAB_SUITES-only edit changes the mech shard id list, so the mech shards were NOT regenerated.
- Not run: full `make test`, `g2n_sabotage.sh`.

## Linux legs

On the dev box (x86-64) from the lane branch after `make -j16`:
- `make test-memfn-g2n` must print `g2n: SKIP host is x86_64, not arm64 ...` and `g2n: DONE rc=0 skipped=1`, rc 0, and `make test` trailer counts the section ran.
- `bash tests/mech/run_sabotage_matrix.sh S4506` reads DETECTED (text-only detector; the span_pins armv8-a cells).
- `bash tests/mech/run_sabotage_matrix.sh S4500 S4501 S4502 S4503` reads `SKIPPED-other-family` (other-family-skipped: 4), never MISSED.
- `bash tests/memfn/run_arch_blind.sh` there as well.

## Charter vs committed

All six items done as chartered. Deviation: S4506's allowlist row and C4_ALLOW_FLOOR moved (anticipated by item 7). Mech shards unchanged by design.

## STATE AT HANDOFF

OWED: none. Rulings file `docs/dev/lanes/g2nwire_rulings.md` was empty at every re-read; last applied entry: none. Branch lane/g2nwire tip: see `git log -1` (report commit on top of f4b45a06c). The Mac suite lock was released.
