# CHECKS: critic findings, round earlyref

## Findings

### CHECKS-1 CONFIRMED (maintenance; effort small; blast radius: one mech row) S4785 is DETECTED on paper only: every corpus shape tried is unmoved by it
`S4785_save_list_shared_across_cycles.sh` plants `if (prev != i && v->rgn_w[prev])` at src/gen/emit_vm.c:8185. It can only bite when two LINKED (recursive) targets that are not in one cycle are adjacent in the callees-first order.
- `diff subject plant:S4785 '^(a(?1)?b)(?R)?$'` -> IDENTICAL (d27/sr_root).
- `diff subject plant:S4785 '^(?:(x(?1)?(?2)y)((?3)m)(t(?3)?u)){0}(?1)$'` -> IDENTICAL (bothlinkage.rxt; the one corpus pattern with two self-recursive helpers; target 2 is spliced, sits between them in the order and has `rgn_w == NULL`).
- CONTROL, not in the corpus: `^(a(?1)?b)(c(?2)?d)(?1)(?2)\1\2$` -> 54 diff lines, so the plant is live.
A read of all `pattern` lines of tests/recursion (+ d27) with two or more distinct call targets finds no other pattern with two linked targets outside one cycle (of the three >220-byte e-mail patterns, two were compiled and emit no linked region; the third is plain non-recursive); run_recursion_diff.sh section 3 has none (all single target). So I expect the matrix to score it UNDETECTED (not run: a mech run is outside my kit), against its SAB_EXPECT=DETECTED. Fix: add `^(a(?1)?b)(c(?2)?d)(?1)(?2)\1\2$` (with captures) to slotfamilies.rxt/bothlinkage.rxt, oracle-checked.

### CHECKS-2 CONFIRMED (maintenance; effort small; one mech row's header, and a class nobody checks) S4784 is caught, but not for the class its header names
Header: "a save set misses what a callee's callee writes, so the caller reads a clobbered capture". The plant (`h < 1`, emit_vm.c vm_reach) drops the groups of EVERY callee, direct ones too, and across separate cycles the answers do not move:
- `^(?:(a(?1)?b)((?1)c)){0}(?2){1,3}$`: plant live (RX_NSLOTS 26 -> 17, 9121 -> 7863 program bytes).
- `^(?:(x(?1)?(?2)y)((?3)m)(t(?3)?u)){0}(?1)$`: ans 33,958 cells, 28 hits, 0 diffs (maxlen 78).
- `^(?:(a(?2)?(b))((c)(?1)?(d))){0}(x)(?1)(?3)?(y)`: 30,722 cells, 118 hits, 0 diffs (maxlen 56).
Reason (by reading): each inner call restores its own writes on return, so what a callee's callee wrote is already back. Diffs appear only with a cycle of two or more targets, because `vm_build_region_saves` hands one list to the whole cycle and the planted list holds one member's groups: `^(a(b)(?3)?)(?1)(c(?1)?(d))\2\4(?3)\1` (clean subject 0 diffs, 336 hits), `(?(DEFINE)(?<g>a|(?&h))(?<h>(?&g)))x(?&g)*?y --engine=vm` (k69.rxt:82, `xaay` g1 wrong, and that cell has `g` lines, so the row should go red there). Note mrl.rxt:44 also breaks under the plant (g1 [0,2) vs unset) but its cells carry no `g` lines and stay green.
Consequence: the acyclic half of the closure is seen by NO check; a change to it moves emitted bytes and slots of accepted patterns silently. Fix: correct the header; pin RX_NSLOTS on one bothlinkage pattern; add `g` lines to mrl.rxt:44.

### CHECKS-3 CONFIRMED by measurement, no check (size/speed; effort small) the alternation and cpset memory fixes have no regression check
The K154 witness (m4, alt_past) is now refused on its text before parsing, so it no longer reaches altnf.c or cpset.c. Those changes matter for patterns that ARE compiled: 70,657-way literal alternation (483,488 bytes, accepted, library entry): base 348.2 MB peak, subject 113.3 MB. No test bounds it: spine/alt_lit@70657 is uncapped at 3 GB RSS, its capped runs may answer "out of memory", m5 (`a*b`) has no alternation, and no sabotage row plants altnf.c's per-pass map or cpset's first size. Only the Ast size is pinned (`_Static_assert`, internal.h:2640). Fix: a compile-under-cap arm, alt_lit 70657 under 192 MiB; plant: call `anf_heads_init(r->cx, t, n)` in place of `anf_heads_clear(t)` in `anf_merge_pass`.

### CHECKS-4 SUSPECTED (speed; effort small) the removed targets-squared tables (K164 addendum) could return unseen
By arithmetic: the old `reach` + `site` tables cost 5 bytes per target pair, 5 MB at the memory arm's 1,000 calls (measured 5-6 MB there, cap 24 MiB): green. Growth calls_past@4000 / calls_ring_past@2000 would hold 80 / 20 MB against a 3 GB RSS bound and 300 s CPU, and a capped refusal cell accepts "out of memory". The --doubling report is never a red and its call axis is the refusing vlb2/manylbrev.G. No row plants it. known_issues.md states the cubic terms are gone; nothing holds that. Confirm: rebuild the two tables, run test-stackdepth and the growth cells. Fix: a ring of 8,000 under a data cap (the size the addendum quotes).

### CHECKS-5 CONFIRMED (maintenance; effort small) section 3c checks acceptance and K, never identity after an early stop
run_size_term.sh 3c asserts K=1 on EARLY_OK and the refusal text on EARLY_NO. The spec sentence it guards is "the shipped artifact never depends on (b)", and compile_driver's comment gives the reason for the re-run as stamps quoting a replaced attempt's figures (`_VM_PREFILTER_WHY`) and the size term choosing on measured sizes. Neither is asserted. Shown: S4781 on EARLY_OK ships a file equal to the clean one except the include line, so that cell cannot see the re-run; only EARLY_NO's acceptance flip detects S4781 (rc 0 planted, rc 1 clean). No witness anywhere has an artifact whose BYTES change without the re-run, and --emit-ir / --emit-facts are not run on any early-stopped accepted pattern (by reading, the facts hook and the listing come after the COMPILE_AGAIN return, so they fire once).

### CHECKS-6 SUSPECTED (answer class: acceptance; effort small) decision points with no row, most important first
Plant texts against src/core/compile.c unless named:
1. `fit_islands_applies`, early arm: `if (s->cx->size_floor_refused) return false;`. An early-stopped island attempt whose chain fits would be newly refused. S1894 plants only the line after it. The island suites compare island vs chain near the cap (1,000 words: 524,805 code bytes), under the 3x stop, so I expect no red; I found no witness that reaches the arm.
2. The stop's own margin: `size_stop_bound(...)` replaced by the plain cap in `if (early) cx.size_floor_bound = ...`. No row; whether an existing suite sees it is unknown (lowstress is that build, and the coordinator found acceptance equal).
3. `refuse_long_text` boundary: `cx->patlen > code` to `cx->patlen > code / 2`. Protected: alt_lit@70657 is an accepted 483,488-byte text. But a tighter error, down to about 97% of the limit, is unseen, and early_case matches the text refusal and the program refusal with one string, so m5 could pass by the wrong one.
4. `refuse_long_text`, total arm (`cx->patlen > tot`): delete it. The spec promises it; no test names `emitted C source` for a long text.
5. `vm_code_floor_of` (src/gen/vm_stmt.c): `size_t less = 0;`. The bound stops being a lower bound; no check compares the floor with the finished measure. Best general check: a test-build assertion `floor <= emit_code` after every complete attempt.
6. `cg_contrib_cmp` (src/opt/callgraph.c): reverse the tie. No test names PCREC_MAX_SPLICE_TOTAL outside the limits list, so the drop order is unwitnessed.

### CHECKS-7 CONFIRMED (doc; effort small) two re-anchored rows go red by another route than their headers say
- S175 (`^(a(?1)?b)$`, default and --engine=vm): the planted compiler dies with rc 139 (SIGSEGV). The header says the splice-depth guard turns this into a named internal error and that the row proves the guard is load-bearing. Some walk overflows before either guard (nfa.c:1004, emit_vm.c:3492). Whether base did the same is not known: no base plant.
- S148: the header's linked witness `^(a(?1)?\Kb)$` gives 0 diffs in 4,728 cells (the outer `\K` fires last). kreset.rxt's only recursive pattern is that one, so the row is red only through the splice count check (`reserved 3 save slots and needs 4`), not through a wrong `\K`. By reading, base had the same count check. The plant IS answer-visible on `^(a\K(?1)?b)$` (`aaabbb`: libpcre2 [3,6), planted [1,6)): add it to kreset.rxt.

### CHECKS-8 CONFIRMED (maintenance; effort trivial) stale growth cost entry
tests/ci/cloud_units_plan.py:209 still weighs `memory/calls_big@1000` and `@320`, cells this change removed; their successors calls_past@320/@1000/@4000 carry a 7.4 s mean estimate.

## PROBED-AND-HELD

50 of 50 compiles used; longest subject 122 bytes.
- Anchors: every sabotage row's BEFORE text (up to three sites) occurs its declared count of times in both trees; none lost.
- S4780, S4782: EARLY_OK refused under the plant, ships K=1 clean. S4781: EARLY_NO ships under the plant, refused clean. EARLY_OK's K=8 attempt does stop early (1,500,013-byte bound on EARLY_NO at --unroll=8 likewise).
- S4783: `^(a(?1)?b)$` refused by the region's own check. S177: `^(a)(?1)$` refused, save block overflow.
- S149: linked `^(a(?1)?b)\1$` still gives wrong answers (5 of 5 hits), so the row kept its class; it now ALSO refuses spliced calls by the count check (`(a)(?1)\1`), because one function serves both.
- S4777, S4778, S4779, S4786 not run (their witnesses need the memory arm); by the quoted figures the caps sit well between clean and planted use.
- S150, S151, S153 (expected UNDETECTED) and S152, S3705, S1649, S1659, S1665, S1672: read, same site as before; not run.
- limits_check.sh: two names added to the exempt list, reasons true. gen_corpus.py / inlookaround.rxt: comment text only.
- run_resource_tests.sh lb arm: limits raised to 4,000,000; it still checks the refusal text and offset under the same CPU budget. Not weakened.
- lit_past, ncgrp_past, cap_past at raise 1: they keep their named count limit; the shipped-cap refusal of long text is covered by alt_past and star_rep_past.
- EARLY_NO peaks at 1,031 MB in base and subject alike: the re-run is as costly as before, no regression.


## End
CRITIC COMPLETE
