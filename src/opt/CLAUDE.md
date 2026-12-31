# src/opt — algorithmic optimization passes

Transformations and analyses pcrec must do because gcc cannot (APPROACH §5); they run between DFA construction (src/ir) and emission (src/gen). Several are ANALYSES (no mutation) kept here because an error in them is silent.

editing here: read NOTES.md first (standing rules: soundness direction, no `default:` arms, D46 deny bits, pass order). History, per-topic entries and the full per-file entries are there too.

## Files

- altcls.c — [OPT-ALTCLS] first pass: hands each alternation's branch list to the owner (merge / factor rules, deny-only).
- altnf.c — [RUN-POS-SET] the alternation owner `pcrec_altnf`: merge, prefix and suffix factoring to a fixpoint.
- atomic.c — [M6.4.2] the free atomic discharge, the no-`default:` whole-tree predicates (`pcrec_has_*`, `pcrec_bref_mark`).
- callgraph.c — [DD-14] the call graph: reachability, `minw`/`cwmax`, group table, splice eligibility; sole writer of `.body`.
- callout.c — [INLINE-C] module `callouts` pass: site numbering, firing classes, position refusals.
- span.c — [CHECKERS] U7b an `&` program's tree check (refusal rows 3 to 7, `Ctx.span`) and anchor resolver (row 8); a tree hook of the driver.
- derive.c — [COMPOUND] B2 derivations: `pcrec_derive_split_q` and `pcrec_ast_crosses_attempts`.
- dfamemo.c — [OPT-RETRY-REUSE] machine memo: `pcrec_build_min_dfa` per build-site row, memoized by content key.
- lower_enc.c — [M5.0] encoding lowering: code-point classes to byte-sequence ASTs, one `LowerOps` row per encoding.
- mark_finish.c / mark_finish.h — [ENG-TDFA] the finish of a pattern's moving groups: what has one (two decline tables), its NFA and machine, its text listing. Built where `--engine=dfa` writes such groups, and on request.
- mark_regs.c / mark_regs.h — [ENG-TDFA] the finish's registers: from the origins of its threads to the operations of each step, the readings at the end, the loops and the early end.
- minimize.c — DFA minimization on the shared partition primitive.
- mrl.c — [M4.6d] width analyses (`pcrec_minw`, `pcrec_cwmax`, lookbehind widths, `pcrec_nullable`, saturating arithmetic).
- possessify.c — [ENG-BREP] possessification: marks `A_REP` needing no resume frames; `pcrec_poss_survey` is the verdict as a query.
- postresolve.c — [DD-14.LB] post-resolution checks: re-asks the lookaround fixed-width rule once the graph exists.
- revdet.c — [ENG-BREP] reverse-deterministic rung analysis: `Ast.u.rep.revbody` verdict and material.
- scan_choice.c / scan_choice.h — which DFA scan searches for the pattern: the first-match table `pcrec_scan_rows[]`, its walk, the forecast selection reads before an NFA exists (`pcrec_scan_choice_bound`, `pcrec_scan_may_attempt`), the recorded row's accessor `pcrec_scan_choice_of`, and `pcrec_scan_moved` (did a pattern with `^` take the one-pass search?).
- scanedge.c — [OPT-5] DFA scan edge: deletes scan-shaped state chains after minimization (`-fno-scan-edge`).
- select_engine.c — per-pattern engine selection: which engines can run the pattern (`analyses[]`), who finishes a match (`finisher_rows[]`), `--engine`/prefilter refusals; drives possessify.c.
