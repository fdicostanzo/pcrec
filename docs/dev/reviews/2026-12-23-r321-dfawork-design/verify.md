# verify (coordinator, inline, 2026-12-23 19:00-19:03)

Every line below was re-run or re-read by the coordinator; trees as in COMMON.

- SOUND-1 / GEN-3 HOLDS. ans.py, tree,wide: `[^é\x00-\x7f]|é\d` on `éé1` wide (0,5), tree and libpcre2 (2,5), also `--engine=dfa`; `[^é\x00-\x7f]|é\d\d\d` on `é12é123` (0,9) against (4,9); `[éα]x|[èβ]` on `éè` (0,4) against (2,4). kset.c `land_char_from` steps to `.t1`. With that line taught (the general critic's tree) the same cases: 0 differences, 0 artifacts moved. `é\d\d\d` ALONE is right on wide: the soundness text's second example means the two-branch pattern.
- Coordinator's own mix, 60 random UTF-8 patterns x 40 subjects: 0 wrong of 2,400 (945 matches) on both prototypes, 1 artifact moved on wide. The error needs two branches sharing a lead byte and a specific subject, so a random mix does not reach it reliably.
- SOUND-2 HOLDS by reading: `pcrec_arena_free(&cx->arena)` ends job_cleanup; `Ctx cx` is per attempt; `cx.dfa_memo = &dmemo` outlives it. No wrong artifact was produced: the prototype mallocs.
- SOUND-4 HOLDS, stronger than filed: a real class (5 lead bytes, 5 second-level sets each, rotated) writes 25 successors where `nfa->n` is 14 (print added to a copy of wide).
- SOUND-5 HOLDS: 24,223 to 24,006 bytes under `-fno-altcls-merge`.
- SOUND-6 HOLDS by reading (near_table, the end-mark copy re-aims t1/t2 only).
- LIMIT-2 HOLDS: `(?:\p{L}?[0-9]?){200}x` 0.81 to 42.00 G, same engine and prefilter; `(?:\p{L}?[0-9]?[a-f]?){280}x` 0.82 to 70.51 G with the whole design. Coordinator's own, found before the critics: `[^a]{8000}` 0.14 to 10.33 G; `[^a]{12000}b` 0.15 to 11.09 G; `.{0,9000}z` 0.13 to 6.02 G; `\p{L}{200}` 0.68 to 4.35 G.
- LIMIT-3 HOLDS: y4.pat hybrid prefilter (50.0 G) becomes none (61.0 G, 3 attempts). `memset(&cx, 0, sizeof(cx))` per attempt: the element count is per attempt.
- LIMIT-4 HOLDS: the 52-character form, DFA at 68.10 G and 1,797 M units; wlim: VM, no prefilter, 56.79 G; `--engine=dfa` refused after 56.75 G. The two dearer kept forms (2,155 M and 2,539 M units) were not re-run.
- LIMIT-5 HOLDS at 60 classes: 5.81 to 11.41 G, NFA 0.12 to 7.49 G. The 100 and 300 class rows were not re-run.
- LIMIT-6 HOLDS: `\p{L}{30}[0-9]` loses the prefilter. Own 100,000-byte texts, whole process: letters only, no match, 1.82 against 107.3 M instructions (59 times). On the coordinator's other text both matched early, so the 11-times row is the critic's.
- LIMIT-7 HOLDS with DW=20000000: refused on the third attempt at 20.0 M units.
- LIMIT-8 HOLDS on the first row (13.40 G, 56.8 M units, 236 a unit).
- LIMIT-9 HOLDS: VM at 27.70 G, DFA at 37.56 G with 48 M elements.
- GEN-1 HOLDS: D129 item 4 drops S5; cls_tree_design.md section 3.2 is the same automaton (299 / 453 states).
- GEN-2 HOLDS on the 42-character row (1.28 / 1.89 G). The 86-character row and the 70-pattern row were not re-run.
- GEN-4 HOLDS on W42`&~.*xx.*`: refused at 3.17 G as proposed, DFA at 7.22 G with the product taught.
- GEN-7 HOLDS: 7.26 to 20.91 G, refused both times.
- GEN-8 HOLDS: lib/pcrec.h `max_auto_dfa_elems`; 13 files in src, cli, lib and 18 in tests.
- GEN-5 not verified (SUSPECTED by its author). GEN-6, GEN-9, GEN-10, LIMIT-1: read only.

VERIFY COMPLETE
