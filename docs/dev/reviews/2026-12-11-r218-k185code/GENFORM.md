# GENFORM findings — r218 k185code

## Findings

### SIBLING CLASSIFICATION (summary of the list above)
Emitted is_dead tests: 4 printf sites; all 4 LEAVE (break/return/f->dead); the 5th (K185's) is removed. view_live (7 emitted uses): GUARDED. Seed-init table reads: unguarded-but-proved by dfa_entry_can_be_dead / dfa_seeded_entry_can_be_dead / entry_dead (entry test is emitted iff the predicate says a dead cell is reachable; absent f->dead => pcrec_ctx_fail, so the fix's premise "a form that can be entered dead left through f->dead" is a mechanism that exists on this path and is fail-loud). Grep counts: is_dead|PREMUL_DEAD|view_live = 29 lines in src/gen+memfn/src (all emit_dfa.c); memfn/src emits none.

### GENFORM-1 (SUSPECTED, design/maintenance, low) mid-walk reseed reads a seed table with no dead test
emit_dfa.c:7996 pf_moved_reseed_of and pf_emit_ofs_reseed (8663-8786, K182's landing) write `state = seed_state[class[subject[pos-1]]]` INSIDE the loop, after the entry-dead test, with no is_dead test after the write. It is the one state-from-table write in the walk that is neither tested nor covered by an entry predicate. Today it is probably unreachable-as-dead: PF/hat rows exist only on the forward search machine (dfa_form_derive), whose unanchored start is live in every seed cell I looked at (probes: (?<=ab)c+, (?<=\d)x+y, (?<=a)b+c|(?<=b)c+d, (?m)^abc+d: forward seed cells all live; the -1 cells sit in the anchored/lmverify seed tables, whose entry is guarded: `if (rx_lmverify_is_dead(...)) break;`, `... return -1;`). NOT proved: no source-side predicate ties pf reseed to "forward seed has no dead cell"; dfa_seed_has_dead is asked only for the initializer. Confirm by: grep every machine kind that can take a PF row for a dead seed cell (assert in emitter), or construct a forward-machine pattern with a dead start-index cell plus an ofs/hat prefilter and read gcc -O2 output. Same defect class as K185/K176 (a state from a table reaches an accept read untested); would show as -Warray-bounds or a runtime OOB read, not found here.

### GENFORM-2 (CONFIRMED-NEGATIVE) OUTPUT sweep: no other -Werror failure
See PROBED-AND-HELD. Zero red artifacts of any warning class in 184 distinct artifacts x 2 levels.

### SIBLING OF A FAMILY
Yes, third member. K176 (FIXED 2026-12-04, known_issues.md:128): a walk entered on a state its loop cannot read (dead sentinel at entry; fix = DfaDir.dead_entry, emitted only where dfa_entry_can_be_dead). K185 is the same dead-sentinel rule seen by the COMPILER rather than at runtime: the entry was proved by predicates but the emitted text carried a fall-through dead test that gcc -O2 value ranges followed. The earlier PREMUL_DEAD comment (emit_dfa.c:4623, "a far wilder read for the same latent defect") is the first. Family shape: "a proof the emitter holds (predicate) that the emitted text does not repeat in a form the consumer's compiler can check". The standing opposite pole is dfa_premul's refusal of dead seed cells (4644): fix by construction, not by test.

### GENERAL FORM + UNLOCKS
K185's fix is the right form for ITS site (deletes the one dead test whose true arm fell through; relies on the existing f->dead statement and the fail-loud gate at 14944). It does not make the class impossible: the invariant "every emitted dead test leaves" is a convention held by 4 sites, and the mid-walk reseed (GENFORM-1) is a table write the convention does not name. General mechanism: one emitter helper `emit_state_write(c, f, expr)` through which every write of `statev` from a table (seed init, reseed, twin, view_take) passes, taking from the form whether the table can hold a dead cell (one predicate per table, the same one that gates dead_entry) and emitting the leave statement exactly then; plus a test that every `statev =` write in emit_dfa.c goes through it (grep ratchet). TRIGGER: the first of (a) a second mid-walk seed/table write found dead-capable (GENFORM-1 confirmed), (b) U3 step 4 flipping product arms to default (K185 text names it the gate), (c) a fourth -O2-only dead-sentinel report. Until then the opt_werror sweep (now in make test-codegen but witnesses only 3 patterns) is the instrument; its population sweep is not in a gate, so a new shape appears only on a manual full-corpus run.


## PROBED-AND-HELD
- OUTPUT sweep, SUBJECT build/pcrec-harness, tests/codegen/opt_werror_sweep.py, arms byte,utf8,product-byte,product-utf8, levels -O2,-O3, -Wall -Wextra -Werror -std=gnu11: --every 400 = 16 patterns/64 artifacts; --every 200 = 31 patterns/120 artifacts (1 refused per arm, by the compiler, uncounted as red). 0 failures in every arm at both levels, any warning class. Total 184 distinct artifacts, 368 gcc compiles. Sample is every 200th of ~6.2k distinct patterns: it does not reach the rare table-engine shapes, so absence is bounded by that sample.
- Hand probes (-O2, default and product, byte): 5 patterns goto engine + 4 --engine=dfa + 4 more table-form patterns: all clean; the 3 K185 witnesses' forward seed cells are live; the -1 seed cells are in guarded walks (lmverify, anchored).
- All 4 emitted is_dead tests leave; view_live guards view_take; twin write guarded.

## End
CRITIC COMPLETE
## SIBLING LIST (re-derived by grep, written before classification of results)
Grep: `grep -rn 'is_dead|PREMUL_DEAD|view_live' src/gen memfn/src` = 29 lines (grep1.txt, all in src/gen/emit_dfa.c; memfn/src emits none; other files naming dead: src/opt/scanedge.c, src/ir/dfa.c, src/facts/startanch.c, src/core/internal.h = comments/IR facts, no emitted state read). Emitted `is_dead` call sites (printf): 4 (+ definitions at 6611/6664):
 1. emit_dfa.c:7396 emit_resolve_switch `if (is_dead) break;` after `state = twin[state]` -- LEAVES.
 2. :14948 entry dead test, true arm = f->dead ("break;"/"return -1;" etc., emit_reverse_block dead_skip required, nonNULL else pcrec_ctx_fail) -- LEAVES (gated by dfa_entry_can_be_dead / dfa_seeded_entry_can_be_dead / f->entry_dead; refuses to emit w/o statement).
 3. :15033 no-edge loop tail `if (is_dead) break;` -- LEAVES.
 4. :15064 edge loop `is_stop` then `is_dead` break -- LEAVES.
 5. (removed by K185) :14981 `is_stop && !is_dead` goto edge -- was the only fall-through dead test.
view_live (6625/6671, used 6773-6821): guards `view_take` (reads a view cell only if live) -- GUARDED (live test is on the TABLE cell, true arm takes; false arm keeps the live state; not a state dead test).
Table-state reads (state taken from a table without a dead test at the read):
 A. seed init (seed_init_line, 6924/6978/7233; constant/seeded/primed) -- unguarded-but-proved by entry predicates (f->dead statement) when cell can be dead; premul additionally refuses seed_has_dead (4644).
 B. step read `s = tr[s*ncls..]` -- guarded by loop-tail is_dead (items 3/4).
 C. view_take -- guarded by view_live (above).
 D. twin switch (7390/7393) -- guarded by item 1.
 E. pf_moved_reseed_of (7996) / pf_emit_ofs_land -> pf_emit_ofs_reseed (8724+): MID-WALK reseed writes `state = seed_state[class[subject[pos-1]]]` after the entry guard; NO dead test follows it. Classification: unguarded; proof depends on whether a seed cell can be dead on a machine with a hat/ofs prefilter (see finding GENFORM-1 below).
 F. entry_set callers 15761/15824 (revend): entry_dead = sn<0||snl<0; rev->dead="break;" -- guarded.
 G. 17027-17289 computed-goto engine seed tables (void* labels): not dead-sentinel states -- N/A.
