# gfu2fix report: r147 fixes on [GRAPH-FORM] U2 stage A

## STATE AT HANDOFF

Branch `lane/gfu2fix` (cut from `lane/gfu2` 473803f31); code commit `2558c92fe`, report commit on top. STATE: delivered, validation OWED (queued, below). Rulings file `docs/dev/lanes/gfu2fix_rulings.md` was empty at every re-read: last R-n applied = none. No plan item, no abi bump, no emitted byte moved by construction (the only code edits are trace output on stderr, an env-gated read, a by-name lookup returning the same object, and a loud trailing return). Nothing needed a design decision; no stop-rule trigger.

OWED: none. The deliver file declares none; the queued gate jobs below are the manager's to read, no lane waits on them.

Box queue jobs (owner gfu2fix, batch b202612021108011615638), each exits nonzero on red:
- `200-gfu2fix-b202612021108011615638.strict`
- `201-gfu2fix-b202612021108011615638.sweep1` emit_sweep `--ref f979cbfbd`, corpus plus the 77 witness lines (copied from gfu2's w.txt)
- `202-gfu2fix-b202612021108011615638.sweep2` same with `--no-captures`
- `203-gfu2fix-b202612021108011615638.mech` S3728 S746 S890 S189 S889 (no new row was planted)
- `204-gfu2fix-b202612021108011615638.test` make test through perfrun
Cloud: `cloud/main/test/gfu2fix-2558c92`.

## FIXES

Premise test before the fix (verified): `PCREC_DFA_BUILD_TRACE=1 build/pcrec --engine=dfa -p rx --pattern 'x.{15}y'` printed the refusal and no DFABUILD line. After: `DFABUILD<TAB>site=search<TAB>refused`.

- TRACE-MANDATORY + UNGUARDED (1): `Ctx.build_site` (internal.h) is set by `pcrec_build_min_dfa` for the build's duration; `pcrec_build_trace_refused` (dfamemo.c) is called at the refusal record just before `pcrec_ctx_fail` at the four mandatory refusal sites in src/ir/dfa.c (`ctx_decline`, state cap, auto budget, K7). `PCREC_DFA_BUILD_TRACE=0` now disables the trace (`trace_on`). Count pin: four cases in tests/cli/run_cli_tests.sh (one refused line, its text, `=0` gives zero lines, `ab+c` gives three `built` lines); all pass standalone (`cases failed: 0`). `pcrec_build_site_cap` now takes `Ctx *`.
- POSITIONAL-EDGE: `dfa_edge_taken` (emit_dfa.c) now asks `DFA_CAND_NAMED(DfaEdge, cx, dfa_edges, "scan-edge")`; the three call sites pass `cx`; comments updated.
- S3728's header: names the harness's `-Werror` on the unused `rx_reverse_seed_state` as the vehicle; G4 extension left as PLAN (U2e).
- XPRIO-OUTSIDE: `PcrecBuildSite` header says `pcrec_build_min_dfa` call sites, the `mark_prio` probe is driver-local.
- NCHK-UNCHECKED: one definition at `Nfa.nchk` (checker-list entries; a SPAN pair is two nodes; invariant `nchk != 0` iff some state is N_CHK; assert comes with the first writer, U2b).
- LOOK-KEY-UNREAD: dfamemo.c header says `Nfa.look` is keyed but unread, a defensive tag, with the time-only cost; key member kept.
- CAP-NARROWED: `pcrec_build_site_cap`'s trailing return is now `pcrec_ctx_fail` (internal error).
- COMMENTS-AHEAD: `N_CHK` and the bypass comment marked "U2 later stage"; mark_distances' copy comment corrected; `mark/side/pol` fields note the `(CaseMark)` cast.
- S890's header: records that the plant is LOUD (`mark_prio found no tie`), also at BASE.
- ROWS-VS-DESIGN hunk (docs/design/graph_form.md 3.1): `attempt` row added (GOTO cap 10,000); collapsed-prefilter and VM-prefilter rows MANDATORY like BASE; a note that the shared object's split / `look=` trace is PLAN (U2f).

## GATES

Done in the lane: `make` builds; `make strict` GREEN; `python3 scripts/m6read_check_sab_anchors.py` GREEN (all runner plants apply, 39 twins equal; the anchored text of S3728/S890 is unchanged, headers only); cli test cases above GREEN. OWED (queued): sweep1 and sweep2 identity vs f979cbfbd, mech rows, make test, strict through the queue.

## CLOUD RUNS

`cloud/main/test/gfu2fix-2558c92` at 2558c92fe, owner main, kind test; proven by `git ls-remote origin 'refs/heads/cloud/main/*/gfu2fix*'`. Verdict arrives via queuewatch.
