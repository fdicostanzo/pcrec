# checks findings

## Findings

CHECKS-1 CONFIRMED (maintenance, effort S) tests/core/alloc_check.c W10: three carriers have no witness; deleting each leaves W5+W10 green (kit/plant.sh, survived rc=0). (a) src/parse/ks_analysis.c:265 pcrec_sb_carry_oom (decoded view `include`; fixture `default` has no include); (b) src/dump/facts_dump.c:284 splice of plparts (W5 pattern '(?:a?){700}' has 0 part-layout rows); (c) src/gen/emit_subst.c:1193 `*oom=true` (W10 subst row is byte encoding, no case region). Witnesses in checks/drv.c (DRV=) catch all three: find_list_view("incd",-I e1/INC,"decoded"); emit_facts("a(b|c)+d") (needs TRACE_CAP >4096: 4272 allocs); utf8 subst "\\U$1\\E".
CHECKS-2 CONFIRMED (doc, effort S) W10's own contract "NULL with a message" is false on a richer fixture, unplanted: find_list_file(t.rxt) alloc 1, find_list_name("incd",-I) alloc 2, find_list_view("incd",-I,decoded) alloc 2 return NULL with err.msg "" (parse_src calloc, rxt_source.c:2934; unwrapped callers findings_dump.c:440 and ks_analysis.c:52). K227 says the findings listings were given a message (only findings_dump.c:168 got parse_answer). CLI unaffected (main.c:3434 falls to cli_print_listing's NOMEM text).
CHECKS-3 CONFIRMED by grep (maintenance, effort M) cli/main.c:79 (NULL listing) and :2600 (lrows.oom) have no check: nothing under tests/ names the message and alloc_check does not link cli/.
CHECKS-4 CONFIRMED by code (answer-check blind spot, effort S) tests/compound/entry_answers_drv.c drain(): only c[0] (group 0) of each match is collected (`add(o,c[0][0],c[0][1])`, `c[i*RX_NCAPS]`), so a kept or exported iterator that returns wrong or unset capture groups prints OK. The oracle ovector has the groups and they are not compared. Not planted.
CHECKS-5 CONFIRMED (test-coverage, effort S) K184 says next/next_n kept static; no request in compound_drive.c reqs[] (:86-101) keeps next_n, so check_entries/check_entry_answers never emit one. Added row {"keep-next_n",{0,SEARCH|NEXT_N}} (checks/drive2.c): subject emits it, base refuses it ("SIMD bracket ... mid-line"), so the fix covers it but nothing pins it. Its artifacts are also the only ones using `rx__next`: 0 of 77 keep-next artifacts contain `rx__next(rx_iter`, so the NEXT=rx__next branch in check_entry_answers.py (run_cell) is dead.
CHECKS-6 CONFIRMED (test-coverage/doc, effort S) check_entry_answers.py docstring promises a floor on "cells with two or more matches"; the code has none (only FLOOR_GROUPS=60, FLOOR_OK=400 against real 77 groups, 1170 ok, 44 skip per request) and no SKIP ceiling: about 770 of 1214 cells could turn SKIP and it still passes.
CHECKS-7 SUSPECTED (maintenance, low) S5159 SAB_REACH greps `int rx_next(rx_iter` in a default artifact: the exported path, not the static-kept line the plant breaks; it would still pass if the kept path stopped reaching ENTRY_DECL's swap. The compound arm itself does drive it.

## PROBED-AND-HELD
- reader plants caught: axes_dump carry x5, ks_analysis:282, facts splices 263/269/276/291, syntax_dump splices x2 and NOMEM tests x2, findings_dump:311, view_flush oom, u.oom, sb.c splice carry, render_prefix nomem (17 of 17 except the three in CHECKS-1).
- sb.c:547 (adopt's carry) survives: unreachable, both adopt callers pass Ctx-bound buffers (part_layout.c:649, memfn_stamps.c:381; verified below).
- added rows that pass unplanted: emit_ir, meas_list set canonical/decoded, rxt_source_tsv rich, utf8 subst, explain verb/class, emit_facts.
- baseline: unplanted W5+W10 run (plants/NULL) 22 passed, 0 failed.
- K180: 15 rows, floor -ge 15 equals the count; on subject-harness 15/15 ok, on base-harness exactly the 'dfa over the emitted-size cap' row fails (the K180 defect). The four refusal causes each have an rf2 row (never, dead, none, island); their relative order never/dead is unpinned (no pattern is both).
- check_entry_answers run: PASS, 0 failures; MAXM=512 unreachable (longest cell subject 100 chars).
- sabotage S256, S5156-S5160: SAB_BEFORE occurs exactly SAB_COUNT=1; SAB_REACH output matches EXPECT for S5156-S5160 (S256 has none). Arms: resource runs full alloc_check (section 2b), compound runs check_entries + entry answers (loud SKIP without libpcre2), core runs K180 rows. Planted: S5156 644 FAIL (630 signal), S5157 233 FAIL, S5158 254 FAIL. S5159/S5160 by reading only.
- fixtures: emit_ir passes 4264/4264 forced failures; meas_list set rows pass (arena abort = K226).

## End
CRITIC COMPLETE
