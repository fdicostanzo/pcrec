# general critic, r435 k285b-code

## Findings

### GENERAL-1 CONFIRMED (refusal, shipped limits): a refusal where --unroll=1 and --unroll=2 compile: the ladder's record is kept across `drop-end-mark`
Input: `'(a){5,}((a)|ab){4}[ab][ab][^a]{4,20}'*72+'$'` (general/p286), `--features all -fprefilter`, and the same with `-fprefilter -fno-prefilter-collapse`.
Command: `run.sh bin/subject OUT.c general/p286 -fprefilter -fno-prefilter-collapse [--unroll=K]`.
Observed: subject `pattern too large: 553731 bytes of emitted code ... lower a count, or raise --max-emit-code-bytes and --max-emit-bytes`; no factor named.
With `--unroll=1` and `--unroll=2`: rc 0 (a hybrid, one note, `drop-end-mark`); K=4 and 8 refused. Declared capacity is the same at K=1, 2, 8
(frame_capacity 361, subject_ceiling 0, at raised limits), so ruling 2 (limits.md 8a paragraph 5) does not excuse it. Expected: K=2 ships.
With `-fprefilter` alone the refusal reads `pattern too complex for the DFA engine (>32000 states; try --engine=vm)`; see GENERAL-2.
Rows: drop-end-mark, unroll-rescue late, [ladder, FINAL K=8, remeasure], drop-end-mark (restart=0), refuse.
Cells: st_k/st_ok/st_code/st_total, st_final_k and st_phase were all measured WITH the end-mark machines; the row keeps them (compile.c:3940-3956), and no
later row restarts because the only ones left (collapse, drop-prefilter) are denied. K286's class, but K286 records only a lost prefilter; this is a false REFUSAL.
Base gives the internal error on both inputs, so it is no accepted-to-refused move.
Fix, built (general/fix.c, one word): `drop-end-mark`'s `sets.restart` true (compile.c:1954). All three option sets then ship a hybrid at K=2, "cap-rescue";
the default options too, which is K286's own witness. COMPILE_MAX_ATTEMPTS' hand formula (:1116) and limits.md 8.4's count of 79 must grow with it (fit_tables_selfcheck holds the two).
Severity: refusal. Effort: small. Blast: artifacts past the size limits that carry the `tagged` end mark.

### GENERAL-2 CONFIRMED (doc/diagnostic, low): that `-fprefilter` refusal's advice is false
Same input, `-fprefilter`: `... (>32000 states; try --engine=vm)`; adding `--engine=vm` gives the same refusal. The compile's own first refusal was a SIZE one
with true advice; the late ladder saves it (late_ref, late_err) but only a PROBE uses it, and the FINAL phase answers with the overflow of the collapsed prefilter.
GENERAL-1's fix removes this witness, not the shape. Wording is D26 tier 3; noted only because an option is named that does not help.

### GENERAL-3 CONFIRMED (refusal, shipped compiler; older than the change): what the FIRST RUN measured is lost when the one-pass run ends
Cell: st_k/st_ok/st_code/st_total (and the rescue they chose) are locals of one compile_driver call; `one_pass_over` ends the run and compile_fitted starts another
(compile.c:4889-4891, :3892-3893, compile_fitted :5209 on). The second run's text is about 1.2 to 1.5 KB of code larger at every K.
Repro, bin/subject: P = `'(?:^|x)' + '(?:[a-f]+(z)){8}(a|bb)'*200 + '(x)$'`, `--features all --max-emit-bytes=9000000 --max-emit-code-bytes=675718`:
 - `-fprefilter -fno-prefilter-collapse`: rc 1, `at least 2027162 bytes ... lower a count, or raise --max-emit-code-bytes and --max-emit-bytes`; adding `--unroll=1`: rc 0.
 - `--size-cap=refuse`: the same refusal, no factor named; adding `--unroll=1`: rc 0.
 - default options: ships at 669028 bytes of code WITHOUT the prefilter; `--unroll=1` keeps it (K286's effect by another cause).
 The same three results at `--max-emit-code-bytes=675118`, and with unit `(?:(?:(a)|b){3}c){4}(a|bb)` x200 at 751310 and 751910. Base: the same rc on all.
Small witness (code limit 40000, source 60000, threshold 12000): `(?:^|x)(?:[a-f]+(z)){8}(alpha|beta|gamma|delta|eps|zeta|eta|theta)(a|bb)(x)$ --size-cap=refuse`.
 Run 1 measured K=2 39836 and K=1 38519 (both fit); run 2 41334 and 40017; the refusal names no factor although this compile saw two that fit (limits.md 8.4 paragraph 4).
Ruled in part: compile_fitted's comment says "Where today's compile is refused the refusal stands". The missing advice is not covered by that.
Fix shape (not built): keep the factor run 1 saw fit (size_ladder_advice's answer, or the rescue K) in CompileRun beside `row_waits`, and name it in the final refusal;
whether to SHIP it is a ruling. Severity: refusal/diagnostic. Effort: small for the advice. Window: patterns within ~1.5 KB of code of a limit.

### GENERAL-4 CONFIRMED by reading (doc, low): the RowState comment claims more than is true
"every cell a row of `fit_rungs[]` writes for the attempts after it, and nothing else" (compile.c:2100). Two rows write cells outside it:
 `decline-split` writes `split_denied` (:2295, :3757, :4781), and every restarting row writes defo.unroll_k, st_phase, st_idx, st_final_k, st_rescue, st_capexcl,
 st_past_nodes and the st_* arrays (:3941-3955). "a cell that stands elsewhere is out of its reach" is true of `fit_row_write`'s own locals view only: `cx` lends it
 find_union, meas_union, says and dfa_memo by pointer. Neither leaks today (census). Fix: say which cells are deliberately outside, and why each is right.

### GENERAL-5 CONFIRMED (diagnostic, low; older than the change): the K=1 probe runs without the fallback rows
Under `-fno-size-term`, `--unroll=N` or `--size-cap=refuse` the probe is one attempt at the restored rows (compile.c:3696, :3768), while an explicit `--unroll=1` also gets
the rows. Low-limit build, `-fno-size-term`: `.*(foo|bar|bazz|quux)(?:(?:(a)|b){3}c){4}\b` x2 + `(?=foobar)`: refused, no factor named; `--unroll=1` compiles. 10 such in 3,400
random inputs of f1 and f3, all under `-fno-size-term` or `--unroll=2`. limits.md 8.4 paragraph 4 says "one more attempt", so this is as specified; NOTE.

## PROBED-AND-HELD

### Census (borrow.51db9423/src/core/compile.c). "late" = the late ladder's restore; "R" = a restarting row; "NR" = a non-restarting row
| cell | writer | reader | late | R | NR | declined split | COMP_FORCED | next run / part |
|---|---|---|---|---|---|---|---|---|
| RowState (17 cells) | driver init, fit_row_write, COMP_FORCED (:4931), late restore | attempt seeding, fit_walk, notes, pf->degraded | restored whole | right | right | untouched, right | only comp_state; no fired bit, see below | cleared per run; a part has its own CompileRun |
| defo.flags | each attempt, from rs->flags | all | right | right | right | right | right | per run |
| defo.unroll_k | ladder, probe, FINAL, R | all | rewritten by phase | user's again | keeps the chosen K: GENERAL-1 | default phase, right | not in a ladder | per run |
| defo (rest) | before the loop | all | constant | | | | | per run |
| st_phase, st_idx | arrivals, R, late | driver | set | reset | kept (FINAL stays FINAL) | kept | kept | per run |
| st_final_k, st_rescue, st_capexcl | size_term_choose, R | FINAL, UNROLL_K_WHY | rewritten before FINAL | reset | KEPT, chosen under other rows: GENERAL-1/K286 | - | - | per run |
| st_k/ok/code/total/nodes/whylen [0] | complete DEFAULT, late, stop | choose, check, advice, unroll_could_fit | restored from LateLadder | zeroed | in DEFAULT rewritten by the next attempt; in FINAL they describe the artifact WITH the dropped part | rewritten | - | LOST: GENERAL-3 |
| the same [1..5] | ladder | same | overwritten | zeroed | in FINAL as [0]: GENERAL-1 | - | - | LOST: GENERAL-3 |
| st_fc, st_sc | ladder entry, complete | capacity floor | [0] restored | NOT cleared; rewritten at the next ladder entry before any read | kept, right (a dropped machine moves no capacity) | right | - | per run |
| st_fired | ladder attempt | the check | rewritten by the first rung | stale until the next rung, not read before | compared, so the check is not asked | - | - | per run |
| st_past_nodes | trial catch, R, late | size_same_nodes_can_help | false | false | kept: may only offer a row more | - | - | per run |
| late.* , late_on, late_ref, late_err, late_own | once per run | late, PROBE | - | late_on kept on purpose | kept | - | - | per run |
| raise_any | every byte arrival, advice | final text, RunEnd | kept, true (an attempt over byte limits alone) | kept | kept | not noted (the split leaves first) | - | per run |
| err | failing attempt | caller | cleared | cleared | cleared | cleared in the recovery path; the :4779 path has no message to clear | - | `first` |
| split_denied | split_drop | :4463 | kept true, right (no attempt before it is a split again) | kept | kept | set | - | per run |
| dmemo | builds | builds | keyed by content | same | same | same | same | freed per run |
| find_union | job_cleanup | FINDINGS stamp | grows only; see below | same | same | same | same | per run; a part's by facts |
| meas_union | job_cleanup | MEASURES stamp | no kit row consults a set yet, always false | | | | | same |
| cause | cause_say | compound.c walk_part, only where rc != 0 | stays REFUSED if the late ladder then ships; not read at rc 0 | | | | | reset at run start |
| this_run->says | success notes, parts | run_deliver | parts' notes dropped only on a moved pattern (documented, parts_unsay) | same | same | same | same | kept with the artifact |
| this_run->listing | facts hook | run_deliver | written on success only, freed first | | | | | swapped with the held artifact |
| this_run->end, row_waits, lost_match_here, match_here_searches | arrivals, success | compile_fitted | rewritten; row_waits never cleared by design | | | | | row_waits meant to live across runs |
| emit_in (harness, meas, defs) | caller | all | constant | | | | | facts written on success only |

### Attacked and held
- Shape (i), entry 0 under other rows: every VM size refusal but a complete one is `stopped`, which zeroes entry 0; an arrival with no size record cannot enter or arm the
  ladder. No mismatch in any run below.
- Shape (ii), a change with no fired bit: `decline-split` is taken before a ladder; COMP_FORCED needs a DFA compound (A1), which never enters the ladder; no other.
- find_union against the check: an instrumented build (inst.c) over 1,200 inputs: attempts that had not asked byte-rate (`asked=0`) were overflow
  arrivals; every complete attempt had asked, so the stamp's length does not move between the ladder and FINAL. It holds by population, not by construction.
- An untrue UNROLL_K_WHY after `drop-end-mark` on FINAL: at most 3,900 inputs on three limit sets, none shipped that way.
- Splits (`--harness=vm-free-search`, trace build): 1,500 inputs, 1,099 with a split, 462 declined, no internal error. None then reached the late ladder: not covered.
- Harness levers no-compound, first-run-over, one-pass-caret, low limits: 3,400 inputs, no subject internal error; no note printed twice in the first 1,567.
- Base against subject, all sets (f1-f3, h1-h2, o1, sh): 14,250 inputs: 7,952 same refusal, 6,258 same artifact, 34 internal error to refusal, 4 internal error to compile,
  2 artifact moves (sh 55: the prefilter is back; sh 60: `selected` becomes `overflowed-prefilter`). Subject internal errors 0. ACCEPTED BY BASE AND REFUSED BY SUBJECT: 0.
  Of these 150 (sh) are large patterns on the shipped limits, the rest low-limit builds.
- False `try --unroll=K` advice: 0 (the drivers re-ran the advised factor).
- GENERAL-1's fix against the subject, 3,772 end-mark inputs at three low limit sets (runs cut by time): 7 movers, no new refusal; all 7 differ only in quoted figures or
  same-size text (the one diffed, e2 2194, only in VM_PREFILTER_LANG_WHY's byte figure). No suite run on it.

### The two short questions
- Sibling hand-kept retry state: `grep -rnE "(saved|_before|was|prev|keep|held)_?[a-z]* = (cx|job|cx->job)->" src --include=*.c`: possessify.c:2993, compile.c:860 and :928
  (subset_elems), emit_dfa.c:14160 (cx->opt, also a frame row) and :14223 (anchored_ok). Each saves and restores within one function in one attempt; none is a list of retry
  cells. LateLadder's own size cells (:3013) and compile_fitted's held artifact are the only other lists; the second one's gap is GENERAL-3.
- "a cell that stands elsewhere is out of its reach": not true of every writer; GENERAL-4.

## End

(working note, 14:55+: census read done; candidates to attack: find_union/meas_union growth against the re-emission check; COMP_FORCED on a FINAL attempt; says of parts across attempts/runs; FINAL-phase drop-end-mark with no restarting row left.)

CRITIC COMPLETE
