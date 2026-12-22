# READYRS: review r277, looklocdes2-design

## Findings

Verdicts. **RM: ready with the listed text fixes** (1, 3, 4, 5, 6). **SPAN: ready with the listed text fixes** (2, 7, 8, 9).
No finding is a wrong answer. "New" means new in rev 2.

### READYRS-1 RM commit (a): the shared walker does not fit req.c's tables as it stands
CONFIRMED by reading; no prototype of commit (a) exists. Severity: maintenance, wrong pick if swapped naively. Unit RM, commit (a).
- `src/core/internal.h:548` `PCREC_FIRST_ROW` takes the LAST row without asking its test, so it needs a fallback row.
- `src/facts/req.c:441` `RB_ROW_SCAN` (uses at 556, 913, 1317, 1524) asks every row, skips restored arms (`arm & w->restored`), and returns the row count when none matches. Its tables have no fallback row.
- Expected: a pure no-mover commit. Observed: a plain swap takes the last row untested, for example the one row of `rr_alt_rows`.
- `internal.h:545`'s own comment calls the req.c form another shape. Register row 19 (`docs/dev/guide/architecture.md:632`) asks for one walker with a fallback policy: LAST-ROW-UNTESTED or NONE.
- The accepted note (`look_locate_arch.md:367`) also says the fallback-row check "comes due with them". The design omits it and does not list a departure. Register row 46 (trigger: next new declared table) is not answered either.
BLOCK: yes, a text fix. Smallest fix: state the walker's two policies, that the restored-arm test moves into the row test, which policy the new choice table uses, that the fallback-row check lands in commit (a), and one line on row 46.

### READYRS-2 SPAN: `test-memfn-deleg` goes red and is not in the reds list
CONFIRMED for the moved facts; the red itself is INFERRED (suite and trace build not run). Severity: design (missed red). Unit SPAN, "Reds". Left from rev 1 (F15).
- `tests/memfn/c10_presence.tsv:61` states `(?<=xy)abc+ DFA_SCAN 3 3 OPTIONAL 0 11 0 11 0`, default flags. `run_deleg_sites.sh` (`c10_pres`) compares it for equality.
- `kit facts N|S4 byte '(?<=xy)abc+'`: N has run `616263`, handoff 0, `run=2:[120]![121]!`. S4 has run `7879616263`, handoff -2, `run=not:k-neg`.
- So runlen goes 3 to 5, head_max and omin 0 to -2, and the run's own context is gone.
- "Reds, from running the suites" is only as wide as `evidence/suites.txt`. Not run on S4 there: test-corpus, test-core, test-prefilter-collapse, test-fallback-table, test-partlayout, test-ucp, test-cand-oracle, every test-memfn-* section, test-axes, mech.
BLOCK: yes, a text fix. Smallest fix: add the row to the reds (old row kept under the new switch, a new default row beside it), and name the suites not run as "not run", to be read at the build.

### READYRS-3 RM: the row trace has no named mechanism
CONFIRMED by reading. Severity: design. Unit RM, tests. New.
- "A harness-only trace prints the row of each choice" is what makes every row name testable. The tree's row trace, `PCREC_CAND_TRACE_REC`, exists only in a separate `-DPCREC_CAND_TRACE` build.
- `tests/codegen/run_facts_checks.sh` has `$PCREC` and `$HBIN` (pcrec-harness) and no trace build.
- A new harness lever needs a `PcrecHarnessOptions` member, a `src/core/harness_levers.def` row and a reader, or `tests/core/harness_levers_check.py` goes red.
BLOCK: yes, a text fix. Smallest fix: name one: a lever (with those three sites) or the trace build (with the suite that makes it).

### READYRS-4 RM: the guard's core check must set the fit, or it cannot fire
CONFIRMED by reading. Severity: test (vacuous). Unit RM, guard. New.
- The guard fires only when a forward scan is expected: `fit.chosen == ENGM_DFA || fit.prefilter`. A zeroed fit has neither.
- `tests/core/product_check.c` is the only core test that seals facts, and it seals E1 only (line 1886). No core test calls the E2 seal.
BLOCK: no, a text fix. Smallest fix: say the check sets `fit.chosen = ENGM_DFA` with an empty forward machine and expects the internal error, with a control where the fit is unset and no error comes.

### READYRS-5 RM: item 2's two fact edges belong to SPAN, and the epoch text needs a word
CONFIRMED by reading. Severity: doc. Unit RM/SPAN, item 2. New.
- Only SPAN's rows read `req_set` (row 9) and `req_set_maxoff` (row 6). RM's rows read neither, so an RM builder adding them declares edges nothing uses.
- The prototype (`evidence/span2.diff`) reads `pf.req_set` in row 9 with no `pf_ask`, and leaves `facts.def` unchanged. Copying it leaves that read undeclared.
- `facts.def` gives REQ_WHOLE_RUN epoch 2 and owner `src/facts/req.c`. After RM the choice is derived in `facts.c`, and the guard refuses it until the forward machine is final.
- Comments naming `fwd_reentry` also go stale: `run_facts_checks.sh:1068,1072`, the headers of S3480, S3484 and S3677, `docs/design/span_arms.md`.
BLOCK: no, a text fix. Smallest fix: assign the edges to SPAN, require a `pf_ask` for both, and list the owner cell and comments.

### READYRS-6 RM: S3677 needs a new AFTER, and the design does not give one
CONFIRMED by reading. Severity: maintenance. Unit RM, sabotage rows. Left from rev 1.
- S3677's planted text uses `!w->fwd_reentry`. RM deletes that field, so the plant stops compiling and no longer tests what it names.
BLOCK: no, a text fix. Smallest fix: give the AFTER text, for example a test of `w->cx->opt->engine == PCREC_ENGINE_VM` (not built here), or retire the row with its reason.

### READYRS-7 SPAN: spec text that goes stale is not all listed
CONFIRMED by reading plus kit rows. Severity: doc. Unit SPAN, spec hunks. Left from rev 1.
- `docs/spec/tuning.md:958` (2.41 para 8a) uses `(?<=foobar)\d*x` to show the start-byte row taking the artifact. On S4 its default artifact re-enters at -6. The design lists this paragraph for TABLE only.
- `docs/spec/facts_listing.md:101` (4.1.2 para 8e) lists `(?<=ab)c+` with `99=2:[97]![98]!`. S4 also lists `run=not:k-neg`.
- `docs/spec/tuning.md` 2.57 para 3a: the rows for `(?<=item )done` (x1.15, x1.28) and `(?<=é)x` (x4.12) were timed on the old artifacts (the second moves only once TABLE serves utf8 rates).
BLOCK: no, a text fix. Smallest fix: add the first two as SPAN hunks, and mark the timed rows as measured before SPAN until the bench re-reads them.

### READYRS-8 SPAN: row `one-run` has no answer witness, and the test table does not say so
CONFIRMED by reasoning on the row. Severity: test. Unit SPAN, witness table. New.
- The row fires when both candidates are the same run, so disabling it can change only the row name, never the C.
BLOCK: no, a text fix. Smallest fix: say "row name only, from the trace". This depends on READYRS-3.

### READYRS-9 SPAN: the opt-in axis sweep's per-switch floors are not mentioned
SUSPECTED. Severity: test. Unit SPAN, registration. New.
- `scripts/emit_sweep.py` `DIFFER_PINS` holds a floor per deny flag, read by `tests/axes/run_arm_floors.sh` under `make test-axes`. The design neither adds one for `-fno-lookbehind-scan` nor says whether existing start-family floors move.
Confirms it: `run_arm_floors.sh` on the build. BLOCK: no. Smallest fix: one line adding the switch's floor and that run to the gate.


## Prior findings

- **F14: fixed.** Each witness was run on S4 and lands on the row the design names, including both halves of row 8. `one-run` is name-only (READYRS-8).
- **F15, SPAN part: fixed in part.** The list matches every suite in `evidence/suites.txt`, but misses `c10_presence.tsv:61` and does not name the suites not run (READYRS-2).
- **F16, all but the no-rate order: fixed.** The registration list matches the files the last such switch touched (7a0a8f4b9); the 317 axis pin is right; S474 and S494 are named; S1707 and S1712 are rightly placed; the negative-K assertion in `pf_emit_handoff` stays. The unlisted sweep floor is READYRS-9.
- **F19, order part: fixed.** The recount on main's tip is a gate. Neither order makes a SPAN test vacuous, given TABLE-first tests use the switch, as the design says.


## PROBED-AND-HELD

Kit runs: 190 of 500 compiles. "S4" is the prototype build, "N" is today's.
- **SPAN witnesses.** All reach their row on S4. Shortest per row: `\B\b` one-run (4 bytes); `(?<=z)ee*` no-restart (9); `(?<=foo)bar` nothing-rarer (10); `((?<=qz)e)\1` holds (12); `(?<=abc)\d` no-landmark under `-fprefilter` (10); `(?<=foobar)\d*x` no-rate under utf8 (15); `(?<=qx)a.{3}x` landmark-out (13). By reasoning, disabling any of these rows or either half of row 8 changes the witness's artifact.
- **RM plants.** Three plants reasoned through: wide run when the walk keeps, `req_restored` dropped, guard reading states only. Each has a cell or stamp witness that goes red (`(?<=foo)bar`, `(?<=qz)x?a:`, `^\B\b`). None was built.
- **"Has a forward scan".** `pcrec_artifact_has_dfa_scan` (`emit_dfa.c:447`) and `pcrec_never_matches` (`kset.c:638`) ask the same boolean. One helper is safe.
- **RM separable from SPAN and TABLE:** yes. Its rows read neither the switch nor the rate table.
- **Sabotage rows.** S3455, S3480, S3484, S474, S494, S3713, S3715 are named with anchors that exist. S3481 to S3483, S1907, S3382 and S3405 keep their anchors. S3482's second witness goes silent under SPAN, but its other cells stay red.
- **Other suites' witnesses.** 32 lookbehind patterns, mostly from mech reach lines, compared N against S4: 1 moved, `(?<=qz)ab`; S3413 reads it only under `--engine=vm`. 27 `landctx_answers.rxt` patterns: 3 moved; S4713 keeps two unmoved witnesses, though its header names a moved one.
- **Blinded rows.** Only A06, A10 and A12 (default route) have spec cells that become false, so "22 of 25" holds.
- **Precheck 5.12l.** The cure described fits the text `emit_req_landmark_move` writes.
- **Register row 23** rides with RM as the note asked.


## Not checked

- No plant was built and no suite run (round rules). READYRS-2's red is inferred from facts, not from the trace.
- The suites named in READYRS-2, on S4: only the witnesses listed above were compared.
- `.rxt` `stamp` directives, `examples/`, and `tests/memfn/memfn_arm.py` beyond two of its patterns (`((?<*a)z)`, `(?<=q.)ab`: unmoved).
- Mech rows were read, not run.
- Whether the measurement script needs a card for the new choice.


## End

CRITIC COMPLETE

