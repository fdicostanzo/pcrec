# FORM

## Findings

### FORM-1 CONFIRMED: sibling in src/parse/rxt_compose.c: the definition fixpoint is cubic in time AND memory (speed; pre-existing, not this change; effort S; rxt_compose.c:210-250, 773-797, the round loop in pcrec_rxt_compose)
input: one .rxt, `target = d0`, n blocks `pattern a(?&d{i+1})` / `name d{i}`, last `pattern z`; `pcrec f.rxt --features all -o o.c` (subject)
observed: n=200/400/800/1600: 0.08/0.50/2.97/28.5 s; maxrss 38/180/1371/10802 MB (47 KB of source at n=1600); then rc 1 "too large". Script FORM/c.py. NOTE to coordinator: that last run peaked at 10.8 GB under `kit run` (-m 4g did not stop it).
mechanism: one round per definition; each round calls rc_next_wanted over every bound definition's pending list; def_by_name is linear over ALL defs and rc_derived_id ARENA-ALLOCATES per def per lookup (never freed); bound_by_name the same over bound ones. Same class as the change ("a whole list walked until nothing grows", "compared once per element", D203).
fix: derive each id once (array/sorted index in Composer and defs), and keep a queue of pending refs instead of restarting at the root each round. grep: rc_derived_id has 3 uses (definition + def_by_name + bound_by_name).

### FORM-2 CONFIRMED (speed, listing path only; pre-existing; callout.c:306-340, 625, 727): under --emit-ir every non-`once` callout with a live choice asks co_seal_verdict, which runs the whole-tree survey (and co_seal_witness) per site
input: `a*b(?C1)`*n, --engine=vm --emit-ir, raised emit limits: subject 0.04/0.145/0.355/1.38 s at n=200/400/800/1600; 6.55 s at 3200 (base 5.38); without --emit-ir 0.02..0.17 s (linear); `a*bc`*n --emit-ir linear. Only the listing (a `once` site refuses at the first one). The change makes one survey linear; the per-site repetition remains. Fix: one survey with all culprits wrapped, or note it as accepted.

### FORM-3 CONFIRMED: no spec hunk for the new limit (doc; S; docs/spec/tuning.md 2.44 p1, around line 1010)
input: diff 62eb9066f..7de1957d7 touches no docs/spec or docs/guide file. `--list-limits` (subject) shows a new row PCREC_MAX_POSS_GATES (kind compile budget, override none, anchor empty). tuning.md [2.44 p1] says A1 narrows a follow gate, with no bound. A caller can observe the limit (it is listed, and past it an artifact keeps backtracking, so frame use differs). CLAUDE.md index / D80: "a limit" changes docs/spec in the same change.
expected: one sentence in 2.44 p1 (past PCREC_MAX_POSS_GATES different left-dependent gates A1 widens). limits.md not needed (compile-budget NONE siblings POSS_REF_DEPTH, POSSESS_POSITIONS are not there either; grep PCREC_MAX_POSS in docs/spec: 0). registry.md: nothing. abi: none needed (program shape only where the limit binds, no scaffolding byte; D76/D94). The binding is also silent (no stamp/--why), same as POSS_REF_DEPTH.

### FORM-4 CONFIRMED: comments and design text still describe the replaced mechanism (doc; S; 6 sites)
- src/opt/atomic.c:388 "possessify's own fixpoint re-derives the identical verdict"
- src/core/internal.h:9812 (pcrec_revdet) "Not monotone in possessify's sense and not a fixpoint" (there is no monotone/iterated sense left)
- tests/atomic_groups/run_atomic_diff.sh:509 "possessify's fixpoint re-derives"
- docs/design/poss_arms.md "to a fixpoint with context-only walks"; :401 "computed by the context-only walks"
- docs/design/poss_arms.md gates "grouped by their set C ... only the groups are evaluated, O(distinct gate sets x |LAST|)": now distinct (function, set) gates in a shared bounded list, no grouping
- (dated inventory, lower) docs/design/patfacts/inventory.md,497 "Driver: run pss_walk to fixpoint"
Not stale: select_engine.c, compile.c, internal.h poss comments were updated. SELECT_MAX_ROUNDS survives only in docs/design/atomic_groups_design.md (history).

### FORM-5 CONFIRMED: `pss_verdict`'s new side-effect statement is false (doc; S; possessify.c, the comment above pss_verdict: "It writes nothing but `P->hard`")
It also writes: the chain summaries (ps_chain: c->sum, P->stk, P->root_sum), the position scratch P->g (body_admits_unique_iteration; ps_eval then reads g->last), P->steps, and arena memory. coding.md side-effect rule. Fix: "it marks nothing and counts no verdict".

### FORM-6 SUSPECTED: one question asked twice, "is this node a gate" (maintenance; S; possessify.c pss_walk `case A_CTX` and ps_node `case A_CTX`)
Both spell `P->fq.arm_a && ctx_valued(a)`; pss_cat_step's `flat` shortcut is right only while the two agree (a gate counted by one and not the other replaces a gate summary by its FIRST, i.e. an A0 value where A1 was asked). NOTES.md states the coupling in prose. Fix: one `pss_is_gate(P,a)`. Confirm: today's two spellings are identical (read), so no defect now.

### FORM-7 (ride-along register) CONFIRMED: row 5 (kind defaults as a kindrow.def column, "per pass, when the pass is next touched") fires on possessify.c's per-kind switches; the change adds an A_CTX arm split from pss_walk's restated leaf list and neither rides nor, in any tree text I may read, says why not (maintenance; S; architecture.md register row 5). Lane notes are denied to me, so the lane may state it there. No other row's WHERE is among the touched sites (rows 4, 19, 27 checked).

### FORM-8 (design, general form and unlocks)
a. "A verdict rebuilt at every level" is fixed for the position automaton (P->hard) but FIRST is still refolded per enclosing quantifier (first_of in pss_rep, pss_cat_step); bounded by PCREC_MAX_GROUP_DEPTH=250, so a constant, not a growth class (NOTES says "nodes x depth"). The change adds three local devices (hard, PCont.flat/first, the gates counter). General form: one bottom-up per-node column (FIRST, nullable, holds-a-gate, automaton-fails) that all three read; obstacle is arm B's order-dependent memo. Trigger: register row 4 (measure library below parse) or a next FIRST consumer.
b. Family: cc_solve is the third "least solution over pcrec_scc components" in the tree (callgraph.c cg_loop, kset.c width_max, now cc_solve); its use of pcrec_scc (CSR, comp/coff sizes, successors-first) matches kset's. A fourth candidate is arm B's CAP(g) (PossCap), which answers WIDEN on a reference cycle and past PCREC_MAX_POSS_REF_DEPTH=64: the same union-over-SCC would settle `(a\2)(b\1)` exactly and retire the depth limit. Trigger: a corpus pattern that loses possessification to that widen.
c. The step counter follows the tree's PCREC_WALK_TRACE precedent (kset.c, known.c); one oddity, not filed: it is summed from Pss.steps and Gk.steps, and Gk's includes the shadow walks' builds while Pss's and `nodes` do not.

## PROBED-AND-HELD
- K210 sibling: compile of call chains, subject vs base (default limits, rc 1 size refusal after the passes): chain n=2000/4000/8000 subject 0.07/0.10/0.23 s (base 1.24/4.43/16.9); ring `(b(?k)?)` 0.06/0.11/0.27 (base 1.2/4.7/20); nullable chain to n=8000 0.04..0.22 (base 0.5..25.6). Rings with one base branch both orders (callgraph.c minw/cwmax fixpoint), n=1000..8000: 0.03..0.28 s, linear.
- atomic discharge (atomic.c ds_has is a linear list per A_ATOMIC): `(?>a+b)`*n to n=8000 with raised limits, 0.11/0.20/0.39/0.84 s; linear in range, not filed.
- altnf.c fixpoint: plain word alternations to n=8000 0.02 s; mixed-length 0.30/0.61/1.44 s (about 2.3x, not chased).
- revdet.c (reader of pcrec_uniq_iteration): single level only (in_rep), so no per-level rebuild; alternation checks run only after the 256-position uniq test passes. Read, not measured.
- survey callers: atomic.c asks once; callout.c see FORM-2.
- endwin.c:119 / startanch.c:100 ask pcrec_cwmax per factor at each level: nodes x depth, depth <= 250. Read, not measured.
- C stack: -fstack-usage -O2 BASE->SUBJECT: pss_rep 208->256, pss_cap 160->192, pss_atomic 144->240, ps_node 288->448, gk_class 176->240, gk_link 16->80, pss_verdict 448 unchanged, pss_walk 80 unchanged. Minimum pcrec_compile thread stack (compile_stack_driver, binary search, 4 KB steps) over 11 depth-250 families: identical for 10, capalt 191824->199984; largest overall 208144 on both, budget 442368. Deepest nest unaffected (the parser cap binds first).
- limit registry: LIMITS_H count comment and limits_check manifest (84) bumped. cc_solve array sizes against pcrec_scc's contract: ok.

## End
CRITIC COMPLETE
