# house: findings, round tagt1 r416

## Read and run
- COMMON, brief; design BASE (all), D247, branch design notes (diff, [T1] sentences); mark_finish.{c,h}, mark_regs.{c,h}, src_old_files.diff (all); finish_check/pops/replay (parts); guide coding/style/architecture (parts + headings); plan_freeze greps; entry ENG-TDFA.
- Run: 28 listings (the 28 of big28), 1 listing for the early stop, 2 libpcre2 matches, a population count.

## Findings

### HOUSE-1 two readers of a finish's step operations stop at `ncls` and miss the last-newline cell
CONFIRMED by reading (effect SUSPECTED); severity: maintenance (answer if reachable); effort: one line each; blast radius: finish only.
- src/ir/dfa.c:4942 `pcrec_dfa_has_ops`: `for (c = 0; d->st[s].op && c < d->ncls; c++)`. A finish's row has `pcrec_dfa_ncell(d)` cells, the extra one (index `ncls`) being the step over the last newline, which `rebuild` gives a list (`b->op[c]`, c < ncell). Its one gate is src/opt/minimize.c:210: `if (pcrec_dfa_has_ops(d))` builds the op labels. A finish whose only non-empty lists are on the nl cell would be minimized by cell alone, merging states whose nl-step writes differ. The header comment (internal.h) promises "does any step of d run an operation list".
- src/opt/dfamemo.c:215-216 `dfa_copy`: `tr` and the new `op` are duplicated with `src->ncls` cells; `org` and `read` are not copied. The `op` line is dead today (a finish is outside the memo) and would truncate if it were not, so the RF-4 comment "every site that copies or merges states keeps it (... dfamemo.c)" is not true of a finish.
- What would confirm the answer effect: a pattern whose listing has `rstep` lists only on cell == class count. Not searched.
- Fix shape: both use `pcrec_dfa_ncell`; or drop the dfamemo line and have it refuse an op-bearing machine like scanedge does.

### HOUSE-2 design section 8's second witness and "declined: their groups under the default" are not in the suite, and the [T1] notes do not say so
CONFIRMED; severity: design; effort: small; blast radius: tests.
Design section 8: "with the forced VM as a second witness" and "Patterns of section 4 are tested to be DECLINED, and their groups under the default." `grep -n "engine=vm\|forced\|second witness" tests/captures/finish_*.py tests/captures/run_finish.sh` is empty; `finish_check.one()` returns right after a decline (lines 60-63) and compares nothing. The "[T1] The suite" paragraph lists what was added and what is T2's, not these two. Either add them or say they move to T2 (the second needs no finish, so T2 is a natural home).

### HOUSE-3 design section 9 says the other NFA walks "assert they never meet a mark"; two pass it silently
CONFIRMED; severity: design/doc; effort: comment or one invariant; blast radius: none today.
src/facts/kset.c:137 (`wdrain`) and :457 (`width_succ`) handle `N_MARK` as a plain epsilon. Only the closure asserts (dfa.c ~3001) and dfamemo `checker_kind_ok` returns false. The comment "a finish's NFA only, which no fact reads" is the guarantee, unchecked. Say the departure in the [T1] notes, or assert.

### HOUSE-4 the trie "decline" is per branch, not per alternation
CONFIRMED; severity: doc; effort: one sentence.
Design section 5: "the prefix trie declines an alternation in which a branch holds a marked group". Built (nfa.c `ast_bare` comment, `trie_key`): only that branch is left out; runs of eligible branches around it still share prefixes. Sound by the contiguity rule, and no [T1] sentence says the difference.

### HOUSE-5 rows that wait on "[CHECKERS] U5" will read as fired at this landing
SUSPECTED (main's record to set); severity: doc; effort: plan text.
Design section 7: "T1 is the unit [CHECKERS] U5 plus the analysis". plan row [GROUP0-DFA-VARIABLE] has `trigger: [GROUP0] built AND [CHECKERS] U5 landed` and means tags a route can use; T1 is dark and nothing uses it until T2. Also plan line "next U5, tag edges (owner question tag-edges-next)". At landing: say in the U5 entry that T1 is dark, and point the trigger at T2. [ENG-TDFA]'s status line needs the usual update ("T1 in lane tagt1").

### HOUSE-6 header rule [HDR-1]
CONFIRMED; severity: maintenance (nit); effort: trivial.
src/opt/mark_regs.c `charge`, `find_ties`, `find_registers` have no header comment (coding.md section 4.2: every function).

### Design to code (T1 row, rules, loops, minimizer, machine, lowering, sections 2, 4, 9)
- finish NFA with mark nodes: BUILT nfa.c `nfa_marked`, `cap_marked`, `N_MARK`.
- trie's decline: DIFFERENT (HOUSE-4). splice (copy without marks): BUILT nfa.c `cap_marked` splice_depth.
- build-site rows finish-attempt/finish-search by scan choice: BUILT dfamemo.c rows, mark_finish.c `finish_site`.
- origins beside steps, step memo keeps them: BUILT dfa.c `make_state_t`/`org_view`/`step_target`.
- retry's start: BUILT dfa.c `org_starts` family 1, built only where a start can accept (design: "a second start"; same answers).
- slot analysis, FIFO, charged visits, registers, copy carries k, parallel writes with spare: BUILT mark_regs.c `find_ties`, `charge`, `find_registers`, `order_ops`.
- "read the view that holds at E": BUILT `rebuild` read[c] per class / nl / end; value asked by origin: `find_live`/`reading`; unset pairs: `reading`.
- "last step's writes before the read", "late", loops run once at exit: walk rules; only finish_replay.c W_FAST today (T2's code).
- loop rule by bytes, shift excluded: BUILT `loop_of`.
- D247 wider stop: BUILT `find_settled` (readings are (kind, reg, k) ids, so E-k compares equal across states); witnessed: `(x+)-(.*)!;` rstate 2,3 stop early with group 2 ending E-2.
- minimizer: op list in the step label, readings in the first partition: BUILT minimize.c `op_labels`, `refine_by_reading` (but HOUSE-1).
- machine: unminimized from pcrec_build_min_dfa, outside memo, no rows for unentered states, budget charged, over-limit declines: BUILT.
- listing lever with step, ops, reading per start/state/view: BUILT harness_levers.def, mark_finish.c.
- section 4 declines: lookaround/`\G` from the NFA: BUILT `nfa_declines`; groups in lookaround, backref, delivered, `\K`, callout: `unserved_reason` + `pd_needs_vm`; `erased` row is extra (defensive, unsaid, harmless).
- section 9 sites: see HOUSE-3; scan-edge refuses ops: BUILT scanedge.c.
- tests: population, reach, plants: rows S5850..S5872 map to the design's plant table (before, loopend left to T2, said in [T1]); MISSING: HOUSE-2.
- section 5's readers, MOVING verdict, writer's `register`, spec: T2, not built, correct per D247/T1.
- "All only on request": the one trigger is the harness lever.

### What T2 needs
Nothing found that exists only in the listing's printing code: registers, lists, readings, settled, loop, incell, start lists, start states (`d->org->start`, kept after rebuild; absence = -1 there, not startop 0) are all in `PcrecMarkRegs`/`Dfa`. `PcrecMarkFinish` is a stack local of `pcrec_mark_finish_listing`, so T2 must give it a home (Job), one field. `pd_no_moving` asks `CAPV_LIVE`; T2 changes it to MOVING (design section 5).

### Standing questions
- Family: `find_ties` is a greatest-fixed-point partition split, sibling of `pcrec_refine_coarsest` (partition.c) but over (set, offset), which that primitive's labels do not carry; no change asked. `canon` hand-rolls open addressing where dfa.c's IdTab is the interner (nit). `grow` in mark_regs.c is one more doubling helper beside `arena_regrow` (now also used by OrgQueue/org_put): plan [ARENA-REGROW] counts "three members today"; recount there.
- General form and unlock: the pass proves where a mark stands on every path, which can be stronger than the AST fact in groups.c: a moving group all of whose readings are one constant from S or E needs no walk at all (reclassify FIXED). Trigger: a corpus census of finishes with nreg 0 and a single reading is non-empty. Not measured.

## PROBED-AND-HELD
- [T1] "walk enters / merged states / registers are the model's on 27 of 28": 28 of 28 listings built, compared with evidence sizes_thread.txt raw/states/regs: 27 equal, ISO date 39/38/3 against 40/38/3. (The stated CAUSE of the ISO difference not checked.)
- "population empties, 7,776 patterns": finish_pops.empties() yields 7,776.
- "(?:()|a)+?b on ab": libpcre2 leaves group 1 unset (2 matches asked), as the [T1] row's "without it: sets group 1" implies.
- D247 early stop fires on a fixed-distance-from-E group (1 listing, subject-free).
- Rules: no new static mutable state in the new files; decline tables are first-match rows with pure predicates; scopes per coding.md 1.6; every N_* switch/compare over NFA kinds found by grep handles N_MARK or cannot meet it; DState.op read only via pcrec_dfa_step_op outside dfamemo's copy and has_ops's presence test.
- CLAUDE.md lines present for new files (src/opt, tests/captures); src/ir/CLAUDE.md is at exactly its 12,288-byte limit.

## Not reached
- The ISO date's cause; the early_stop instruction counts; whether "loops-3/kv-loop differed by copies of X+" is the only cause; architecture.md in full (headings and matching rules only); plant reach (checks lens).

## End
CRITIC COMPLETE
