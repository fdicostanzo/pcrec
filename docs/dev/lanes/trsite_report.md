# trsite report

## Verdict
`ofs-need` was retired on purpose. Fixed by removing it from TRACE_SITES (check-side only). Trace arm now rc=0, 23/23 keys reached.

## Cause
wsc6 (76e80e89b, D172 S2 commit 6, 2026-10-22) deleted `ofs_pred_trace` in src/gen/emit_dfa.c, the only emitter of `PCREC_CAND_TRACE_REC("PRESENCE","-",sig,"ofs-need")`, along with the old-decision statements (need/plan_hint) on window sites. TRACE_SITES was not updated, so the "every declared key reached" check has been red since. `git grep '"ofs-need"' main -- src memfn/src lib` = 0.

## Class
Declared-key list outlives its emitter. Siblings: all 23 other TRACE_SITES keys and all 8 FALLBACK_TRACE_SITES keys grep-counted in src/memfn/src/lib: every one has >=1 emitter literal (e.g. pf-of 3, req-from 1, st-why 1); ofs-need alone was 0. TRACE_EXTRA_PINS does not name ofs-need. Gate status: no make target, CI job or mech row runs `emit_sweep.py --trace`; it runs only by hand (sweep lanes), so nobody's gate was red; the miss surfaced in a manual run (flipref). A check nobody runs by default is itself a finding (the miss sat ~2 months).

## Fix
scripts/emit_sweep.py: "ofs-need" removed from TRACE_SITES with a comment naming 76e80e89b (as `form-other` does). Commit 0b000fdf8.

## Validation
`emit_sweep.py --ref main~1 --tree-rev main --trace --no-self-check` (under boxlock): trace CLEAN, "declared site keys reached (working): 23/23", emit_sweep: DONE rc=0 (154 s). Log: $PCREC_TMPDIR/scratch/trsite/trace.log. Control: on the recorded working stream (trace_b.tsv) filtering out the still-emitted key `req-from` makes the check's missing-list `['req-from']` (would turn run_ok False); unfiltered it is empty.

## STATE AT HANDOFF
Last ruling applied: none (rulings file empty). Committed on lane/trsite; nothing owed. Not done: no gate was added to run --trace by default (not chartered).
OWED: none
