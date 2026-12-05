# r174 coordinator verification (inline; every CONFIRMED that would change code or a design)

- GENERAL-1 HOLDS: `kit/pc.sh base|subject|plant:S4194 '(?<![\s\S]{2})c+' xc` -> base 12 passed 1 failed; subject 13 passed
  0 failed; plant:S4194 12 passed 1 failed. Whole-list product_check output byte-identical base vs subject (792 passed).
- GENERAL-2 HOLDS (quote): tests/core/product_check.c:668-674 `rev_before` = `pcrec_nfa_side_reach(nfa, CHK_UPCOMING)`
  "(the emitter's reverse loop reads the same)"; callers :816, :1193; src/core/internal.h:8813 "the reverse lower bound
  (CHK_UPCOMING; product_check's simulator today, the emitter's at (b))". Not answer-level today.
- GENERAL-4 HOLDS, outcome GREEN: plant VREV (`rev-end` decline = DFACT_PRIMED only; plants/defs/VREV.sh, rc 0).
  Under both levers + --engine=dfa: `(?<=ab)c+$`, `(?<!ab)c+$`, `(?<!b\n)c*$`, `(?<=ab)c*\z`, `[ab]+(?<!ab)$` all take
  `RX_DFA_SCAN "rev-end"` (SUBJECT unplanted: "unanchored") and are 0 diff over abc\n to length 6 (78,279 cells each,
  search every start / match / find-all vs libpcre2); `mx.sh` (exact-size heap, ASan+UBSan) clean on the first two, each
  rev-end artifact carries the edge read. (i)'s rev-end witness `(?<=ab)c+$` on `abcc` from 2 is in that pool: green.
- CHECKS-1 HOLDS: plant:S4191 artifact of `(?<!ab)c+` under gcc -Wall -Wextra -Werror: "unused variable
  'rx_reverse_is_accepting_at_edge' [-Werror=unused-variable]"; plant:S4192 `(?<!x{300})c+`: "unsigned conversion from
  'int' to 'unsigned char' changes value from '256' to '0' [-Werror=overflow]". The harness GENCFLAGS carry -Werror.
- CHECKS-2 HOLDS: plant VNB (the floor-0 arm records the edge and no longer breaks; rc 0): `prodemit.sh plant:VNB` =
  checks passed 17, failed 0 (GREEN); `mdrv.sh` (static buffer) 0 diff / 4,374 cells; `mx.sh` (exact-size heap)
  heap-buffer-overflow at the first subject (`rx.c:237 in rx_search`).
- CHECKS-3 HOLDS: plant VIDX (edge table spacing always ncls; rc 0): `prodemit.sh plant:VIDX` = checks failed 0 (GREEN);
  `mdrv.sh plant:VIDX '(?<!ab)c+' ... -fno-premul-table` 440 wrong cells of 4,374 (`'c'` from 0 nomatch vs 0,1; `'ac'` from
  1 `0,2` vs `1,2`); SUBJECT same call 0 diff.
- CHECKS-4: VSRC red on 3 cells (critic's prodemit run); not re-run (no code change hinges on it beyond adding a row).
- STRUCTURE-2 HOLDS: SUBJECT `(?<=ab{64})b*` (levers, --engine=dfa): `rx_reverse_is_accepting` and
  `rx_reverse_is_accepting_at_edge` both 5,911 cells, equal; artifact 160,617 bytes. Compile instructions are the
  critic's perf numbers (+5.3%, +7.8%, lever-only), not re-timed.
