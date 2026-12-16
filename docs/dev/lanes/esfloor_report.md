# esfloor report

## Summary
The 8 FAILs in `scripts/tests/emit_sweep.py.test` ("plant <arm> producing|artifacts floor +1: rc=0") were a real population growth: every composition arm now measures 40 producing / 94 artifacts (489 composition files), above the 39 / 90 floors. Floors re-pinned AT the measured value; the test now ends 38 passed, 0 failed.

## Cause
Commit 9d3f6fb0b (the [ENG-TDFA] U3 merge) added `tests/rxtsource/fixtures/deliver_zerocall.rxtin`, a one-file fixture with two targets (`zerocall`, `zerocallplain`) that builds itself. It adds +1 producing file and +4 artifacts to EVERY arm (plain, `-e utf8`, `--engine=vm`, `-fmemfn-simd=x86-64`, `-fcomments`; all measured 40 / 94, 489 files).
Bisect, vm arm, one binary per commit (population line): 7e62eefe3 488 files 39/90 (premise holds: equals the old pins); 2bf56c0be 488 39/90; 9d3f6fb0b^1 488 39/90; 9d3f6fb0b 489 40/94; 5a55e750e ([FLAG-DEMOTE]) 489 40/94; 020290966 489 40/94. The [FLAG-DEMOTE] merge is not the cause; the kit merge is not either. A genuine new fixture, not a miscount: no STOP.

## Re-pin
`scripts/emit_sweep.py`: PINS composition_producing_floor 39 -> 40, composition_artifacts_floor 90 -> 94; COMPOSITION_EXTRA_PINS for `-e utf8`, `--engine=vm`, `-fmemfn-simd=x86-64`, `-fcomments` likewise; an [ESFLOOR] comment names the cause commit. Other pins untouched.

## Validation
`scripts/boxlock run --label esfloor -- timeout 1800 bash scripts/tests/emit_sweep.py.test`: checks passed 38, failed 0, runtime about 721 s; every plant (plain, utf8, vm, simd, comments, producing and artifacts) goes red at floor+1. `make strict`: clean.

## STATE AT HANDOFF
Complete; committed on lane/esfloor. Last ruling applied: none. Nothing owed.
OWED: none
