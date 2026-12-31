# NOTES — history, lessons and rationale for this directory

Not auto-injected. CLAUDE.md is the orientation guide; text moved here verbatim from it (2026-10-22, size limit) lives below.

## Per-topic entries (cited by tests/mech sabotage rows)

- [DD-14 wave G] splice linkage: `callgraph.c` sets `CALL_SPLICE`; atomic.c gains
  `pcrec_has_linked_call` and `pcrec_has_live_capture`; select_engine reads both
  (`forces_captures`, prefilter predicate, `first_dfa_excluding` exempts
  `CALL_SPLICE` before the SR-8 row test).
- [M4.6f] the prefilter force pair, applied in select_engine.c (see its entry above;
  cited by S64, D46 do-or-die; docs/spec/tuning.md §2.17).
- [OPT-4.1] nullability predicate: ONE derivation (E1 `nullable`, `src/facts/widths.c`
  over `pcrec_nullable`), THREE readers: select_engine's `fit.prefilter` clause (a
  collapse rung's rescue is DECLINED for a nullable language), compile.c's
  `pcrec_prefilter_language` (asked by selection; the build gate reads its row `fit.pflw`)
  (`-fprefilter-collapse`), the `--emit-ir` `; prefilter` line. `-fprefilter` overrides
  on the SIZE rung, makes the [SEL-1] rung ineligible (compile REFUSES);
  `-fprefilter-collapse` overrides on neither. Contract: docs/spec/tuning.md §2.17.
- [OPT-4.2] the decline generalizes off the rung: ONE predicate (`lang_nullable_declinable`
  = `empty_admits` && !has_bref && !has_call && !force_on; now T2 rows 3-5),
  TWO scopes: `prefilter_declined_nullable` (rung offered, `collapse_reason != CR_NONE`)
  and `_default` (`CR_NONE`, `would_prefilter`, `!cx->dfa_disabled`); mutually exclusive;
  own value `ESEL_DECLINED_NULLABLE_DEFAULT`. Contract docs/spec/tuning.md §2.17 and
  match_api.md §6.3. Tests tests/resource `(a|b){0,30000}`, tests/prefilter `(a)*`;
  sabotage S216, S612.
- [K53-SELRETRY] `ESEL_SIZE_CAP_RETRY` covers BOTH retry rungs (prefilter collapse; drop
  the optional anchored machine, `cx->size_drop_rung != SDR_NONE`); mutually exclusive by
  engine; NO `fit.prefilter` conjunct on the DFA half; which rung is read from axis
  stamps. Sabotage S237/S238.
- [OPT-PRECHECK-ADMIT] whether a pre-check is EMITTED is NOT this directory's question:
  `src/gen/emit_dfa.c`'s `req_admit` decides (docs/spec/tuning.md §2.29);
  `<PREFIX>_REQ_BYTE`/`_REQ_RUN` = what the pass FOUND, `_REQ_WHY` = whether used
  (readers: tests/codegen/run_prechecks.sh §3 and §5).
- [DD-11.5] parts 2 and P2e: `A_BOL`/`A_END` are no longer kinds; start/end pins are
  A_CTX rows read via `pcrec_ctx_class(n)` with no `default:` (derive.c `q_rewrite`,
  `qp_walk`; possessify.c `first_of`, `ps_node`); `\z` is the one nullable A_CTX.

## Files entry: reqbyte.c (DELETED) and its binding rules

- reqbyte.c — DELETED ([FINDINGS] B1 = [PATFACTS] 3.1, D126): walk -> `src/facts/req.c`,
  picks -> `src/core/findings.c` (`pcrec_find_set_pick`, `pcrec_find_run_scan_index`,
  `pcrec_find_run_window_start`), composition `pcrec_req_pick` (`pcrec_req_window` deleted with the `req_run` row, K38-2 F5)
  -> src/facts/req.c. Its rules, still binding on those homes: the analysis produces
  a SET and the emitter picks one member (ALT intersects); the pick is the ARGMIN of
  the byte-rate prior (rightmost tiebreak) and the prior is read ONLY under `byte`
  (elsewhere rightmost; [OPT-FREQPICK]/[OPT-REQRUN-ENC] abi 37->38: `!bytekey`
  fallback is RIGHTMOST); [OPT-REQPOS] 2b necessary literal RUN (declines: multi-member
  class, MIN-0 repeat, alternation keeps common prefix/suffix only; truncated to the
  lowest-prior window of `PCREC_MAX_REQ_RUN_EMIT`); a LOOKAROUND body is not descended;
  the empty set is the safe answer; [K65] `Job.req_set`, [K66] `ReqRun.whole/whole_len/at`.
  Tests tests/codegen/run_prechecks.sh §3, §3.6, §3.7, §4, §4.9; sabotage S265-S268, S294.

## Files entry: scanedge.c

- scanedge.c — [OPT-5] DFA SCAN EDGE: after `pcrec_minimize_dfa`, DELETES scan-shaped
  state chains (criterion is a property of the transition table, not of `{m,n}`);
  EIGHT preconditions, each a decline ((6) view-target heads, (7) smaller source index,
  (8) no seed-family head on a RESEEDING prefilter, taken as a PARAMETER from
  `pcrec_dfa_scan_state_written`); [OPT-EDGE] STEP 1 renumbers heads to the top rows;
  STEP 1.1 narrowed (8); [OPT-VEDGE] relaxes (3)/(6) under the view-edge denial
  (bit 42 until [FLAG-DEMOTE] C2, now internal key x5; `end_is_exit` parameter); exports
  `pcrec_state_view_invariant` (STEP 2). Gate `-fno-scan-edge` (`PCREC_NO_SCAN_EDGE`),
  docs/spec/tuning.md §2.18. Tests: counterk/classes/bounded_repeats/possessify/k18_*,
  tests/codegen/run_scan_edge_census.sh, tests/assertions/view_edge.rxt; sabotage
  S213, S214, S440.

## Files entry: select_engine.c

- select_engine.c — per-pattern ENGINE selection ([M4.5b], engine_m4.md §5.1): the
  analysis table run once. `forces_registry` (SR-8, D67; `Ast.reg`/`Ast.reg_at`
  stamped by `pcrec_ast_stamp`), `forces_captures` (request-derived; `node_derived`
  bit tells the `--engine=dfa` refusals apart), `forces_dfa_overflow` ([SEL-1], fed
  back by compile.c's one-shot retry via `Ctx.dfa_disabled`). Owns the `--engine`
  override refusals (before machine construction) and the prefilter refusals:
  backrefs ([M6.5.2]), calls ([DD-14]), `dfa_disabled`; [M4.6f] the PREFILTER FORCE
  PAIR (`-fprefilter`/`-fno-prefilter`, both refuse together; `-fprefilter` refuses
  when `fit.chosen != ENGM_VM`; D46; tests/prefilter/). Drives possessify.c on the
  CHOSEN engine (`run_possessify`). T2 (`pf_admits[]`, ten first-match rows over
  `PfAdmitSel`) is the prefilter admission and `fit_attrib_walk` (`esel_of`) the
  `ENGINE_SEL` attribution ([DEC-FALLBACK] B2-B7, dec_fallback.md §1.4/§1.7); rows ask
  `nullable`/`empty_admits` only where the old derivation did. Tests tests/vm/
  run_vm_tests.sh §3b, tests/prefilter/, tests/registry/registry_check.c tripwire.
  Who finishes ([STATE-CODE] unit R, docs/design/dfa_engine/finisher_design.md): `finisher_rows[]`, ten
  first-match rows asked with a `FinAsk`: for match-here, then, after the prefilter and its language
  (`pcrec_prefilter_language`, src/core/compile.c, between the two copies of the fit to the job, since its
  condition reads the job's fit), for the search; `pcrec_finisher_settle` asks the `built` row (`empty`) when
  the machines are final. `finisher_set` is the one writer of `fit.chosen` and `fit.search` (held by
  tests/core/run_core_tests.sh). A row says what it `fills` (the groups above 0: none, addition, the second
  walk), read by `pcrec_mark_finish_attach`, and whether it is `strikable`: `decline-split` and the size term
  strike it (`Ctx.finisher_struck`) and selection asks again. The refusals are rows: `span_refusals[]`,
  `island_refusals[]`, `refuse_dfa`. The `captures` row of `analyses[]` gives its reason and does not vote.

## Standing rules: failure memory, scan/view-edge gates, verdict surfaces

- Failure memory: `minimize.c`'s local tables (and `pcrec_refine_coarsest`'s,
  allocated from its scope) are SCOPE entries ([ARENA-SCOPES] F1): the close
  frees them, the arena's teardown frees them on a refusal. A new
  input read in `src/ir/dfa.c` or dfamemo.c MUST join the dfamemo key.
- A `Ctx`-less walker (`pcrec_minw`/`pcrec_maxw`/predicates) cannot see a memo
  except via node fields; pcrec_minw is legitimately called before the graph
  exists (possessify).
- `-fno-scan-edge`/`-fno-view-edge` gate the PASS itself (an emitter filter cannot
  put back deleted states); emit_dfa.c's axes carry the same bit (one bit, two
  readers). scanedge: the emitter CHECKS the head layout (`dfa_form_derive` fails
  loudly if a head is not at `n - nheads + k`); heads are the machine's TOP rows
  in their existing relative order (precondition 7 relies on that).
- `$`-follow/multiline facts are read off the NODE (A_CTX rows), never from
  `cx->mods` at verdict time ((?m) is scoped; D47.5 addendum, assertions_design.md §8).
- Verdict surfaces are artifact stamps, not prose: `ENGINE_SEL` values are a
  closed set (K35); give a distinct population a distinct value
  (`ESEL_DECLINED_NULLABLE_DEFAULT`), keep placement argument in internal.h.

## Files entry: possessify.c

- possessify.c — [ENG-BREP] POSSESSIFICATION (eng_brep_design.md §2, D47.1): marks
  `A_REP` needing no resume frames; one call settles it (no verdict reads a mark). Verdict is
  FIRST/FOLLOW disjoint + non-nullable + unique iteration (U1)/(U2)/(U3) + lazy-only
  conjunct (every conjunct is a paid refutation: read the header). `pcrec_poss_survey`
  is the SAME verdict as a query. `A_ATOMIC` is transparent in `first_of`/`gk_build`,
  NOT in `pss_walk` (self-contained, empty follow). `\G` takes `\A`'s (downward-closed)
  decline arm; `\K` is transparent (epsilon). [K93] call targets carry a JOINED
  `CallCtx`; [ART-POSS-ARMS] arms A (A_CTX gates; `PCont`/`PSum`, R-5 equality check)
  and B (`A_BREF` FIRST via `first_eval`'s `text` reading); `Ctx.poss_arms` stamp
  `<PREFIX>_VM_POSS_ARMS`; deny bits `-fno-poss-ctx-follow`/`-fno-poss-bref-first`;
  [DD-11.5] `pcrec_poss_ctx_admits` never narrows a row reading an absent side.
  COST (K206, K210): the walk is one visit per node. FIRST, a reference's fold and a
  summary are kept on the node (`NodeRec`), so a nest asks them once and not once per
  level; a nest's automaton is settled inside out (`P->hard`), so only a body still
  unambiguous (256 positions at most) is built again per level, and that is the one
  nodes-times-depth term. Call contexts are one walk plus `cc_solve` over their
  dependency graph. Gates are interned and their lists shared and bounded
  (`PCREC_MAX_POSS_GATES`): one list read per node and link, one per quantifier.
  A new value asked of a subtree goes in `NodeRec`. A new arm that makes a
  context must say what of it still reads the enclosing one (`P->dep`, saved and
  restored); a new kind that is a gate goes in `pss_is_gate`.
  (U3), K266: the position automaton does not see a way that takes nothing, so two
  empty ways through one item (`(?:|())`, `(c?)??`) are counted beside it, and only
  when one sets a group that a reference or a callout reads (`Gk.read`).
  Exports `pcrec_uniq_scratch`/`pcrec_uniq_iteration`. Tests tests/possessify/;
  sabotage S45-S49, S84, S560-S565, S586-S588, S601-S604, S612, S4971-S4980, S5033-S5040.

## minimize.c (moved from CLAUDE.md at [DFA-MIN-FAST] B2, lane minbuild, 2026-12-01)

- minimize.c — DFA minimization as the coarsest stable partition, computed by
  `pcrec_refine_coarsest` (`src/ir/partition.c`, n log n, [VL08]/[Val12];
  docs/design/dfa_engine/min_fast.md). Labels: byte classes 0..ncls-1, the EOL view (ncls)
  and the END view (ncls+1, ALWAYS present: with no `endvar` it duplicates EOL and
  splits nothing), both resolved through the EOL chain; a dead edge is no
  transition (partial function). The initial partition is built by the primitive
  too: refine by {states with bit b of atom u's accept value} for every (u, b),
  exactly the accept-VALUE key equality (D164 B3 tagged machines included). The
  rebuild block (renumber by lowest member, re-canonicalize eolvar/endvar, remap
  `s0`/`s1u[]`/`s1g[]`) is unchanged and depends on the final partition only, so
  output is byte-identical to Moore's. Moore needed O(n) rounds on a chain (K25,
  now FIXED); tests/resource Section 1d is the witness, sabotage S3664 its reach.

## Moved out of CLAUDE.md (dirmove2, 2026-12-11; [DESIGN-DIRS] R-4 de-bulk)

- callout.c — [INLINE-C] module `callouts`' pass: site numbering, firing classes and `once`, position refusals, numbered-callout declarations; the `once` advice table (one row per culprit kind) and its verdict on the fix, asked only when a message is wanted (possessify's survey on a hypothetical seal, a lookaround retry predicate, a bounded witness builder).

## Moved from CLAUDE.md (D209, 2026-12-11)

The whole former directory guide, verbatim (the guide is now purpose + one line per file; file-specific rules below stay in their entries).

# src/opt — algorithmic optimization passes

Transformations pcrec must do because gcc cannot (APPROACH §5): they change the
algorithm, not the instruction selection. Passes run between DFA construction
(src/ir) and emission (src/gen). Several files here are ANALYSES (no mutation)
that live here because an error in them is silent (wrong answers, no warning).

## Standing rules

- Maintenance: update this file when passes are added/removed; every directory
  CLAUDE.md lists its files.
- A TRANSFORMATION pass takes (Ctx *, Dfa *) or (Ctx *, Nfa *), mutates in place
  and MUST be behavior-preserving; every pass needs corpus coverage that would
  catch a semantic change (the full suite runs against post-pass output).
  Scan-avoidance analyses that only inform codegen (prefilters, skip states) live
  in the emitter; move one here only if it grows its own IR transformation.
- AST-level passes (altcls.c, `pcrec_discharge_atomic`) take (Ctx *, Ast *) and
  RETURN the possibly-new root, which the caller MUST PUBLISH. Still
  behavior-preserving, corpus-covered, deny-only + D46-stamped.
- Every pass is gated by a D46 deny bit (`-fno-*`) and observable by a stamp.
  A new selection axis owes a D46 stamp+force pair and a sabotage-matrix row.
- Soundness direction: every decision is in the SOUND direction; anything
  unmodellable DECLINES (declining is always safe). `pcrec_minw` rounds DOWN
  (under-estimate safe); `pcrec_maxw`/`pcrec_cwmax` round UP (under-estimate is a
  silent miscompile, false match on negative lookbehind).
- Switches over `AKind` have NO `default:` arm (a new node kind must be a compile
  error under `make strict`'s -Wswitch). Seven such switches live in atomic.c;
  each new whole-tree predicate lands there.
- Walks of `A_CAT`/`A_ALT` spines and `A_CAP` chains are ITERATIVE (D10/DD-10/K20);
  only paren nesting recurses (Theta(d)).
- A WHOLE-TREE predicate MUST NOT follow `Ast.u.call.body` (the AST's first back
  edge; non-terminating on `(a(?1))`); the callee is visited at its own lexical
  position. Six of atomic.c's seven switches DECLINE `A_CALL`; `pcrec_bref_mark`
  marks `u.call.target` without descent.
- Memos live ON THE NODE or in a Ctx-owned struct, never in a file-static
  ([TS-3] forbids mutable globals). The arena's ZERO must be the sound answer
  (`u.call.minw` 0, `nonnullable` inverted, `maxw_known` false -> UNBOUNDED).
- ONE derivation per fact (memory `pcrec-general-mechanisms-not-special-cases`):
  possessify's unique-iteration predicate is exported to revdet.c; saturating
  arithmetic is `pcrec_sat_add`/`pcrec_sat_mul` in mrl.c (ceiling as parameter);
  `pcrec_nullable` is mrl.c's; `pcrec_state_view_invariant` (scanedge.c) is read by
  emit_dfa.c's axis J. Do not add a second spelling.
- Never make an optimisation flag change which ENGINE a pattern gets: the free
  atomic discharge is NOT gated by `-fno-possessify`.
- Pass order is part of the design (reviewable fact, asserted by
  `tests/codegen/run_cpset_structure.sh`): altcls first after parse;
  `pcrec_discharge_atomic` right after altcls (hoisted out of select_engine,
  [DD-14] wave G); `pcrec_callgraph_build` AFTER every node-REBUILDING pass
  (altcls rebuilds `A_CAP`; the graph's `.body` is the only writer, here only) and
  BEFORE engine selection; `pcrec_postresolve` right after the graph;
  `pcrec_lower_enc` AFTER postresolve and BEFORE `pcrec_build_nfa`/`pcrec_emit_vm`,
  splicing IN PLACE (never reallocating a group root; `cap_sig` checks it).
- Passes run once; select_engine's rewrite/`discharge` socket is deleted
  ([TOUR-5]); building one needs a first customer (docs/dev/plan.md [ENG-CUT]).
- Rewrites that change tree shape must not introduce capturing groups (altcls
  allocates only A_CLASS/A_CAT/A_ALT/A_EMPTY).
- Changing emitted scaffolding = abi bump + identity-gate re-pin in the same
  change (D76/D94); program-only: no abi (D207); update `docs/spec/` (tuning.md, match_api.md) for any
  caller-visible change (D80).
- Further standing rules (failure memory, scan-edge/view-edge gates, `$`-follow facts read off the node, verdict surfaces as stamps): moved verbatim to NOTES.md.
- Do not carry a pass's soundness argument here: it lives in the file's own header
  (read it before touching possessify's verdict ladder, revdet's uniqueness checks,
  scanedge's eight preconditions, altcls's ladder boundary).

## Files

- altcls.c — [OPT-ALTCLS] FIRST pass: walks every alternation spine (not
  lookaround/atomic bodies or call targets) and hands each branch list to the
  owner with {M, P, S} less the denied rules (`PCREC_NO_ALTCLS_MERGE` removes
  M, `_FACTOR` removes P and S; deny-only); stamps `<PREFIX>_ALTCLS_MERGES`
  (lists M folded) / `_FACTORED` (P and S factorings), common to both
  emitters. Tests tests/altcls/; sabotage S66/S67, S1888-S1893.
- altnf.c — [RUN-POS-SET] the alternation owner `pcrec_altnf` (design §3.2-3):
  M (merge, adjacency test via desc.h `PdHead`), P, S, to a fixpoint, created
  lists re-run; bound `PCREC_MAX_ALTNF_WORK`. Callers altcls, UTF-8 lowering.
  Branches are element windows (`AnfSeq`), trees built once at the end (K197); a
  merge pass reads its own width only, charged at 512 reads a unit (K198). Equal
  classes share one record per call (`AnfCls`, a tree on the hash's bits), so
  branches compare by pointer (K203); a branch a fold made equal to an earlier one
  is dropped where they meet, or they would be compared whole in every sweep.
  A class a fold widens is ONE growing set (`AnfGrow`), hashed once at the end of
  a pass and published to its node once at the end of the merge (K211); an
  alternation's head is united in halves. Rows S5022-S5025, S5028.
- callgraph.c — [DD-14] THE CALL GRAPH: which groups are called, what they reach;
  sole writer of `.body`; one loop `cg_loop` (SCCs): `minw`, `cwmax`, the group
  table (`pcrec_group_table`); publishes `nonnullable` off `minw` ([K69],
  least fixpoint); `cg_eligibility` decides `CALL_SPLICE` per TARGET (not in a
  cycle, expansion within `PCREC_MAX_SPLICE_NODES`, composing over nested splices,
  saturating; `-fno-splice-calls` returns before any of it). Does NOT compute
  nullable/W (recurrence lives in the emitter). `\K` inside lookaround through a call
  is NOT refused (PCRE2's rule is lexical; tests/recursion/kreset.rxt). Sabotage
  S166 (pass order), S165 (prefilter vs call), S171 (maxw one round).
- derive.c — [COMPOUND] B2 DERIVATIONS: `pcrec_derive_split_q` ([MATCH-SPLIT]'s Q:
  kill `\G`/non-multiline `^` `\A`, prune bottom-up by kindrow.def's NEVER column
  (`pcrec_never_by_row`), GROUP-KEEP, G5 check, `PcrecDeriveReport`);
  `pcrec_ast_crosses_attempts`. Second tree hook (after the composer, before altcls). Tests tests/compound/.
- lower_enc.c — [M5.0] ENCODING LOWERING: `LowerOps` table, one row per encoding (no
  `if (enc == ...)`); code-point classes -> byte-sequence ASTs; sole producer of
  `A_WCLASS` ([CLS-TREE] S3); clears `u.rep.revbody` where lowering would change the
  body (`subtree_is_identity` vs `identity_max`); exports `pcrec_pat_char`; no
  `default:` arm; does not follow `u.call.body`. Tests: tests/codegen/run_cpset_structure.sh.
- postresolve.c — [DD-14.LB] POST-RESOLUTION CHECKS: re-asks module `lookaround`'s
  fixed-width rule at the pattern offset the hook RECORDED, after the graph exists
  (record -> build graph -> re-ask). Owns WALK and ORDER (ascending pattern offset);
  `src/parse/mod_lookaround.c` owns the RULE. Pending is `u.look.widths == NULL`
  (loud by construction). Walks via `pcrec_ast_visit`. Sabotage S169/S170; tests
  tests/recursion/inlookaround.rxt.
- (prefix_k.c, the [OPT-K] offset-k SELECTION, RETIRED at D172 S2 commit 6: the
  memfn kit's window family decides which offsets the skip tests, prefix_k's
  model transcribed as its A-model/C-model rows (memfn/src/window.c, constants
  memfn/src/plan_cost.def); pcrec states the walk, `kset_walk`, as a fact and
  reads the family's phase-1 reply. Its header's MISCOMPILE-1 account (role A
  k0 vs role B the walk's frontier[0]) is docs/design/offset_k_skip.md's.)
- select_engine.c — per-pattern ENGINE selection (engine_m4.md §5.1; per node `engine_answer_rows[]`), `--engine`/prefilter refusals, drives possessify.c. Full entry in NOTES.md.
- atomic.c — [M6.4.2] `pcrec_discharge_atomic` (the FREE DISCHARGE: deletes an
  `A_ATOMIC(A_REP(X))` cut whose TRANSPARENT possessify verdict is positive; GREEDY
  only; keyed on the GROUP; survey sees call sites [K93]); the seven no-`default:`
  switches; predicates `pcrec_has_atomic` (read post-discharge), `pcrec_has_bref`,
  `pcrec_bref_mark` (§3.2.4 marked set; all refs of a duplicated name),
  `pcrec_has_lookaround` (twin of has_atomic, read with `Vm.mrl_win`),
  `pcrec_has_call`, `pcrec_has_linked_call` (narrowing; meaningful only after the
  graph), `pcrec_has_live_capture` (dead-capture elision; not a DEFINE rule),
  `pcrec_ast_stamped_by` (SR-8 stamp for RK_QUANTSUFFIX). Not registered in a
  `discharge` socket.
- possessify.c — [ENG-BREP] POSSESSIFICATION (eng_brep_design.md §2, D47.1): marks `A_REP` needing no resume frames; `pcrec_poss_survey` is the same verdict as a query. Full entry in NOTES.md.
- revdet.c — [ENG-BREP] REVERSE-DETERMINISTIC RUNG analysis (engine_m4.md §2.5,
  eng_brep_design.md §3): `Ast.u.rep.revbody` is verdict AND material (non-NULL iff
  the rung applies; read by `vm_cost_rep`, `vm_count_slots`, `vm_rep`). Forward
  uniqueness imported from possessify; reverse check on the reversed body;
  `rd_alt_disjoint` re-derived on purpose; `pcrec_revdet_first` exported; `\K`
  DECLINES (correctness requirement). Tests tests/rungselect/; sabotage S50-S52.
- mrl.c — [M4.6d] width analyses: `pcrec_minw` (BYTES, MRL prune, exhaustive switch,
  saturating at `PCREC_MINW_MAX`; `A_CALL` reads `u.call.minw`; `A_BREF` contributes
  0, exact), `pcrec_cwmax` (CHARACTERS; `A_CLASS` = 1; `maxw` retired
  into `cwmax`), `pcrec_lbw_lo/hi/hs` (lookbehind entries), `pcrec_nullable`
  ([PATFACTS] 3.5, one owner), `pcrec_sat_add`/`pcrec_sat_mul` ([PATFACTS] 3.6).
  `PCREC_W_UNBOUNDED == PCREC_MINW_MAX` so unbounded absorbs. Tests tests/mrl/
  (D27-blinded corpus; `maxw_check.c`, `cwmax_check.c`), tests/core/sat_arith_check.c.
- scanedge.c — [OPT-5] DFA SCAN EDGE: after `pcrec_minimize_dfa`, DELETES scan-shaped state chains (a run over a byte-class SET, one class = size one, [SCANEDGE-SET]); eight preconditions, each a decline; gate `-fno-scan-edge` (docs/spec/tuning.md §2.18). Full entry in NOTES.md.
- dfamemo.c — [OPT-RETRY-REUSE] MACHINE MEMO: `pcrec_build_min_dfa` (build +
  minimize) per a BUILD-SITE row (`pcrec_bs_*`: cap, prune, direction, mandatory/optional;
  [CHECKERS] checkers.md §3.1), memoized by content key (a row's `memo` column; checker-bearing
  builds bypass it); U2b's `checker_build` builds each checker, then the priming row (U2c-3); env `PCREC_DFA_BUILD_TRACE` prints one DFABUILD line per build. U3 site A (`look_lb_pass`) runs here.
- minimize.c — DFA minimization on the shared primitive (`src/ir/partition.c`,
  [DFA-MIN-FAST]); rebuild kept verbatim. Full entry in NOTES.md.
- startanch.c, endwin.c — MOVED to `src/facts/` ([PATFACTS] step 3.0, D126); entries in
  src/facts/CLAUDE.md.
- callout.c — [INLINE-C] module `callouts`' pass: site numbering, firing classes and `once`, position refusals, numbered-callout declarations. Full entry in NOTES.md.
- reqbyte.c — DELETED ([FINDINGS] B1 = [PATFACTS] 3.1, D126): walk -> `src/facts/req.c`, picks -> `src/core/findings.c`; its still-binding rules are in NOTES.md.

## Per-topic entries (kept as one-line tags; cited by tests/mech sabotage rows)

- Per-topic tag entries ([DD-14 wave G], [M4.6f], [OPT-4.1], [OPT-4.2], [K53-SELRETRY], [OPT-PRECHECK-ADMIT], [DD-11.5]): moved verbatim to NOTES.md, section "Per-topic entries (cited by tests/mech sabotage rows)".

## Pointers

APPROACH.md §5; docs/design/backtracking_vm/engine_m4.md (§2.5, §5.1, §5.2, §6.1); eng_brep_design.md;
atomic_groups_design.md; subroutines_design.md (§3-§5, §8-§9); lookaround_design.md;
utf8_design.md §2; offset_k_skip.md; opt5 docs (docs/dev/opt5_step0_profile.md,
docs/design/opt5_step2_twopass.md); poss_arms.md; dec_fallback.md; reqpos_2b.md;
reqbyte_freq_pick.md; docs/spec/tuning.md (§2.17, §2.18, §2.29); docs/dev/decisions.md
(D10, D46, D47.5, D67, D77, D126); src/facts/CLAUDE.md; tests/{mrl,possessify,rungselect,
altcls,prefilter,recursion,offsetskip}/CLAUDE.md; tests/mech/sabotages/.

History (long narrative, dated notes, measurements, per-lane records; not auto-injected): docs/dev/history/claude_md/src__opt.md

See also NOTES.md in this directory (history, lessons, rationale, moved detail).
