# l2build — span_arms L2 (AHEAD) with [REQ-CAND-STRUCT] first

Lane l2build (opus, 2026-12-01), branch lane/l2build cut from main ce2f1b7ef. Design of record:
docs/design/span_arms.md §14.4 L2 (rev 3.7, this lane's commit 0; an AS BUILT note added in the feature).

## STATE AT HANDOFF

- Branch tip: the commit carrying this report; the code under test is 752929fb4, and this report adds only
  docs. Last ruling applied: R-1 (D27: the cell was not created; "D27 author:
  chartered by the manager after delivery", not done).

OWED: none

- Every gate below was read green on the tip's code (GATES). Cloud runs were dispatched as the
  last act (CLOUD RUNS); their verdicts are the manager's to read.
- abi: none (no emitted scaffolding moved; the identity gate's non-movers are byte-identical).
- Commit list (main..TIP): ae2233c50 (0) design text; 8c686dbd0 (1) [REQ-CAND-STRUCT] remodel; 4084ac6ef,
  6698387f3, d76bf8775, e93228766, 07eacbe06, 752929fb4 (2) the feature as WIP commits (code; spec and
  census; tests and plants; the AS BUILT note; re-pins); then this report. The manager may squash (2) at landing.

## WHAT LANDED

(0) **Design text** ae2233c50: review r132's eleven FIX-NOW items applied to span_arms §14.4 L2, each marked
`[r132 ID]` (EXTENT-1, ROUTES-2, MODEL-3, COVER-4, SPELL-6, SHARDS-9, AHEADHI-10, POP-11, CITES-12,
RESTATE-13, MECHRUN-14); status rev 3.7, "L2 IN BUILD".

(1) **[REQ-CAND-STRUCT]** 8c686dbd0 (answer- and byte-identical, its own commit): the run candidate is one
record, `RbCand { RbRun run; int lo, hi; }` (src/facts/facts_derive.h). A TOP row's `cand` returns it, its
`displaces(w, best, set, const RbCand *c)` reads it, `rb_top` and `pcrec_req_walk` return it, and facts.c
stores `cons_lo`/`cons_hi` from it, so the extent travels with its run. S3383, S3455 and S3483 were
re-anchored in the same commit.

(2) **L2, the feature** (src/facts/req.c; comment restatements in facts.h, kset.c, emit_dfa.c):
- TOP's AHEAD row (`rb_top_ahead_when`/`rb_top_ahead`/`rb_top_ahead_displaces`): `tail ++ rg` at
  `rn_tail_off(maxw, tail.n)`, or `head ++ rg` at 0 where the root is `all`; extent `[0, min(cons.n, r.n))`.
- BACK's `++ rg` clause: where the root is `all`, BACK's run is `lg ++ head ++ rg` at −lg.n, extent
  `[lg.n, the head's end)`.
- The displaces cells (R-1 of r131): AHEAD displaces iff its K is bounded or `rb_top_landmark_free`; BACK keeps
  `!fwd_reentry || rb_top_landmark_free`. `rb_top_landmark_free` is ONE predicate both cells call (BACK's
  clauses (1)/(2)).
- FORM-11, the build's decision: TOP stays TWO rows (BACK, AHEAD), because K, extent and the displaces cell
  differ by side; one join row would carry a per-side column for each.
- Contract (D80, D-13's L2 row): match_api §6.3.7¶6, tuning §2.28¶1 and §2.41¶8c (a run may extend past the
  match end into a positive lookahead's bytes); facts_listing §4.1.2¶8 (the same, the route-free displacement
  rule, and examples per route).
- src/facts/CLAUDE.md names the two TOP rows and `RbCand`.

**Movers** (census, below): 33 predicted and 44 observed. The 11 beyond the predictions are dead patterns,
explained by the `dead` clause. Examples: `bar(?=baz)` → `barbaz` at 0 by default; `(?<=foo)bar(?=baz)` → `foobarbaz` at −3 under
`--engine=vm` and `-fno-req-handoff`; `(?=abc)` → `abc` at 0 (empty extent); `qz\w*x(?=yz)` keeps `qz` at K 0
(the unbounded `xyz` is refused). Two bench patterns move (`item(?= done)` and its `(*pla:` spelling).

**FINDING, an L1 limit and not L2's:** a COUNTED REPEAT inside a lookahead body states no item terms, so
`a{20}(?=b{20})` lists `a^20` (no AHEAD candidate). W-T2 is therefore spelled with a literal body,
`a{20}(?=b^20)`. Proposed plan row under PLAN ROWS.

**Consequence moves, read and judged sound:**
- 11 dead patterns (`(?=abc)z`, `y(?=ab|cd)z`, ..., and `x(?=[^\x00-\xff])y` under utf8 only) move their
  `req_whole_run` value; the listed why stays `dead` (facts_listing §4.1.3¶4a: a dead run's value is free). No answer can move (they never match).
- Lookahead hybrids that L2 gives a run move their prefilter (`memchr`/`byte-class` → `handoff`), and with it
  `RX_VM_RESEED` (` (?=the)` under utf8: `adaptive` → `adaptive-dense`, read off the new scan). The checks
  that used them as witnesses were re-aimed onto non-movers whose lookahead body is under the run floor
  (CHECKS AND PLANTS).

## GATES

| gate | verdict | evidence |
|---|---|---|
| census (STOP if none) | PROCEED: 33 predicted movers; all 15 §14.4 table rows agree on 4 routes | l2build_evidence/census_twosided.txt (`census_l2.py`, an independent model: L1.flatten + L3.meet_seq_lg over the byte spelling, with the base compiler's facts of the consumed spelling) |
| movers == predicted | 44 observed = 33 predicted + 11 under the `dead` clause; 0 unpredicted, 0 unobserved, 0 row diffs | same file; census_observed_movers.tsv |
| answers vs libpcre2 | GREEN: make test's corpus has 118160 cases, 0 failed (every new block is libpcre2 10.46's); PC-3 green | make test log |
| make strict | GREEN at 07eacbe06; src/, cli/ and lib/ are unchanged from there to 752929fb4 | queue job b202612011409152794925.strict |
| make test | GREEN: VERDICT GREEN, 0 section errors, perfrun class=green | queue job 200-l2build-b202612011505221492421.test at 752929fb4 |
| identity, remodel | GREEN: 8c686dbd0 vs ae2233c50, `== ident_check COMPLETE: 0 unexplained`, 0 movers on every stream | 200-l2build-ident1 |
| identity, feature | GREEN: 752929fb4 vs 8c686dbd0, `== ident_check COMPLETE: 0 unexplained`. 44 facts-stream movers equal the census's 44. Movers appear in c-default, c-vm and facts only; emit-ir, stderr, composition and dumps have 0 | 208-l2build-ident4 |
| D3-FLOOR | GREEN after re-pinning gains only: `D3-FLOOR cells=4 failed_cells=0`, 60 of 60 plants ok. The first run was RED only on gained members and the grown population, with none lost | 205-l2build-d3floor2 (repin 203-l2build-d3repin) |
| named mech rows (MECHRUN-14) | GREEN: 10 + 9 rows, `unexpected 0, undetected 0, unreached 0`; every row DETECTED | b202612011505221492421.mech1 / .mech2 at 752929fb4 |
| abi | none: no scaffolding moved (identity: non-mover artifacts byte-identical) | identity, feature |

## CHECKS AND PLANTS

**New and changed checks:**
- tests/litscan/spanarms.rxt gains 14 answer blocks: 7 patterns, each on the default route and under
  `engine vm`. They are W-L9 `[a-z]?[a-z]a(?=bc)`, REENTRY-2's `[0-9]?xyz(?=abc)`, W-T2a, EMPTY-4 `(?=abc)`
  and `[a-c]?(?=qz)`, DISPLACES-1 `qz\w*x(?=yz)`, and POP-11 `item(*pla: done)`. Every expectation is
  libpcre2 10.46's, at every start offset of every subject
  (docs/dev/lanes/l2build_evidence/gen_l2_blocks.py). The two READYL2-5 comments are restated for L2.
- W-T2 `a{20}(?=b^20)` is in tests/litscan/presence_deny.rxt (gen_presence_deny.py, both routes), so
  tests/memfn/run_presence.sh runs it under `--memfn=no-fd-pres-pick`.
- tests/codegen/run_facts_checks.sh [facts-look] gains about 38 L2 cells: the DISPLACES witnesses per route,
  EMPTY-4, the extent's `req_byte` under vm and noh (with `run_pin` 0:3+3 as an unchanged-value row), the
  pla/`(?*` spellings, and W-T2's whole run. Result: PASS, 106 cells.
- tests/codegen/reqcube_check.py gains WIT row ws4b `bar(?=baz)`. Result: 115 passed.

**Plants**, each verified red by applying it in a scratch build and running its detector:

| id | what it breaks | detector | verified |
|---|---|---|---|
| S3673 | BACK's `++ rg` clause dropped | [facts-look] vm `(?<=foo)bar(?=baz)` run | red |
| S3674 | BACK's extent `hi = r.n` (EXTENT-1) | [facts-look] `req_byte` under vm/noh | red |
| S3675 | AHEAD's cell always true | [facts-look] default `qz\w*x(?=yz)` | red |
| S3676 | AHEAD's bounded disjunct dropped | [facts-look] default `bar(?=baz)` | red |
| S3677 | `!fwd_reentry` given to AHEAD (the vm-route plant) | [facts-look] vm `qz\w*x(?=yz)` | red |
| S3678 | AHEAD's K −1 | spanarms.rxt answers (W-L9) | red, 46 cases |
| S3679 | AHEAD's `hi = r.n` (AHEADHI-10) | reqcube ws4b | red, exactly ws4b |
| S3680 | AHEAD's join keeps the LAST positions | spanarms.rxt answers (W-T2a) + [facts-look] W-T2 | red, 6 cases |
| S3481/S3482/S3483 | re-aimed onto the shared `rb_top_landmark_free` | [facts-look] | red |
| S3455 | re-anchored (`displaces` passed over) | [facts-look] | red |
| S3409 | anchor unchanged; reach checked | spanarms.rxt | red, 110 cases |
| S3413 | reused (`req_byte` past the extent) | reqcube | red |
| S3383 | DELETED (its premise, L3's `rg` at reach 0, is L2's feature); shard table regenerated (`make cloud-reweight KIND=mech`), `tests/ci/cloud_mech_check.sh`: PASS 90 shards / 1448 ids | - | - |

**Re-aimed because L2 moved their witness:**
- ` (?=the)` and `[a-z](?=the)` became `handoff` artifacts. The witnesses moved to ` (?=[a-z][a-z])` and
  `[a-z](?=[a-z][a-z])`, whose lookahead bodies are under the run floor; the stamps and calibration literals
  are unchanged and were checked. Affected: the [OPT-HYB-RESEED] rows in run_codegen_tests.sh,
  cand_oracle_witnesses.tsv (`presence-none`, `adaptive-dense`), and the reaches of S495, S605 and S609.
- S3375's reach now reads L2's `abcabc ++ ab`. Its plant was re-verified red on spanarms.rxt (2 cases).

**Population and REACH checks:**
- A full `REACH_ONLY=1` matrix found 1 unreached row, S3375 (now re-aimed). Every row of this lane reaches
  (checked by hand on the clean tree), and `VALIDATE_ONLY` passes for all 13 new and edited rows.
- SABANCHOR is clean (1448 rows).
- The named-rows mech run (MECHRUN-14) appears in GATES.

**Re-pins, all from make test, each reviewed:**
- rxtsource census: +16 blocks, +1090 lines; C3 PASS +1010, no-python +80.
- Start-set vm manifests: auto +6, forced +12, new blocks only.
- d27_l1 A21k lists `[a-z][a-z]wvz` (the L2 gain; it satisfies the row's rule "run contains 7776; sound in
  every match; not dead").
- D3 census: members gained only (5 to 6 per cell, none lost), re-pinned with `D3FLOOR_REPIN=1`.
- d27_l3: A41, C12 and A73 re-pinned on each config. Each new value meets its claim: A41's vm value is at K −3;
  C12's vm value `foo` at 0 is AHEAD's run, not a join; A73's vm value `abba` at −2 is a join.

## PLAN ROWS

- [L3-CONS-REENTRY]: unchanged, not built. REENTRY-2's argument answers its soundness question in principle
  (span_arms §14.4 L2, r131 PLAN-9); its build, a second search site, still needs its own go.
- [L3-BOUNDED-RUN-REFINE]: AHEAD's `displaces` cell is its first instance (K bounded stands in for "keeps a
  re-entry"). It does not fire: the census finds no loss of DISPLACES-1's shape (`qz\w*x(?=yz)` keeps K 0 on
  every route), and no perf cells were measured.
- [L3-BYTE-LANDMARK-WIN]: not reached by AHEAD (r131 PLAN-9); it stays on its bench trigger.
- [L3-RUN-CAP], [L3-MEET-WIDE], [L3-NESTED-HEAD], [L3-CLASS-ONE]: L2 touches none of these lookbehind shapes.
  Their limits in tests/lookaround/d27_l3/l3d27_limits.tsv still hold (make test-lookaround). The triggers
  stay (a bench pattern reaching the shape).
- [REQ-CAND-STRUCT]: built (8c686dbd0); ready to close at landing.
- [REQ-LOOKAROUND] L2: built on this branch; landing is the manager's.
- PROPOSED new row (an L1 item limit found here): a counted repeat inside a lookahead body states no item
  terms, so `a{20}(?=b{20})` lists `a^20` where `a^20 b^12` is sound. Trigger: a bench pattern with a counted
  lookahead body.
- D27 author: chartered by the manager after delivery (R-1), not done.

## CLOUD RUNS

Dispatched as this lane's last act on the commit carrying this report, which holds 752929fb4's code and adds
only docs, with `scripts/cloudrun --owner main --kind K --name l2build-K --ref <that sha>` for K in test,
mech and axes. The branches are cloud/main/test/l2build-test, cloud/main/mech/l2build-mech and
cloud/main/axes/l2build-axes. Each push was proved with
`git ls-remote origin 'refs/heads/cloud/main/*/l2build*'`. Verdicts reach the owner (main) through
queuewatch as CLOUD-DONE; the lane did not wait.
