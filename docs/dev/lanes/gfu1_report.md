# gfu1 — [GRAPH-FORM] U1, the lowering-row record (no movers)

Lane gfu1 (opus), 2026-12-01/02, branch `lane/gfu1` cut from main 139ec8a97.
Design of record: `docs/design/graph_form.md` rev 4, §2.1-§2.4 and the U1 row of §6.

## STATE AT HANDOFF

- STATE: delivered. All three brief commits are on the branch, plus one fix commit for two make-test reds; the report is the last commit.
- Rulings applied: none (`gfu1_rulings.md` stayed empty; re-read before each commit and before this report).
- STOP rule: never tripped. No emitted, stamp or diagnostic byte moved, and no answer changed (GATES).
- Cloud runs `test`, `mech` and `axes` are dispatched on the final code tip 90660452f (CLOUD RUNS). Their verdicts reach the owner through queuewatch; this lane does not wait.
- OWED: none

## WHAT LANDED

| commit | what |
|---|---|
| 70766d246 | (1) Register row 19's walker `PCREC_FIRST_ROW(tab, row, test)` (src/core/internal.h): first row whose test holds, else the last row. `pflw_walk`, `st_why_walk` and `pf_admit_walk` were moved onto it. Its plant is S3683. |
| 89171910c | (2) §2.1's table shape, described below. |
| 2eed63495 | (3) Doc riders r137 J1/J2/J3 and r135/J5, described below. |
| 90660452f | Fix for two make-test reds, both in my own additions (GATES). |

Commit (2) in detail:

- **The lookaround lowering table.** `pcrec_look_rows[]` now has:
  - the action record (`LOOK_BUILD_CTX`/`LOOK_BUILD_LOOK`)
  - the evidence struct `PcrecLookEvidence`
  - per-host columns (DFA host, VM host)
  - the mask column, the ONE source of VM_ONLY
  - the CHARACTERS reach column, read through `pcrec_look_reach_chars` at both timings (the port, and `pcrec_lookaround_fix_widths`)
- **Rows.** `ctx-node` and `lookaround` admit. `end-mark` and `product` are present with `applies` NULL: they admit nothing, and `--list-axes` does not list them.
- **Who builds the node.** Every row's action builds its node and writes `u.look.row`. The fallback A_LOOK construction and its stamp moved out of mod_lookaround.c's port into ctxnode.c, and `la_lb_raise` is deleted.
- **The erase.** nfa.c's A_LOOK arm (`nfa_look`) derives the erase from the row (`pcrec_look_erased`). kindrow.def's A_LOOK ERASE cell is now 0.
- **`engine_answer_rows[]`.** Its rows are `splice`, `look-row` and the `stamp` fallback, walked by `PCREC_FIRST_ROW`. It replaces the CALL_SPLICE hand test and the stamp read for A_LOOK. `forces_registry` reads it through `why_of_node`.
- **The 18-row tie.** The lookaround row's mask is tied to registry.c's 18 `pcrec_laport_group` rows by `check_look_row_tie` (registry coverage count 233 → 234).
- **The `attempt-look` analyses row.** It is node_derived, ordered after `captures`, and admits nothing until a checker row exists. Its WHY names the EARLIEST node, and its BOT test `pcrec_bot_node` is shared with `pcrec_nfa_has_bot`.
- **New utfcheck LB cell.** The call-in-lookbehind cell `(?<=x(?&n))b(?<n>ab)` was added (see GATES for why it is a named call).

Commit (3) in detail:

- **J1.** In graph_form.md §1.3, a host `^` PEEKs a span checker started at the SPAN START of "the innermost `A_BOOL` whose host holds p". predmodel.py gets its two-line keyed fix (`peekof`). The U7 cell `/(?:${/^a|b/ & /./}b)+/ & /.+/` (WHOLE `abab` holds, SEARCHED (0, 4)) joins U7's D27 cases. pred_hostcaret.py's population gains r137's six nested/sequential shapes, for 96 programs.
- **J2.** predmodel.py's defaults are now member/scope.
- **J3.** Each driver ends on one `VERDICT` line. The outputs are in `docs/design/graph_form_model/out/u1/`.
- **J5.** §6.3 now lists `--engine=dfa '(a)(?<=ab)c'` → the `--no-captures` advice as a DECLARED U3 mover.

**Choices the manager should know about:**

1. **`product` and `end-mark` are present (the brief) although design §2.4 says "ctx-node and lookaround only".** I followed the brief. Both rows have `applies` NULL, so they admit nothing, `look_row_admits` returns false for them, and the axes dump skips them. The dump is byte-identical.
2. **The utfcheck cell is spelled with a named call, `(?<=x(?&n))b(?<n>ab)`, not the design's `(?<=x(?1))b(ab)`.** check.py's KW config wraps every pattern in a group. That makes `(?1)` a call of the whole pattern, which pcrec refuses as unbounded, and this was the make-test red. libpcre2 10.46 gives MAXLOOKBEHIND 3 for the new spelling. The design text (§2.1, §2.4, the U1 row) still shows the numbered spelling; the manager may want to update it.
3. **S126 and S1640 were re-aimed, not retired.**
   - S126 now plants "the `lookaround` row's mask column reads ANY", the failable `look-row` form in §2.4.
   - S1640 now plants the erase helper `pcrec_look_erased`.
   - Both carry a `[GRAPH-FORM] U1` header line.
4. **S342's intent changed.** The denial check moved into `look_row_admits`, so the plant now makes the row ignore its deny bit. The route manifest detects it.
5. **The design's two corpus cells are fed to the gate by `--patterns-file`, not added to the `.rxt` corpus.** The cells are the call-in-lookbehind cell and `(*UCP)^\bfoo`. The patterns file is `$PCREC_TMPDIR/scratch/gfu1/w.txt` (43 witnesses), compiled at both bases. The refusal is also pinned by the reject table, and the LB cell by utfcheck.

**Premise test: the declared-table walkers, by shape.**

| shape | table | walker | call sites |
|---|---|---|---|
| first-match with fallback (row 19's shape, now `PCREC_FIRST_ROW`) | `pflw_rows` | `pflw_walk` | compile.c, prefilter-language selection |
| first-match with fallback | `st_whys` | `st_why_walk` | compile.c, `cx.size_term_why` |
| first-match with fallback | `pf_admits` | `pf_admit_walk` | select_engine.c, prefilter admission |
| first-match with fallback | `engine_answer_rows` | `engine_answer` | select_engine.c `earliest_dfa_excluding`, `forces_registry` |
| first-match with fallback | `pcrec_look_rows` | `pcrec_look_lower` | ctxnode.c, from mod_lookaround.c's port |
| keyed lookup with fallback (by `act`, not a predicate) | `fit_rungs` | `fit_rung_of` | compile.c; NOT moved: a primary-key lookup, not row 19's shape |
| first-match, no fallback (NULL) | `ns_reserved` | inline loop | compile.c namespace refusal; not row 19's shape |
| all rows, ANDed (WHY first-wins) | `analyses` | the selection loop | select_engine.c; not first-match |

**What register row 19 should say at landing:** "DONE at [GRAPH-FORM] U1 (lane gfu1): `PCREC_FIRST_ROW` (src/core/internal.h) is the one first-row walker. `pflw_walk`, `st_why_walk` and `pf_admit_walk` were moved onto it byte-identically, and the new `engine_answer_rows[]` and `pcrec_look_rows[]` are walked by it. Plant S3683. `fit_rung_of` (a keyed lookup) and `ns_reserved` (no fallback) are other shapes and stay hand-written."

## GATES

| gate | result | where |
|---|---|---|
| make strict | clean at 90660452f (also queue job 210 at 2eed63495) | local; boxqueue |
| make test | GREEN at 90660452f: 0 `*** [test-…] Error` lines, wall 2,994 s (perfrun row `gfu1-test`, marked contaminated=YES for load) | boxqueue job 227, batch b202612012330293715541 |
| emit_sweep, default arm, REF = 139ec8a97 build, corpus + 43 witnesses | GREEN, DONE rc=0: 22 streams, every one movers=0 asymmetric=0; movers.tsv is the header only; argv population 7,642, composition 468 files / 88 artifacts | job 225 |
| emit_sweep, `--extra=--no-captures --no-differ-floor`, same REF | GREEN, DONE rc=0: 20 streams, every one movers=0 asymmetric=0; movers.tsv is the header only | job 226 |
| composition stream under `--no-captures` | movers=0 over 468 files (job 212). The run's rc=1 is the DELIVER witness alone, and a control of base against base fails it identically, because `--no-captures` strips the cross-group SET-pair. That is why job 226 omits this stream. | job 212; `$PCREC_TMPDIR/scratch/gfu1/ctl.log` |
| stamps and diagnostics byte-identical | inside the sweeps (the stderr and stamp streams: 0 movers); `--list-axes`/`--list-syntax` identical by hand | jobs 225/226 |
| sabotage anchors | `python3 scripts/m6read_check_sab_anchors.py` clean: 1,448 rows, 1,510 sites | local, 90660452f |
| pins | registry coverage 233 → 234 plus manifest needle; S3470 SAB_COUNT 10 → 11; utfcheck transcript re-run (only the 30 cell rows changed) | commits 89171910c, 90660452f |
| abi | no bump; no emitted byte moved | the sweeps |
| make test-axes | not run locally (an unbatched run is hours; RUNS.md); it is the cloud `axes` run below | CLOUD RUNS |

**The first make test was RED; both reds were my own additions, not moved bytes. Fixed in 90660452f.**

1. `test-cpset-structure [5b]`: my new `attempt_look_walk` shared an arm between A_WCLASS and A_CLASS. A_WCLASS now has its own arm, spelled like its sibling walk in select_engine.c, with the same return, so no byte moves.
2. `test-utfcheck`: the KW-config renumbering in choice 2 above.

## CHECKS AND PLANTS

Every row below came back DETECTED, with 0 unexpected, 0 undetected and 0 unreached.

**New plants:**

| id | site | witness / detector |
|---|---|---|
| S3683 | `PCREC_FIRST_ROW` skips its last row | `(a)b` prefilter `hybrid` → `none`; prefilter suite. Run at 70766d246. |
| S3684 | `engine_answer_rows`' `splice` row answers the stamp | `--no-captures '(a)(?1)'` ENGINE dfa → vm |
| S3685 | `forces_island` loses its anchor outcome | `(*UCP)^\bfoo` `-e utf8` rc 1 → compiles; reject/ucp |
| S3686 | the LOOK action does not write `u.look.row` | every lookaround fails loudly; harness lookahead.rxt |
| S3687 | the deferred lookbehind raise is skipped | `(?<=x(?&n))b(?<n>ab)` `rx_VALID_LB 3`; utfcheck |
| S3688 | `look-row` answers ANY | `bar(?=baz)` on `barx`; harness/lookaround |
| S3689 | registry `(?=...)` row displays ANY_ENGINE (S126's old mutation) | `check_look_row_tie`; registry |

**Re-anchored rows** (sites moved by U1):

- S1157, S1638, S1668, S1669
- S1985, S1986, S1987
- S342 (intent changed, choice 4)
- S3470 (count 11)
- S413, S746
- S126 and S1640 (re-aimed, choice 3)

**Also run because the design lists them:** S128, S338, S339 and S170.

**Runs:**

- mech1 (job 228): 10 rows at 90660452f
- mech2 (job 229): 9 rows at 90660452f
- mech3 (job 216): 4 rows at 2eed63495; the only later code change is the A_WCLASS arm, which none of those four anchors touches
- `VALIDATE_ONLY` passes over all 20 definitions, and every REACH line was checked by hand
- Suites also green locally: registry, utfcheck, cpset-structure

Lookaround-identity, ctxnode and callouts ran inside `make test`.

## CLOUD RUNS

All three were dispatched on **90660452f**, the final CODE tip (sha read from each DONE line). The commits after it are this report and the history-index line only, both docs.

| kind | branch | proof (`git ls-remote origin 'refs/heads/cloud/main/*/gfu1*'`) |
|---|---|---|
| test | cloud/main/test/gfu1-90660452f | 90660452fc889745cab7ffe1cca81078cb3a614c |
| mech | cloud/main/mech/gfu1-90660452f | 90660452fc889745cab7ffe1cca81078cb3a614c |
| axes | cloud/main/axes/gfu1-90660452f | 90660452fc889745cab7ffe1cca81078cb3a614c |

Each line reads `cloudrun: DONE rc=0 pushed 90660452f -> cloud/main/<kind>/gfu1-90660452f owner=main`. The verdicts arrive as CLOUD-DONE to main through queuewatch; this lane does not wait.
