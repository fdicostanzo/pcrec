# winfix report: r206 FIX-NOW and DOC items (lane/winfix)

## Summary

CHECK-1, IFACE-2, IFACE-5 fixed; IFACE-1, -3, -4, -7 and the §8.4 slip written into
docs/design/memfn/window_split.md. No emitted byte moved (emit_sweep default arm DONE rc=0).
Tip: the commit named in STATE AT HANDOFF.

## CHECK-1

tests/memfn/decider_census.py: the five accessor call shapes (`kit_tie_reseeds(`, `kit_tie_exchanges(`,
`wf_legacy_stream(`, `wf_a_choose(`, `wf_m_choose(`) join LIVE. All 8 call sites already lay in members;
the 5 prototypes (kit.h x2, window.h x3) became `excluded` rows in decider_census.tsv. HITS 62 -> 78
(62 + 8 calls + 5 prototypes + 3 definitions), MEMBER_COUNT 78 -> 83. window_split.md §7.2 has the row.

DRILL (scratch copy of memfn/src, strays in the SUBJECT spelling appended to window_ask.c:
`l < r || (l == r && kit_tie_reseeds(T_MARGIN))` and `wf_legacy_stream(E_FUNC)`; `--src` the copy, `--no-plants`):
- planted, last line: `checks failed: 3` (and `FAIL: a decider shape outside every census member: window_ask.c:429/430`): RED.
- unplanted tree, last line: `checks failed: 0` (107 passed): GREEN.
Full run with plants on the real tree: `checks passed: 118`, `checks failed: 0`.

## IFACE-2 and IFACE-5

Re-homed: kit.h's RUN MEMBER and ONE SPELLING ACCESSOR (kit_pos.c), TIE TABLE and PICK (kit_pick.c), the
TIE comment's stop/mass choosers (window_stop.c); presence.c:119-121 (window_verify.c run_member,
window_legacy.c run_rank, window_stop.c a_mass_choose); the six above/below cites (window_span.c x2,
window_frame.c, window_plan.c, window_ren.c, window.h:25); window_legacy.c's title. memfn/src/CLAUDE.md: the
four lines (wf_check, select_arm, verify-YES member, the `window_*.c` kind line; 12121 B, under 12288).
`m6read_check_sab_anchors.py` rc 0 after the edits.

LEFT AS DOC (not cheap, pre-existing window.c cites naming no one file): finder.c (7 sites), compose.c (6),
gate.c (2), precheck.c (1), and kit.h's remaining ~18 "window.c" cites (renderer tables, Table E, wf_renders, etc.:
each needs its own home chosen); they say "window.c" for "the window family".

## DOC items

window_split.md: new "§R2.3 post-build (r206)" block (before §R2.2, with the by-id list; "Read" line
updated); IFACE-1 in R-1's reading (D204 protects representations, not names; conformance measure = the table census, 2, both whole row objects, no layout reads; the 15/4/23/34 = 76 name census, 64 of 76 static at base, 29 -> 111 externals kept as information), also one sentence in §4.1; IFACE-3 file kinds with counts in §4.4 (8 table, 2 arm, 8 object, 3 row-payload
(+find), 1 residue; 10 of 22 hold a table/object); IFACE-4 in §9; IFACE-7 in §1 Goal 1 and §4.4; §8.4 G6 row:
base frames over 3072 B are TWO, measured on a git archive of edac5b629 with the G6 command's compile under
gcc-16: wf_parts_prepare 3504, kit_class_same 3312 (next, wf_parts_check, 3040; tip 3488 and 3312).

## Gates

- make CC=gcc-16 test-memfn-rows: rc 0, last line `checks failed: 0`; test-memfn-finder: rc 0, `checks failed: 0`; test-memfn-link: rc 0, `checks failed: 0` (no `*** [test-` lines).
- m6read_check_sab_anchors.py: rc 0, last line `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner`.
- decider_census.py --root .: rc 0, `checks failed: 0`.
- --plant-check: run_g2_win.sh rc 0 `plant-check: 39 plants, 39 edits, 0 bad`; run_g2_pres.sh rc 0 `34 plants, 40 edits, 0 bad`; run_proof.sh rc 0 `6 plants, 6 edits, 0 bad`; run_wreply.sh rc 0 `2 plants, 4 edits, 0 bad`.
- ZERO MOVERS: `emit_sweep.py --ref 363235e87 --tree-rev <tip>`: rc 0, last line `emit_sweep: DONE rc=0` (648 s, no `movers=` line above 0).

## Deviations

None. The PREMISE TEST's census figure was 62 at 363235e87 as stated. The Mac suite lock was taken and released.

## STATE AT HANDOFF

Last ruling applied: R-1 (IFACE-1 wording; the file was empty at the first reads and gained R-1 before the report).
OWED: none
