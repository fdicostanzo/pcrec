# u2e2b6fix — r175 fixes on U2e-2 step 6 (lane u2e2b6fix, opus, 2026-12-05)

Branch `lane/u2e2b6fix`, cut from `lane/u2e2b6` 56f0cfb82. Review: `docs/dev/reviews/2026-12-05-r175-u2e2b6.md`,
Manager rulings 2 (FIX-NOW) and 3 (PLAN rows). Build go: owner 2026-12-04, "u2e2-build: go". No default byte moves
by construction (every change is reached only on a `resolves` machine, which only the `--harness=product` lever
builds); the default identity sweep is queued (`432-u2e2b6fix-sweep`).

## Premise test

On the unmodified branch (56f0cfb82, built in the worktree before any edit):

    $ build/pcrec-harness --harness=product --features all -p rx -o p.c --pattern 'c$|\Z\w(?<=\nb)$'
    pcrec: internal error: a reverse machine's EDGE accept carries a distance on a non-distance value kind (src/gen/emit_dfa.c, emit_edge_table) (pattern offset 0)

(the same refusal for `c|\z\w+(?<=[^a]b)` and `(?m)(?<=\n[ab])$[ab]+?`), and

    $ PCREC=build/pcrec-harness LOOK_FLAGS=--harness=product bash tests/lookaround/run_lookaround_diff.sh
    FAIL: §7 (?<=a{1,254}b) on 20000 bytes of 'a': 'nomatch', wanted the giveup class (libpcre2: nomatch; never 'giveup -3', PCREC_ERR_FRAMES)
    checks passed: 10
    checks failed: 1

Both premises hold.

## Answers fix

ANSWERS-2 + ANSWERS-1 + STRUCTURE-2, one fix (commit ab5a5a943).

**Which side was wrong** (decided before any change, from the reverse machine's state listing, a temporary dump
removed before the commit). `c$|\Z\w(?<=\nb)$`'s reverse machine (8 states, `dist_accepts` 0): the only states with an
edge cell above 1 are 6 and 7 (cell 2), reached only from state 2 (and its twin 5); state 2 is the EOL view of state
3, which is entered from state 0 on a NON-newline class, so the EOL view at that position is never taken: no run
reads 2, 5, 6 or 7. `dist_accept_walk` (the fact's walk) marks exactly those four unread. `c|\z\w+(?<=[^a]b)`
(states 5, 6, 7, 9) and `(?m)(?<=\n[ab])$[ab]+?` (states 8, 9) are the same shape: `\Z\w`, `\z\w+` and `(?m)$[ab]`
are dead branches. So the GUARD over-refused (its population, every state, was wider than the fact's); the fact is
right, and no STOP rule fired.

**The fix.** ONE population, the views a reverse run reads:

- `src/ir/dfa.c`: the K174 walk becomes `dist_accept_walk(cx, d, reverse, read)`; with `read` non-NULL it marks every
  view it reads and walks to the end. `dist_accept_reachable` is the walk with NULL (unchanged answer);
  `pcrec_dfa_edge_views` exports the marking.
- `PcrecDfaFacts.edge_read` (internal.h): the population, per state, written by `pcrec_build_min_dfa`
  (src/opt/dfamemo.c) on the minimized machine for a reverse `resolves` build (never memoized: checker-bearing), and
  RENUMBERED by the scan-edge pass (src/opt/scanedge.c, beside the seed column; allocated from the arena before the
  pass's heap scratch, so a refusal there strands nothing). Why not recompute at emit time: the first cut did, and
  the scan-edge pass deletes a chain's interior from `tr`, so the walk missed the chain's members and the fold fired
  wrongly: `(?<!ab)c+\d{4}` on `cc1111` answered `1 6` (libpcre2 `0 6`), caught by product_edge.rxt under the lever.
- `src/gen/emit_dfa.c`: `edge_guard` (the refusal, now reading `state_cell_edge`, 0 on an unread state) runs in
  `dfa_form_derive` AHEAD of the fold; `fold_edge(f)` skips unread states; the edge table's cells are
  `state_cell_edge(f, i)`. The per-state table loop's cell function takes the FORM (`StateCellFn(const DfaForm *, int)`)
  so the table and the guard read one cell function; the three table functions moved below `struct DfaForm`
  (verbatim, columns kept). The guard is unreachable by construction now (`dist_accepts` counts the edge over the same
  views); it stays as the agreement check, and it also refuses a resolves form that arrives with no population.
- STRUCTURE-2's latent half (a `tagged` set coinciding with `1 + edge` skipping the guard through the fold) is closed by
  the order: guard first.

**Witnesses.** product_edge.rxt gains the three dead-branch blocks (regenerated from `product_edge.gen.py` by
`tests/lib/p2gen.py`, libpcre2 10.46: 10 -> 13 blocks, 185 cases, default 185/0 and lever
`--harness=product --engine=dfa` 185/0); all three FOLD their edge table (no edge distance is read), so they are
EDGE_FOLDS rows in run_product_emit.sh (19 checks, 0 failed). Answers vs libpcre2 (`kit/mdrv.sh`, every start,
`_match`, find-all): `c$|\Z\w(?<=\nb)$` and `c|\z\w+(?<=[^a]b)` 52,488 cells each, `(?m)(?<=\n[ab])$[ab]+?` 3,841,
auto and `--engine=dfa`, 0 diff. THE GRID (the coordinator's 72 `c$|A B L E` shapes, my lever vs BASE basepe,
alphabet `abc\n`, length 6): on the final build, **72 of 72 compile** (all `RX_DFA_SCAN "rev-end"`) and **0 diff** over 1,102,248 cells (0 pcrec errors); BASE refused 18 of the 72. So 0 refusals where BASE answered and 0 wrong. Table: `$PCREC_TMPDIR/scratch/u2e2b6fix/grid/result.tsv`.

**Sabotage S4300** (the edge cells read every state again): ACTUAL red cells (KEEP=1 plant run at aa546f00d, DETECTED): the three dead-branch blocks do not compile (the edge_guard internal error); product_edge.rxt `passed 138 failed 47 compile failures 3`; `10 of 13 blocks reach`; `edge folds: 1 of 4`.

## Gate 3

COORD-1, the design's gate item 3 (commit 88e813a64). `tests/lookaround/run_lookaround_diff.sh`:

- §7 takes the ENGINE's class: the 20,000-byte worst-case cell wants the give-up class only on a VM artifact; a DFA
  artifact (`RX_ENGINE "dfa"`) answers libpcre2's nomatch.
- §4 is the ANSWER GATE as checkers.md item 3 specifies: every cell of the DEFAULT selection's artifact compared with
  libpcre2 (the verdict, `bref_oracle.py` + `bref_batch.c`, every group span), the `--engine=vm` arm a second
  opinion printed as a counted NOTE; its OWN 40-subject set (the shared 26 plus `ab\n`, `abc\n`, `c\n`, `\n`,
  `ab1111c`, `ab11111111c`, `a12345c`, `a12345cc`, `abcda`, `xxab`, `xba`, a^300, a^300 c, a^300 cc; the shared pin
  and §1/§2 untouched); the population lookahead/captures/quantified/nonatomic_ahead (72) + lookbehind,
  lookbehind_widths, lookbehind_group_alt, startpos (70) + the 14 reverse-pass members = 156 patterns, pinned exactly;
  the eight per-site floors counted on the lever arm's artifacts and pinned two-sided (resolve-twin 11, reverse-min
  11, edge-table 2, primed-forward 41, primed-reverse 3, forward-decode 3, reverse-chain-on-resolves 1,
  by-class-dist 1); and the refusal row (`-e utf8 --ucp '(?<=ab)\bc'` refuses naming the Unicode word set).
- Runs (the file the suite runs, `tests/lookaround/run_lookaround_diff.sh`, at 88e813a64's content):
  `PCREC=build/pcrec-harness LOOK_FLAGS=--harness=product bash tests/lookaround/run_lookaround_diff.sh`: **checks
  passed 13, failed 0** (§4: 156 patterns / 166,764 cells, 0 VM notes); without the lever: **12 passed, 0 failed**
  (same §4 population and cells; the floors line is lever-only). Logs `$PCREC_TMPDIR/scratch/u2e2b6fix/gate_lever2.log`,
  `gate_plain.log`.
- Honest note: the design's item 3 also names the `.rxt` corpus under `RXTFLAGS=--harness=product` (and the d27
  dirs); that is run_product_emit.sh / test-lookaround's job and was not re-run as a whole-corpus lever pass here.

## Cover-entry

GENERAL-1 (commit 925f57002). `cover-entry` is WITNESSED: run_product_emit.sh's DECLINE list gains
`cover-entry|s|xya|0|-|(?<!xy)a` and `cover-entry|s|abc|0|-|(?<!ab)c` (libpcre2: nomatch both; a negative lookbehind
keeps row 0 of the start-index column live). Deletion plant **S4301** (the coordinator's VCOVENT edit, `cc_entry`'s
reader `if (0)`): ACTUAL red cells (DETECTED, prodemit 7 FAIL): both DECLINE cells (`got 2,3`, libpcre2 nomatch), product_prime.rxt `passed 76 failed 4`, and three route moves (DECLINE_REACH `a(?:cc?(?<=xac)|)` takes attempt-start; `c|\z\w+(?<=[^a]b)` no longer folds). The run_product_emit.sh comment that called it unwitnessed is
rewritten; checkers.md (i)'s table row and AS BUILT carry the correction (commit 0266aebe5).

## Checks and docs

- **GENERAL-2** (doc + REACH): run_product_emit.sh `DECLINE_REACH`, the five `a(?:c(?<=xac)|...)` shapes must carry
  `RX_DFA_START "reverse-pass"` (structural: the site is reached and answer-free); deletion plant **S4302** (VLAND's
  edit): ACTUAL red cells (DETECTED, prodemit 5 FAIL): all five DECLINE_REACH rows take `RX_DFA_START "landing"`; no answer cell (none moves). checkers.md (i) corrects the two sentences (the six tries put the lookbehind on
  the lower-priority branch; the assert reads `dfa_needs_seed`/`s1u`/`s1g`, not the start-index column).
- **CHECKS-1**: S4259 `SAB_SUITES="core prodemit"`; header ACTUAL list (DETECTED, core 15 FAIL lines / prodemit 1): `abcd\b|ab(?=cd)` state 7 and `(?<!ab)c\b` state 2 uniformity; product_value.rxt `passed 57 failed 2` (the answer net); "NO ANSWER-LEVEL red" dropped from
  the header and from checkers.md (j) AS BUILT.
- **CHECKS-2**: product_check.c gains the case `(?<!ab)c\b` (on `abc `) and the uniformity pin splits into two `> 0`
  counts (adist-differs 3; edge-only 4, all from the new case); pins 819 -> 833, collide 798 -> 812
  (tests/core/run_core_tests.sh; `make test-core` rc 0). Sabotage **S4303** (VUNIE's edit, `core`): ACTUAL red cells
  (DETECTED): `(?<!ab)c\b: facts: reverse: state 2 accept uniformity` (product_check 832/833, collide 811/812).
- **CHECKS-3**: the DECLINE list is TIED to `decline_rows[]`: the runner reads the table's names from src/ir/dfa.c and
  requires each to be exactly one DECLINE cell site, DECLINE_REACH site or DECLINE_COST site (`landmark`), every
  listed site to be in the table, and the 9 names pinned. Emulated (copies of the runner, deleted after): deleting the
  `pinned` row -> `FAIL: decline tie: decline_rows[] site(s) with no cell, reach or cost row: pinned`; adding a
  `bogus-site` row (an answer-correct cell) -> `FAIL: decline tie: listed site(s) not in decline_rows[]: bogus-site`;
  each `checks failed: 1`.
- **CHECKS-4**: the six headers' ACTUAL red-cell lists, pasted from KEEP=1 plant runs
  (`$PCREC_TMPDIR/scratch/u2e2b6fix/mech2/`): S3999 (120 rev-end fact lines + five decline-set rows; the composed rows now fail to COMPILE in `prime_pool_emit`, not reach a product artifact, so SAB_DESC is corrected), S4251 (RESOLVE reach text + product_edge `passed 141 failed 44`, 4 of 13 reach), S4252 (all four EDGE_FOLDS rows, 0 of 4 fold, 9 of 13 reach), S4253 (+ product_prime `77/3`), S4257 (+ product_value `55/4`), S4258 (+ product_value `47/12`). All twelve rows of that run DETECTED, REACH ok (mech2.log: unexpected 0, undetected 0, unreached 0).
- **STRUCTURE-1**: checkers.md's fold figure now says COMPILE instructions (the run is unchanged).
- Re-anchors: S4252 (`fold_edge(f)`); S4194's header names `edge_guard`; the start-readers census row follows the walk's
  new name (`dist_accept_walk`).
- Local runs: `make strict` clean; `make test-core` rc 0; run_product_emit.sh 21 passed 0 failed (after the CHECKS-3
  and cover-entry rows); m6read_check_sab_anchors.py clean (after re-anchoring S4172/S4192/S4231 to the form-taking `emit_state_table`; my first check read only the runner half). Local sections, final tree: test-core, test-memfn-arch, test-compound, test-lookaround, test-startset, test-rxtsource, test-codegen all rc 0. Fixes found by that run: test-codegen [K35] (the decline tie's sort/comm now under `LC_ALL=C`) and [SABANCHOR] (the three re-anchors); test-rxtsource census re-pinned (+3 blocks / +47 lines, C3_PASS/VERIFIABLE +47, RUNSH +3/+47); test-startset vm_forced manifest's product_edge rows regenerated by `census_s1.py` (+3 movers, 8 shifted by 3 lines).

## Plan rows

Ruling 3's PLAN items are NOTED rows in checkers.md's carried table, each with its trigger (commit 0266aebe5):
LANDING-DELETE-OR-PROVE (GENERAL-2), DECLINE-KIND (GENERAL-3), FOLD-FAMILY / ONE-DECLINE-TABLE / ONE-LEVER (GENERAL-5).

For the manager's plan.md edit (the [CHECKERS] U3 row's prerequisites), one line:

> GENERAL-4 (r175, docs/dev/reviews/2026-12-05-r175-u2e2b6.md): the default-flip walk's seven items (rep 10's moved
> fallback artifact + its instructions:u figure; a size policy; the island refusal wording; rev-end vs unanchored cost
> with a `-fno-rev-end` arm; GENERAL-1/-2 settled first; a public deny + its spec section; the carried rows naming the
> flip) are U3 prerequisites.

ANSWERS-3 (ruling 4, a pcre2-reader question) is not this lane's.

## STATE AT HANDOFF

STATE: delivered, validation OWED. Rulings file `u2e2b6fix_rulings.md`: empty at every checkpoint (last applied: none).

OWED queue jobs (lane tree, niced, `bash -n` and `--dry-run` clean, logs under `$PCREC_TMPDIR/scratch/u2e2b6fix/`):

- `430-u2e2b6fix-test` — make test
- `431-u2e2b6fix-mech` — S4300-S4303, S4252, S4194, S4259, S4251, S3990, S4172, S4192, S4231 in full; REACH_ONLY over 88 rows anchored near an edited hunk (emit_dfa.c tables/fold/guard, dfa.c walk, scanedge.c, dfamemo.c) or whose REACH runs the lever
- `432-u2e2b6fix-sweep` — emit_sweep.py default identity vs lane/u2e2b5pin's binary (a98c2cb8c), 0 movers expected
- `433-u2e2b6fix-axes` — make test-axes
- `434-u2e2b6fix-san` — make asan + make ubsan

Not owed, done: the grid (above), mech2 (12 rows DETECTED), the seven local sections.
