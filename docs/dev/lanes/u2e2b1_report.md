# Lane u2e2b1 report: U2e-2 build step 1 (step-0 residue, binding checks, remodels R2-R10)

Lane u2e2b1 (opus), 2026-12-04. Branch lane/u2e2b1, based on lane/rxtcomp2 80216055a (main plus the K172 and K175 fixes), with lane/u2e2rev2 merged in. Design of record: docs/design/checkers.md, "U2e-2: the emitter (REVISION 7)". Reviews r167 and r168 (closure r168b).

Every remodel is DEFAULT byte-identical: there is no abi bump, and the emit spot vs the base shows 0 movers at every commit. The lane STOPPED before the first emitter commit, (a) PRIME.

## Premise test

The premise was: `product_check 'ab(?=cd)$|abcd' abcd` prints the dist_accepts FAIL on the branch before the K174 fix. Expected true. It is TRUE: the FAIL printed on the base before 878e59b98.

The mechanism: the only nonzero-adist view is search state 8 (accept, adist 2). State 8 is reached only as 2 -c-> 6 -d-> 8, and state 2 is reached only as state 4's EOL VIEW. An EOL view is taken only at position n-1 and is then stepped by the `\n`, so 2's `c` edge is dead in every run.

Finding, recorded but not acted on (answer-free): the same pattern shows that `primed` over-approximates. The fact is computed per state, not per run.

## Step 0 residue

- **K174 FIXED** (878e59b98). Both causes are fixed:
  - (1) `dist_accepts` is now a RUN fact: dfa.c `dist_accept_reachable` uses view-aware reachability.
  - (2) product_check now states its sampling bound for `primed` and `dist_accepts` (r168b F4). A fact with no evidence becomes a NOTE naming its shortest witness against the pool's longest subject; the unsafe direction stays FAIL.
  - `extras[]` adds one extra subject per case; `x(?=y{300})` gets its 301-byte subject.
  - New plants S3990 and S3991, drilled red. S3840 and S3897 re-anchored.
- **F6** (878e59b98): one helper, `pcrec_look_is_product` (src/parse/ctxnode.c). `product_seen`, and from R10 the island exclusion, both call it.
- **F1**: the runner rule and the REACH rule are written into the design (a4e7b7b10). The runner itself (`tests/lookaround/run_product_emit.sh`) is NOT built: it has no `.rxt` file until (a), so it is the next unit's.
- **F2**: the dead-lever arm is built at R3 (harness_levers_check.py).
- **F3**: the builder-caller census was re-run with `git grep -n 'pcrec_build_nfa('`. The callers match (e2)'s list, and there is no new hit.
- **F4**: see K174 above.
- Census counts at the base:
  - 37 record/decode hits.
  - 111 `s1[ug]\[` reader lines.
  - `last_accept_position = scan_position` appears **11** times in emit_attempt; the design says 10. This needs a reconcile at (a)/(c).

## Binding checks

- K174 (above) was done first. After it, product_check is 0 FAIL in normal, collide and counts modes.
- start_readers: `start_readers_check.py` covers the new readers.
  - R7's column read: `colreads` must be exactly 1, and the site floor is 9.
  - The `start_pinned_applies` row is now `s0,s1u`.
  - S3952 re-aimed; new plant S4002.
- The reverse scan-edge arm in product_check landed WITH R8, as the brief required.

## Remodels by id

| id | commit | what | plants (each drilled red) |
|---|---|---|---|
| R2 | 227c81e91 | The `attempt-look` admission row, plus ONE WHY WALK after the analyses loop. `product-unemitted` keeps its own WHY until (f). run_core: 11 shapes x 2 engines, byte-identical lever vs default. | (identity section) |
| R3 | d2d857046 | `src/core/harness_levers.def`, one row per `PcrecHarnessOptions` member. `product-emit` lever. cli parses through one X-macro loop. `harness_levers_check.py` checks the bijection, the kinds and the dead-lever arm, with 3 self-test plants. | S3992-S3994; 8 rows re-anchored |
| R4 | 7d664ebdf, 31edbaa58 | `pcrec_nfa_side_reach`, used by the priming walk and by product_check. New REACH AGREEMENT line (bytes >= characters; floor 4 wider lookbehinds). New CK_UTF8 case `(?<=é)c`. | S3995, S3996; S3907 re-anchored |
| R5 | ef73c14ea | Decline facts become SETS (`dfact_rows[]`). New `landmark` site, checked in `pcrec_lmwalk_admits`. `revend_build_one(..., accepted)` replaces lmwalk's hand conjunct. | S3997-S4000 (S3999 is COMPOSED: the conjunct removed alone stays green, as designed); S3889 re-anchored |
| R6 | 600cb0cce | `acc_value_kinds[]` {tagged, plain} with the cell/accv columns. | S4001; S881, S887 re-anchored |
| R7 | e49beccdb | `cand_rows[]` `.decline` column {site, role}, read by ONE call in cand_select. New DFACT_TAGGED; cover-accept = DIST_ACCEPTS or TAGGED. | S4002; S3952 re-aimed; S768, S3891 re-anchored |
| R8 | c240ba4b1 | The `same_shape` twin conjunct. product_check's reverse simulator gains the scan-edge arm (phase floor `from`/`lo`; an early stop leaves the HEAD). The pass now runs on `rd`. Four cases added: `(?<=ab)\d{4,8}c`, `(?<=ab)c+\d{4}`, `(?<!ab)c+\d{4}`, `(?<=a\d{5})c+`. | S4003 (4 reverse@from red, including `a\d{5}` 111 of 257, E-14's figure); S4004 (13 lines red) |
| R9 | 3a115bf1f, 6e3f84670 | DfaDir's `bound` column. `at_bound`/`scan_more` become templates, formatted once by `dfa_form_derive`, and the five readers read the form's strings. DfaDir stays FIVE. The `reverse_floor` pick is (b)'s and is NOT built here. | S4005 (artifacts do not compile); S72, S73, S615 re-anchored |
| R10 | 05361b545, af44607ce | `forces_island` reads a declared first-match exclusion list {start anchor, product}. Under both levers, `(?<=ab)\bc -e utf8 --ucp` is refused by name. The default refusal text is pinned, and a product-free island is unchanged. | S4006 (reaches `char-step`, E-13); S3685 re-anchored and re-drilled (it yields the internal error instead of the clean refusal) |

Pins: PRODUCT_CHECK_PASS/NOTE went 746/71 (K174), then 748/71 (R4), then 791/80 (R8). COLLIDE went 726, then 727, then 770 (NOTE 80). Counts mode: 11 passed.

## Gates

- make strict: clean at every commit.
- Emit spot vs the base (795 patterns x 3 flag sets + `--list-axes`): **0 diffs at every commit**, R2 through R10.
- product_check, final tree: normal 791 passed, 0 failed; collide 770/0; counts 11/0.
- test-core: green at R8 and R10. It includes start_readers, harness_levers, the scratch-builder/scope checks, the attempt-look identity section, the decline-set section and the island-exclusion rows.
- test-registry: green (R3). The final-tree run is listed under STATE AT HANDOFF.
- test-codegen: the R7 tree was red on two BASE issues, reported here and not fixed:
  - [K37] `S3985_part_compile_drops_defs.sh` calls `pcrec_run` without sourcing `gen_timeout.sh`. It came from rxtcomp2's 24e34cda1.
  - [SABANCHOR] S3654 SITE 2 is stale in src/core/compound.c (from the base).
  - S768 and S3891 were stale from this lane and were fixed.
- Sabotage anchors: `m6read_check_sab_anchors.py` shows only the base S3654 stale.
- perf, compile `instructions:u`, least of 3, base vs final: all within 1%.

  | pattern | change |
  |---|---|
  | `a{1,4200}` | +0.112% |
  | `(?:(?:(?:a\|b)+c)+d)+e` | +0.072% |
  | `(?:(?:a+)+b)+c` | +0.098% |
  | `(?:(?:(?:a*)*b)*c)*` | +0.282% |
  | `(\w+\s+){3,8}\d` | +0.069% |
  | `[a-z]+@[a-z]+\.(com\|org)` | +0.062% |

- Every new plant (S3990-S4006) was drilled red in scratch, listed per remodel above.

## Next unit

Emitter commit **(a) PRIME** (checkers.md (a)): `prime_pool_emit`, the pooled priming table read through the `primed` AXIS D row, together with F1's runner `tests/lookaround/run_product_emit.sh` and (a)'s own oracle-verified `.rxt` file under both levers (gate item 3a).

Two items to reconcile there:
- emit_attempt's 11 `last_accept_position = scan_position` sites (the design says 10).
- The `primed` per-state over-approximation noted in the Premise test.

## STATE AT HANDOFF

- STATE: done (step 1). The lane stopped before the first emitter commit, as the brief required. HEAD is af44607ce on lane/u2e2b1.
- Rulings file `docs/dev/lanes/u2e2b1_rulings.md`: empty at every checkpoint. Last ruling: none.
- OWED queue jobs, queued, not awaited:
  - `270-u2e2b1-test` (make test).
  - `271-u2e2b1-mech`: S3990-S4006; the re-anchored rows S3840 S3897 S1080 S126 S3286 S3302 S3312 S3895 S3898 S3953 S3907 S3889 S881 S887 S3952 S768 S3891 S72 S73 S615 S3685; plus S3797 S3798 S71.
  - `272-u2e2b1-sweep`: emit sweep `--ref main`, streams including facts. DECLARED movers: the K175 `.rxt` composition (compound) artifacts only.
- Final-tree (af44607ce) gates: test-registry GREEN. test-codegen RED on exactly the two BASE failures, and no others (2 FAIL lines): [K37] S3985 does not source gen_timeout.sh, and [SABANCHOR] S3654 SITE 2. The queued `270-u2e2b1-test` will therefore read red at test-codegen until rxtcomp2's owner fixes those two rows. Logs: scratch `codegen_final.log`, `registry_final.log`.
- Out-of-scope bugs filed: none new. The two base issues (S3985's K37 and S3654's stale anchor) are reported above for the rxtcomp2 owner.
- Scratch, not committed: `$PCREC_TMPDIR/scratch/u2e2b1/`. It holds the base tree `ref/`, `drill.py`, `spot.sh`, `perf/run.sh` and the job scripts in `jobs/`.
