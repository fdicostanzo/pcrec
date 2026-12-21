# CRITIC FIRSTUNIT: looklocate (r268)

## Findings

(Written in one append at the end, not one per finding. `file:line` is the tree T. Compiles used: about 285 pcrec + gcc. "wide" is the kit's experiment binary.)

### FIRSTUNIT-1: RM-2 cannot be answer-identical AND delete the `fwd_reentry` prediction
CONFIRMED. Severity: design. Effort: note text. Blast radius: every `auto`-chosen VM artifact without a prefilter.
RM-2's gate is "the same" (byte identity) and "its rows first reproduce today's answer", but its deletes cell, and "What is deleted", remove the prediction and BACK's `displaces` cell. Today's answer IS the prediction (src/facts/facts.c:285-290 reads only the requested engine and flags). `pc.sh base byte "" '((?<=qz)e)\1'`: engine vm, REQ_RUN none, memchr 101. With `--engine=vm`: REQ_RUN 717a65, memchr 122. Asking the real engine makes the first equal the second: a mover on the note's own 70/74 withheld VM patterns.
Fix: RM-2 keeps the option-read cell as a row; that row, the walk parameter and the `displaces` cell are deleted by the span unit, which declares the VM movers. RM-2's own deletion list is then nearly empty (see FIRSTUNIT-6).

### FIRSTUNIT-2: "the wide one contains the narrow one, so no cost choice is left" is false
CONFIRMED. Severity: speed / design. Effort: the general-form section and RM-2's row semantics. Blast radius: every pattern whose consumed best is not the head.
BACK is `lg ++ head` (src/facts/req.c:1743). The consumed `best` may be any run in the pattern, so the two can be disjoint.
- `(?<=foobarbaz)x.{0,3}quux`: base states `quux` (K 4, scan `q`); wide states `foobarbazx` (K -9, scan `z`). `quux` is lost.
- `(?<=foobar)a{0,3}xyz`: base `xyz` at K 3; wide `foobar` at K -6.
- `(?<=qz)x?a:`: base `a:`; wide `qz`.
- The other direction: `(?<=ab)c.{0,3}wxyz` stays on `wxyz` in both, because `rn_cmp` still chooses.
So a choice by information and rate remains after soundness is settled, and the kit can never pick a byte of the discarded run. All these patterns re-enter before and after.
Fix: withdraw the sentence and "S1's question becomes soundness". State two questions: may this machine use a run at K < 0 (soundness), and which of two disjoint runs is stated (cost). Give the second to the design step with D186's bar.

### FIRSTUNIT-3: RM-1's "both runs" is not enough to reproduce today's answer
CONFIRMED. Severity: design. Effort: S (redefine what is stored). Blast radius: RM-1's record, RM-2's gate.
`rb_top` (req.c:1866) walks BACK then AHEAD, and AHEAD is judged against the RUNNING best (`rb_top_judged`, req.c:1851). Two gaps:
(a) The AHEAD candidate is a third run. `bar(?=baz)` states `barbaz`, neither "best consumed" nor BACK. Whether BACK is taken decides whether AHEAD is: `(?<=foo)\w*[ab](?=bar)` is `[ab]bar` (K unbounded, no handoff) in base, and `foo` (K -3, `handoff`) in wide.
(b) BACK's cell also reads the consumed best BELOW the 16-bit floor and the set's offsets (`rb_top_landmark_free`, req.c:1799). The floor discards the first before the fact is stored (facts.c:315). `(?<=foo)[ab]` states nothing today only because of that unlisted best, so a choice over STATED runs cannot reproduce it. The note says exactly this of F-1 ("sees only STATED runs"), which makes F-1 a mover inside RM-2 unless the row carries the old judgement.
Fix: RM-1 stores TOP's answer twice, BACK admitted and BACK refused, each the full `RbCand`. Then RM-2 is a two-way choice, and F-1 is the span unit's.

### FIRSTUNIT-4: the choice point is squeezed between two stages, and the facts layer has no epoch for it
CONFIRMED (gdb backtraces; reading). Severity: design. Effort: M. Blast radius: src/facts, the start table, compile.c.
No reader is ahead of the forward machine, so the later choice is possible (table under PROBED-AND-HELD). But the note's evidence is a grep of accessor names, and it misses the first reader. `compile_driver` calls `pcrec_dfa_scan_state_written` for the scan-edge pass (compile.c:3544), and `unanch_start` -> `pf_window_of` (emit_dfa.c:7840) reads the run and `run_pin` there. That is before the scan edge, the notempty, anchored, rev-end and landmark-walk machines, and before `machines_final` (compile.c:3581).
Consequences the note does not state:
- "Asked where the machine is known" can mean only the forward machine as built. Guarding on `machines_final`, as `never_matches` does (kset.c:633), would refuse every DFA compile.
- `req_byte`, `req_landmark_maxoff` and `landmark_ctx` are E2 facts, `run_pin` is E3 (sealed before the machine is built); facts.def has no later epoch. If the choice lives in the start table (design item 1's first option), these facts must read src/gen: an upward call, against the note's seam row "none against the layers".
- `pcrec_dfa_primed` is read live, not stored (ir/dfa.c:4586), and rev-end can swap `Job.dfa`. The answer must be stored once at the first ask, or re-proved at emission.
- The choice may read `primed`, never "NEXT selected `handoff-reentry`": NEXT reads FIRST, which reads PRESENCE, which reads the run. That form is a cycle.
Fix: add these four constraints to RM-2's hazards and make the epoch / home question design item 1.

### FIRSTUNIT-5: the binding-check list is short by at least ten sabotage rows
CONFIRMED (anchor_map.txt against the note; each row's file read). Severity: maintenance. Effort: S.
The note lists `[facts-look]`, S3480-S3484, S3675-S3677, S3405, KW-8. Not listed:
- `rb_top`, `rb_top_judged`: S3455 (the plant for the very `displaces` call RM-2 removes), S3713, S3715.
- `rb_top_back`, `rb_top_rg`: S3409, S3673, S3674, S3717, S3716.
- `pcrec_req_walk`: S1907, S3382.
- `pf_handoff_applies`: S1707, S1712. Readers of the run at K < 0: S3412, S4709.
S3480 and S3484 anchor ON the prediction and S3455, S3481-S3483 on the cell, so the unit that deletes those must retire or re-aim them; the note names no retirement. S3480-S3484 are not all in "the moved lines" of RM-1: S3480 and S3484 are in facts.c.
Listing readers beyond `[facts-look]`: tests/lookaround/d27_l1/check_listing.py (run on d27_l1 and d27_l3), tests/lookaround/d27_l2/l2_check.py, tests/codegen/reqcube_check.py, run_prechecks.sh [5.12a].
Fix: replace the list with the command that produces it, and name the rows the feature retires.

### FIRSTUNIT-6: RM-1 and RM-2 should not land before the count that may cancel their feature
CONFIRMED by the note's own text. Severity: maintenance. Effort: none.
RM-1 deletes "nothing alone" and nothing reads its second run; architecture.md asks another reason for an empty deletion list, and a register row for a remodel not needed yet (rule 4; D77). Design item 3 says the span unit stops if few withheld patterns are primed, yet question 5's order puts RM-1 and RM-2 first and does not mention that count.
Fix: order = census, then RM-1 + RM-2 as one unit or two adjacent ones, then the span unit. If the census says stop, both become one register row whose trigger is req.c's own (req.c:1812, a primed bench cell that loses for want of the BACK run).

### FIRSTUNIT-7: the withheld census (142 / 144 DFA) also counts lookahead movers
CONFIRMED that the method over-counts; the size over the corpus was NOT measured. Severity: doc. Effort: S.
withheld_census.py stands in for "wide" with `-fno-req-handoff`, which also empties the right guard (`rb_top_rg`, req.c:1723). `(?<=f)a*x(?=yzw)`: base `xyzw`, `-fno-req-handoff` none, so it is counted as withheld; the wide binary leaves it at `xyzw`. Same for `(?<=x)\w+ab(?=cd)`.
Fix: re-count with the wide binary, or exclude patterns with a lookahead. Do it in the same run as the primed count.

### FIRSTUNIT-8: "a primed machine re-enters soundly" needs its second half in finding 2
NOTE, CONFIRMED. Severity: doc. Effort: one sentence.
Primed alone is not enough: the RESEED decline (`DFACT_S0_STALE`, ir/dfa.c:4487) refuses the restart where `s0_fresh` is unproved or over budget. Question 3 says so; finding 2 does not. For the choice, though, `primed` is the right test: a stale machine is refused at EITHER sign of K, so the wide run costs it no re-entry (`(?<=zq)(?<!bzq)X(?:bzqX)*c`: NEXT `byte-class` in base at K 0 and in wide at K -2).
Also, S3405's named "counterexample" `(?<=foobar)\d*x` is primed by default now and re-enters correctly in wide; the row reaches its site only under `-fno-long-lookaround-dfa`, with `(?<=xyz)a+xyz`.


## PROBED-AND-HELD

- **Answers at K < 0.** 75 patterns (16 chosen, including the three RESEED witnesses, `(?<=foobar)\d*x` and `(?<=foobarbaz)x.{0,3}quux`; 59 generated), byte mode, wide binary. The 74 that state a K < 0 run were run against libpcre2 on 1,500 random subjects each: `_search` at EVERY start offset, a manual find-all, and `rx_next`. 111,000 subjects, 0 differences. 57 of the 74 differ in stamps from base; 56 of those 57 take the `handoff` re-entry. Limits: utf8 not run; only 3 of the 74 are primed with the restart declined (NEXT `byte-class`).
- **Finding 1, "one rule".** Held for the withholding: every base/wide difference above comes from `rb_top_back_displaces`, F-1 included (it acts through `rb_top_judged` inside the same call). The rule decides whether BACK MAY displace; `rn_cmp` still decides whether it does (FIRSTUNIT-2).
- **Unprimed machines.** One-byte lookbehind `(?<=x)qzjv[a-z]*\d`: base NEXT `handoff`, wide `memchr-bounded`. So "keep today's run" for unprimed machines is right.
- **VM hybrid.** Its prefilter is built from the erased NFA (compile.c:3345) and asserted never primed (`dfa_form_derive`).
- **Engine selection.** No file in src/opt calls a run accessor; the scan-edge pass gets its answer from compile.c.
- **Retries.** The facts record lives in `Job`, one per attempt, so a retry re-derives the run without new code.

Readers of the run and its derived facts, by stage (DFA and hybrid route unless said):

| stage | reader | reads | forward machine exists |
|---|---|---|---|
| scan-edge question, compile.c:3544 (FIRST) | `pf_window_of`, then NEXT / FIRST / PRESENCE rows | run, `run_pin`, `req_byte`, `req_landmark_maxoff`, kit presence ask | yes, before the passes |
| landmark-walk admission, compile.c:596 | NEXT's counterfactual selection | the same | yes |
| compound walk, compile.c, before emission | BOUND / LOCATE selections | possibly PRESENCE; not traced | yes |
| emission | `req_site_define`, `req_pres_spans`, handoff text, stamps | all, with `landmark_ctx` | yes |
| VM with no prefilter: `pcrec_emit_prologue` (FIRST there, gdb) | PRESENCE's `none` row | `req_byte`, run | none is ever built |
| size-cap ladder, after emission | `drop-handoff` reads `Job.req_handoff_vm` | a record of the choice | yes |
| `--emit-facts`, after emission | `pcrec_facts_force_all` | all | yes |
| `--emit-ir` | the VM compile's path | as the VM row | as that route |


## End

CRITIC COMPLETE
