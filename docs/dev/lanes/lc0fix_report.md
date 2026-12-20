# lc0fix report — r255 FIX-NOW items on R-55 LC-0

## Summary

Seven of the review's FIX-NOW findings are fixed on `lane/lc0fix` (cut from lane/lc0 @ a4485c62e); F3, F5, F10, F12 are not this lane's. No emitted byte moved. Premise confirmed: at a4485c62e the plant syntax census reports exactly 2 failing rows (S687 and S3064; the G2 twin is a copy of S3064's text, outside synall's row set) and S4651's header declared UNDETECTED. At the tip the census reports 239 rows, 0 failing; mech S687 S3064 S4651 S691 S692 S695 S4650 all DETECTED (unexpected 0, anomalies 0); sweep 0 movers.

## Fixes by finding

- F1: tests/mech/sabotages/S687_*.sh SAB_AFTER now `if (!nr) o->puts(o->u, "\n");` (ofs_fn_render's `nr`; fn_rungs stores the PREFIX row as rung 0, so nr >= 1 iff prefix != NULL). A "Re-aimed by lane lc0fix" line added. DETECTED (memfnarms 14 fail).
- F2: `->len` -> `.len` on kit_pres_run_span's by-value return in S3064's SAB_AFTER and SAB_AFTER2 and in memfn/tests/run_g2_pres.sh's S3064 twin (2 edits). Mech S3064 DETECTED (g2pres); `run_g2_pres.sh --plant S3064` prints `PLANT S3064 RED (family; oracle RED ...)`, exit 0.
- F4: new memfn/tests/check_run_comment_order.sh: in the `-fcomments` artifact the first `THE NECESSARY-RUN SEARCH` line precedes `^static inline size_t rx_reqrun__body(`, over `(?<=item )done`, `[a-c]z.{0,3}done`, `z\w*done` (the three LC-0 witnesses that carry both; `a.*z` and `(?<=abc)z` carry neither, so are not witnesses), with a literal floor of 3 (K35). Placement: hosted by tests/memfn/run_handoff_reach.sh (`make test-memfn-reach`, mech arm memfnreach), no new Makefile target, no new arm, no harness of a non-kit suite edited. Not in G2's presence family because G2 drives the kit through its own generator and never produces pcrec's `-fcomments` artifact, where the order is observable (memfn/tests/NOTES.md). S4651: SAB_SUITES=memfnreach, SAB_EXPECT=DETECTED, header text corrected; DETECTED (memfnreach 1 fail/19 pass). memfn/tests/CLAUDE.md lists the script. No new sabotage id.
- F6: kit.h comments for kit_pres_run_span and kit_pres_member_term say "bar the composer's own validation (kit_presence_check, pres_run_check)"; kit_back_bound's citation split (THE CORE RULE is window_site.md §1.2, memfn.h; the floor is §14.7).
- F7: kit.h `art->fn_body` comment names `ofs_fn_decide`.
- F8: ofsskip.c: the `if (...)` a candidate must pass block moved back above `verify_chain`.
- F9: kit.h kit_ctx comment: `exact` is 0 until LC-1a writes `ctx_exact`.
- F11: kit.h: kit_back_bound is "the positive, stand-alone form"; window_text.c's embedded FL spelling named as the second member; the generic.c `at` fold stays with Q-7.

## Plant census

`synall.py` (coordinator's, copied nowhere; run from scratch): base a4485c62e: 239 rows, 2 failing (S3064 NOCOMPILE `->` on mf_wspan; S687 NOCOMPILE `prefix` undeclared). Tip 6d6d61444: 239 rows, 0 failing.

## Detection

- `PCREC_BOXLOCK=0 CC=gcc-16 bash tests/mech/run_sabotage_matrix.sh S687 S3064 S4651 S691 S692 S695 S4650`: "7 rows (unexpected: 0, undetected: 0, unreached: 0, anomalies: 0)" at 6d6d614.
- emit_sweep vs a4485c62e (copy of lc0's sweep.sh shape): plain byte, plain utf8, `-fcomments` byte, `-fcomments` utf8: plus `-fcomments -fmemfn-simd=x86-64`: all 5 arms rc=0, movers=0 asymmetric=0 on every stream.
- `make strict CC=gcc-16`: clean. `make test-memfn-reach`: 20 pass 0 fail, including the new check. tests/ci/cloud_population.sh green (no shard regenerated: no row added or deleted; S4651's arm change moves no population), check_sab_reach_arms --selftest green, runner-plant twin check green.

## Linux legs for main

- `make -j16 && make strict && make test-memfn-reach`
- `bash memfn/tests/run_g2_pres.sh --plant S3064` (expect `PLANT S3064 RED`)
- `bash tests/mech/run_sabotage_matrix.sh S687 S3064 S4651 S691 S692 S695 S4650` (expect 7 DETECTED, anomalies 0)
- `python3 /path/to/synall.py . OUT` is a coordinator scratch script; if main wants the census on Linux, copy it from /var/tmp/pcrec-claude/scratch/crit-memfn-lc0/.coord/synall.py (it hardcodes gcc-16; use gcc there).

## Charter vs committed

Charter: F1, F2, F4, F6, F7, F8, F9, F11, census 0, mech DETECTED, sweep 0 movers, strict. Committed: all of it. Comment edits are in memfn/src only (kit.h, ofsskip.c); sweep shows no byte moved. Not done by design: F3, F5, F10, F12; no abi, no deny bit, no cloud-reweight.

## STATE AT HANDOFF

Tip: see `git log` on lane/lc0fix (code commit 6d6d61444, then this report commit). Rulings file empty: no entry applied. Mac suite lock removed.
OWED: none
