# Lane armbase: K225, no arm of the sabotage matrix detects what the clean tree fails too, 2026-12-23

## Summary

The codegen arm was red for EVERY plant since 961277e98 (2026-08-26). Of the 96 rows that name `codegen`,
83 are truly caught by it and 13 are not; each of the 13 has its verdict below.

**A real compiler property nobody checked (S744).** `RX_DFA_TABLE` must read `"none"` where the artifact has no
numeric transition table (docs/spec/tuning.md 2.13). Under S744 the compiler stamps `"premultiplied"` on 200 corpus
artifacts whose scan is an attempt loop, and no arm of the row saw it. The compiler is right today; now it is checked:
tests/codegen/run_dfa_stamps.sh compares the stamp with the scan in the text on 4,887 artifacts, 841 of them "none".

**Two more arms were red on the clean tree itself**, found by running an inert plant (one comment word) on every arm:

| arm | since | rows whose only arm it is or that lean on it | state |
|---|---|---|---|
| `simdguarded` | 480ac70b9, 2026-10-10 (first another floor, then this one) | S699-S703, S728, S1852, S3170, S3198, S3518 | FIXED: a floor counted for the 1-in-10 sample was applied to the arm's 1-in-40 |
| `n2sample` | 813f43ec8, 2026-10-21 | S668, S689 (their only arm) | OPEN, the kit's: see "Found, not fixed" 1 |

## What was built

- **Clean-tree control** (tests/mech/run_sabotage_matrix.sh). An arm that a plant failed runs once more on the clean
  tree, once per matrix run (`clean_arm_run`, through `clean_baseline`, the one home). Its red counts only where the
  clean run is green; `harness` still compares case keys and `encoding` counts. A red clean arm is named, never a
  detection; with no other arm catching the row the verdict is ANOMALY and the run is red. A self-test of the scoring
  runs at the start of every matrix run.
- **The plant-tree control.** The clean tree cannot show an arm that is red because a tree carries ANY plant. The
  codegen suite's three checks of the sabotage table itself ([SABANCHOR], [REACHARM], [SABAFTER]) are skipped, loudly,
  in a plant tree. S5181 is an inert plant on `codegen` that must stay UNDETECTED.
- **Lister.** scripts/m6read_check_sab_anchors.py lists through tests/lib/list_files.py; so do `run_wreply.sh` and
  `run_product_emit.sh` (plant modes). scripts/summary_lint.py skips its sha checks loudly with no git history.
- **Arm `ctextascii`** for S1620-S1622, whose detector no arm ran.
- **Reach-arm lint** (scripts/check_sab_reach_arms.py) counted a script that is only MENTIONED as run, which hid S4917.
  It now reads running lines. Its selftest was vacuous (any red in a partial copy passed); it reads its own row now.

### The 13 rows the codegen arm did not catch

| row | plants | verdict now |
|---|---|---|
| S744 | a table stamp for a machine the artifact lacks | was blind; caught by the new stamp check, arm `dfastamps` |
| S910 | RX_DFA_SCAN classed as a pattern stamp | blind since it was added (2026-10-12): wrong arm; `dfastamps` |
| S4917 | content row drops the cube order | blind since it was added (2026-12-22): wrong arm; `facts` |
| S1620, S1621 | comment/string escaper | blind since added: wrong arm; `ctextascii`, a designed compile-time catch |
| S1622 | non-ASCII byte in an emitter literal | blind since added: wrong arm; `ctextascii` |
| S4401 | never-match fact scans the whole table | caught by `prodemit`; `codegen` replaced by `dfastamps` |
| S101, S154, S3684 | atomic follow; call trail charge; splice row | caught by other arms (S3684 by `recursion` alone); `codegen` dropped |
| S87, S95, S179 | trail charges; stamped capacity | caught by other arms; the 0 in the codegen column is the row's stated point |

S150, S151, S152: NOW DETECTED since c53face81 (2026-12-22), by the compiler's own refusal "a region's save list was
counted as N slots and holds M", so the expectation is flipped. No wrong ANSWER is shown. S153 stays UNDETECTED.

### Archive tree census

Every `make test` section's scripts that use git were read; the sections below also ran in a `git archive` tree. Red
there and green in the checkout: two. test-codegen (the sabotage-anchor script, K225) and test-doc-lint
(scripts/summary_lint.py, four "sha is not a commit" reds). Both fixed. Green in the archive: test-registry,
test-rxtsource, test-doc-lint, test-plan-lint, test-claudemd-size, test-spec-history, test-spec, test-ci-shards,
test-cloud-population, test-cpset-structure (its git half skips loudly), test-core, test-checkers-d27, test-alloc,
test-memfn-arch, -forms, -reach, -targets, -deleg, -rows. The other sections were not run there; a grep of their
scripts found no git use.

### What the clean runs cost

One clean run per arm that a plant failed, per matrix run. Local, 3 CPUs: codegen 112 s, recursion 164 to 278 s,
kresetdiff 153 s, atomicdiff 108 s, simdguarded 79 s, n2sample 42 s, prodemit 17 s, a harness file 1 to 8 s,
ctextascii 1 s. Estimate, not measured, for the cloud: a mech shard (about 23 rows, a median of 19 distinct arms) pays
a median of 2,576 s of single-row time (285 to 4,412), about half that in wall at two rows at once. That is about as much
again as the rows themselves. Largest arms: compound 974 s, emitsweep 924, clskit 676, anchdiff 551. Not built: the
planner (tests/ci/cloud_units_plan.py) grouping rows by arm, which would pay each arm once instead of once per shard.

### Demos against the wrong version

- Scoring self-test with the old scoring put back: FATAL, reads `1100` six times, rc 2. With the real one: passes.
- Red base, arm `stmtwriter` (a committed extra header breaks its pin, the plant is an inert comment): the old runner
  reads DETECTED, rc 0; the new one names the arm, ANOMALY, rc 1. Healthy tree: S1840, S1841 read DETECTED.
- Inert plant on every arm (126): the old codegen arm red; `simdguarded` and `n2sample` red and named clean-tree-red;
  all others green or skipped for a stated reason (`recidentity`: no git history; `g2n`: host; two retired; `asan` is no
  arm). S5181 keeps `codegen` only: all arms cost about 4 CPU hours.
- Stamp check: 1 fail under S744, 0 on the clean compiler. Reach-arm lint: with the old rule two of its three controls
  read NOT RED; S4917 on its old arm is flagged by the new rule alone.

## Found, not fixed

1. **`n2sample` is red on main (the kit's).** tests/memfn/run_n2_sample.sh in a clean checkout: census rc 5,
   would_decline 132 (rows E-func and A-parked are asked and then declined by their contract). Red since 813f43ec8
   (2026-10-21; then with census rc 4). It has no make target, so nothing showed it. Until the kit rules whether the rows or
   the census is wrong, S668 and S689 have no working detector and read ANOMALY, which turns a mech run holding them red.
2. `make test-memfn-guarded` at its default sample was not run here; only the arm's 1-in-40 form was.

## K225, closing text for docs/dev/known_issues.md (main places it)

> **FIXED 2026-12-23 (lane armbase, S5181).** SINCE 961277e98 (2026-08-26): [SABANCHOR] asks whether each row's anchor is
> in the tree, and a plant removes its own row's anchor, so the codegen arm was red for every plant. The missing `.git`
> (6d804513b, 2026-11-24) was a second cause. FIX, both halves of the class: the script and its siblings list through the
> shared lister; the matrix counts an arm's red only where the clean tree passes that arm; and the codegen suite's checks
> of the sabotage table itself do not run in a plant tree. The inert plant ran once on every arm: codegen was the only one
> red because of a plant; `simdguarded` and `n2sample` were red on the clean tree. S5181 keeps it standing for `codegen`.
> Of 96 rows, 83 are caught by codegen, 7 by another arm of theirs, 5 named an arm that never ran their detector, and S744 had no
> detector at all (`RX_DFA_TABLE` unchecked) and has one now. OPEN with the kit: `n2sample` (S668, S689).

## Checks run

Exit codes read directly. make strict, test-codegen (23/23 scripts), test-registry, test-gentimeout, test-doc-lint,
test-spec-history, test-claudemd-size, test-cloud-population, test-ci-shards, cloud-check: rc 0.
scripts/m6read_check_sab_anchors.py: rc 0 in the checkout and in an archive tree of the tip. No full `make test` (brief);
it is dispatched to the cloud.

Matrix: the 96 codegen rows, codegen arm only, at a90974e84. At 48a3405f2, whole rows, 26 of them (every row this lane
touched and the ten `simdguarded` rows): 23 DETECTED (S1620, S1621 as designed compile catches), S5181 UNDETECTED as
expected, S668 and S689 ANOMALY (finding 1), hence rc 1. S744 dfastamps 1 fail, S910 2, S4917 facts 1, S4401 dfastamps 3.

## STATE AT HANDOFF

Done; branch lane/armbase. No ruling was filed (armbase_rulings.md holds its header only). S5182 to S5190 unused.
Every matrix run holding S668 or S689 is red until finding 1 is settled. No src/ or memfn/ file changed; tests/memfn
changed in two scripts (the lister, one scaled floor), which the kit should see.
