# Lane k285: "state leaked across attempts" (K285)

## Result
Fixed. It was not a state leak, and the SHIPPED limits reached it: `(?:a(b)c){3}` 550 times, then `(\s+){2}$`,
ran into the internal error on the default build. It is now the ordinary "pattern too large" refusal. It never
miscompiled and no compile that succeeded before is changed.

## Which limit
Of the five `-D` limits in the entry only `PCREC_MAX_VM_EMIT_CODE_BYTES=12000` is needed (built with each of the
other four removed, and with it alone). Dropping it makes the pattern compile.
`PCREC_DEFAULT_WINDOW_SEARCH_WIDTH=3` cannot be given without `PCREC_ANCHORED_MAX_STATES` (a static assertion).

## Cause
`src/core/compile.c`, the FINAL attempt's re-emission check (`ST_FINAL`, message at compile.c:4920), compares the
attempt with the figures the unroll ladder measured for the chosen K. The order on the witness:
1. The ladder runs and chooses K=8 (no factor fits the code limit). Its figures are of an artifact WITH the
   lowered match-end machines.
2. The FINAL attempt is over the code limit. `fit_rungs[]` row `drop-end-mark` (compile.c:1952) takes it. The row
   does not restart the size term (`restart` false, compile.c:3965), so the phase stays `ST_FINAL`.
3. The retry writes another artifact (no lowered machines: total smaller, CODE larger, 28,029 to 32,470 bytes on
   the small witness), and the check asks it for the figures of step 1.

So the check compared two things that may rightly differ. Nothing is carried over from an earlier attempt that
should not be.

## Fix
`st_fired` records the fired rows (`fit_fired`) at both places the ladder ends (`st_phase = ST_FINAL`); the check
is asked only while `fit_fired == st_fired` (compile.c:4902). After such a row the attempt is answered by the two
caps, as any attempt is, and the walk goes on to the later rows. The retry keeps the ladder's K, as it did when
such a row happened to move no byte.

Class (D203): a comparison, or a decision, reading figures measured under another configuration than the one in
hand. Sites by grep of `st_*` readers and of the rows: nine rows retry without restarting the term
(decline-product, sel1-collapse, sel1-drop, drop-compound, drop-end-mark, drop-landmark-walk, drop-anchored,
drop-premul, decline-dfa-size); the one comparison covers all nine. `size_term_choose` runs before any of them.
`size_ladder_advice` (the FINAL refusal's advice, compile.c:3887) reads the same figures after such a row: it only
chooses the words of a refusal, and is left as it is (by reading; no wrong advice was produced or searched for).
The harness's compound lever also retries without restarting; it is not a shipped path and was not checked.

## Shipped limits
Witness family: `(?:a(b)c){3}` * n + `(\s+){2}$`; also units `(?:x(y)z){4}`, `(?:(a)b){3}`, `(?:a(b)c){5}` and
tails `(\s+){3}$`, `\s*$`, `(\n)?$`; n from 505 to 870. Options: `--tune` -2..2, `--unroll` 1 and 8, `-i`,
`-e utf8`, `--engine=vm`, `-fno-prefilter`, `-fprefilter`, `-fno-size-term`, `-fno-req-handoff`,
`-fno-prefilter-collapse`, `--size-cap=refuse`, `--no-captures`, raised caps, `--warn-emit-bytes=0`.
242 cases: 177 gave the internal error before, 0 internal errors after; the cases that compile before compile
after (two looked moved in the first sweep because the artifact writes its output file name; byte-identical under
one name).
At n=510 and n=520 the default refuses, and so do `-fno-prefilter`, `--unroll=1`, `-fno-size-term`, `--tune=-2`
(`--no-captures` compiles, a different artifact).

## Tests and validation
- `tests/codegen/run_fallback_table.sh` section (i): the 550-unit witness on the SHIPPED build (no lowered limit
  needed), refused for size, plus a trace-build check that it still reaches `drop-end-mark` after the ladder.
  327 passed, 0 failed.
- S6010 (removes the new condition): DETECTED, `fallbacktable:1fail/326pass`.
- `tests/ci/cloud_mech_shards.tsv` reweighed for S6010; `cloud_population.sh` green.
- `scripts/emit_sweep.py` against the branch base 63e0dc1fe: 9,633 patterns at default and `--engine=vm`
  (movers 0, asymmetric 0) and at `--engine=dfa` (movers 0, asymmetric 0).
- `make -s strict`, `make test-plan-lint test-doc-lint`, `m6read_check_sab_anchors.py`,
  `check_sab_reach_arms.py --selftest`: green.
- `summary_lint.py --drift` names `docs/summary/search_kit.md` (memfn requests.md, D251): not from this lane.

## Seen on the way (not changed)
`drop-end-mark` is a row for getting smaller that makes the CODE part larger (about 5 KB here) while it shrinks
the total. An artifact over the total limit only, with code just under its limit, could be pushed over the code
limit by it; later rows still run. Not searched for.

## Patterns for the suite
`(\s+){2}$` answers rightly on the shipped build (wrong only as a lowered-build refusal); the shipped-size shape
is in section (i). No `.rxt` row added.

## Owed
The cloud `make test` (dispatched after this commit; see the handback).

## STATE AT HANDOFF
STATE: complete but for the cloud run. Branch lane/k285, not pushed. No ruling was given (no rulings file).
