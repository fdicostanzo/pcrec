# u3flip — [CHECKERS] U3 step 4, the lookaround default flip (lane u3flip, opus, 2026-12-13)

Branch `lane/u3flip`, base main b95e667b9. Design: `docs/design/checkers/checkers.md` "U3: the default flip",
"Step 4. THE FLIP". Rulings: `docs/dev/lanes/u3flip_rulings.md` (R-1). Scratch: `$PCREC_TMPDIR/scratch/u3flip/`.

Commits (one merge):

| step | commit | what |
|---|---|---|
| 4a | a5d3b4417 | `t3_product_applies` drops its lever term; the row is on by default at the OLD abi; S3898 inverse plant, S3994 re-aimed; spec hunks |
| 4b | f1f00d1eb | abi 116 -> 117 (D207: the flip's interface items) |
| 4b | 329ac6ac8 | identity gate (A)/(B) self-pinned to f1f00d1eb |
| 4b | 4e95da2a7 | regen_pins.py, run once on the clean 4b tree, `--accept-loss` (38 losses, listed in the commit) |
| 4c | bc59ecf30 | `--harness=product` retired from every reader; the row's lever column and the `product` member deleted |
| 4c | 822f47be7 | the witnesses the flip moved off the VM, re-aimed (found by test-codegen on the 4b tree) |

## Premise test

Each premise of step 4, re-read on the base before building:

1. No lever internal error open (r208 ANSWERS-2's precondition). `python3 -I tests/lookaround/lever_ierr_census.py --bin
   build/pcrec-harness --jobs 16` (under the box lock) printed `== lever_ierr_census DONE patterns=6629 corpus=6227
   compiles=13258 ierr=0 timeout=0`. K185 and K186 are FIXED; K189 is OPEN (a performance cell, not an internal error;
   it is named in §2.57¶3a).
2. The gate to drop is where the design says: `git grep -n t3_product_applies src/` -> src/parse/ctxnode.c, testing
   `LEVER_PRODUCT` through `pcrec_harness_lever_on`.
3. 3d-D was DEFERRED (r207; a58fb237d, 12e099e08), not landed: nothing of it is assumed.
4. Step 0(a) (the D27 re-count before the flip) NEVER RAN. Asked the manager (`step0a-missing`); R-1: proceed, record
   the observed facts below for the separate 0(a) lane, leave tests/checkers_d27/ untouched.

## Step 4a

- src/parse/ctxnode.c: `t3_product_applies` is `pcrec_look_product_body_ok(body)` alone; the deny and the
  `-fprefilter` yield stay the row's own columns (`look_row_admits`), and the size policy declines past the cells
  budget. Row 2's applies text loses "the lever is on" (the one `--list-axes` mover, below).
- At the OLD abi (116), so the sweep below compares programs, not stamps.
- Plants: S3898 is now the INVERSE plant (the gate returns false; witness: run_core_tests.sh's new `default-flip` row,
  `pcrec` default compiles `(?<=ab)c` to RX_ENGINE "dfa"); S3994 (the dead-lever arm) re-aimed at the `no-min-width`
  lever's reader in src/gen/emit_dfa.c, since the `product` row had no reader left; S4423's reach drops the lever.
- harness_levers_check.py carried `product` as a named DEAD-LEVER EXEMPTION from 4a to 4c, red in both directions
  (two plants); 4c deleted the exemption with the row.
- IDENTITY (sweep X): 4a default vs the base `pcrec-harness --harness=product`, streams c-default, c-vm, emit-ir, facts,
  stderr over the corpus: population 8088, movers 0 on every stream, self-check passed. The default IS the lever's
  program as benched (pin 8ebbb8813, ledger b156).
- make test-core green (deny row, default-flip row, harness_levers 7 plants); make strict clean; m6read anchors OK.

## Step 4b

Re-derived under D207 (abi marks the interface). A bump IS owed: the default now emits declarations it never emitted
(`rx_prime_fwd_class/_next/_sync` tables, the `rx_prime_fwd` static function) and the value
`RX_ENGINE_SEL "declined-lookaround-dfa"` on default artifacts (e.g. `(?<=a{40000})x`, `(?<=ab)c{20000}`). No new
stamp NAME (a seven-pattern probe); no comment block appears without `-fcomments`.

- Readers found by grep for 116: `PCREC_ARTIFACT_ABI` (emit_dfa.c), match_api.md §1's guard (three lines), the
  rx_info row and its ¶17 sentence, `ABI_EXPECT` (run_codegen_tests.sh), S693's anchor, abi_changelog.md (new 117
  entry). r175 item 7 (the twin/edge table comments' abi event) rides this bump.
- The identity gate's (A) FILEPIN and (B) ABASEPIN self-pinned to f1f00d1eb (329ac6ac8).
- regen_pins.py ONCE, on a clean checkout of 329ac6ac8 (worktrees/u3flip-4b; a first run on the dirty lane tree was
  discarded: it read 4c's uncommitted .rxt header edits). rxtsource and the two s2 manifests: no change. LOSSES,
  accepted and listed in 4e95da2a7's message: manifest_s3_dfa 58 -> 47 rows (11 lookaround rows whose DFA start
  set moved); the d3 VM-loop census loses 25 members (12 byte, 13 utf8: lookarounds now on the DFA), records
  577 -> 550 (byte) and 731 -> 677 (utf8). Each is the flip moving a lookaround off the VM, not a lost witness.
- `make test-codegen test-registry test-rxtsource` on the 4b tree: registry and rxtsource GREEN; codegen RED on
  the flip's reach losses (VM-lookaround witnesses now compiled to the DFA, a handoff-loop spelling the checker did
  not read, 83 new empty-engine members, S3895's anchor). All fixed in 822f47be7 (Step 4c); codegen is green on
  the 4c tip. 4b alone is therefore red on test-codegen: the step lands as one merge.

## Step 4c

`--harness=product` retired from every reader, found by ID (`LEVER_PRODUCT`), field (`.product`/`->product` on
PcrecHarnessOptions) and spelling (`harness=product`, `"product"` in the .def):

- src: the `PRODUCT` row of src/core/harness_levers.def, the `product : 1` member of PcrecHarnessOptions, and the
  look rows' `lever` column (PcrecLookRow; every row held LEVER_NONE since 4a) with its three cells in ctxnode.c and
  the two test-local rows (tests/core/alloc_check.c, product_check.c). LEVER_NONE stays (the accessor's switch).
- harness_levers_check.py: exemption and its two plants deleted; the duplicate-spelling plant re-aimed `product` ->
  `mfind`; MEMBER_FLOOR 10 -> 9. PASS with 5 plants. S3992 re-anchored to `unsigned mfind : 1;`; S126 to the row
  without the column.
- 59 mech rows: the lever word dropped from SAB_REACH (and from S4022/S4423/S4424's descriptions); each keeps its probe.
- run_fallback_table.sh: the trharn trace witness compiles without the lever; `sel-decllook` is a `default` key.
  run_prefilter_collapse.sh: the ninth route's witness runs on build/pcrec's default, no `EMIT_BIN` override.
- run_axes.sh: the `--harness=product` INTERNAL_ARMS entry retired (the deny job sweeps the same population);
  tests/ci/cloud_axes_shards.tsv loses its row. REFUSAL_PATTERN[-fno-ctx-node] is the island's product exclusion
  text alone (822f47be7; counts and floors under Binding checks).
- FOUND (a vacuous check after 4a): run_decline_pins.py compared `pcrec-harness --harness=product` against
  `pcrec`'s default, a self-comparison once the flip made them one program. Its reference is now the TWIN,
  `pcrec -fno-long-lookaround-dfa`, on the auto and dfa arms (`-fprefilter` keeps `pcrec -fprefilter`); the
  w-size-rung witness likewise. card_decline_cost.sh had the same shape: its reference is now the deny.
- run_lookaround_diff.sh §4's per-site counts were gated on LOOK_FLAGS containing the lever; they now run by default
  (off under `LOOK_FLAGS=-fno-long-lookaround-dfa`).
- opt_werror_sweep.py / run_opt_werror.sh: the `product-*` arms are `deny-*` arms; the reach compile is the default.
  card_plt_self.sh: the second arm is the deny; the `product` witness is `(?<=ab)c` on the default.
- run_product_emit.sh: LEVERS is `--engine=dfa`; the hybrid, state-count and checker-build rows run the default.
- d27_restart/run_lever.sh is the PINNED arm (case count 332, reach floor 15) at the default; test-restart-sweep
  runs the default arm only (the two arms compile one program).
- lever_ierr_census.py, lever_mover_check.py: the default compile; comments, NOTES and CLAUDE.md lines reworded.
- Left as records: d27_restart/AUTHOR_REPORT.md, lever_movers_3db.tsv's provenance line, docs/dev/lanes and
  reviews, design docs, the registry pin history comment, src/ir/dfa.c's measurement comment, and
  src/dump/axes_dump.c's `primed` row text ("reached only under --harness=product until U3": true, and moving it
  would move the `--list-axes` dump). tests/checkers_d27/ untouched (R-1): its gen.py/lib.py still spell the
  lever, so test-checkers-d27 goes red on this branch, as R-1 expects.
- `git grep -l -- harness=product -- src cli lib tests scripts Makefile` after 4c: only records and comments that
  say "until U3 step 4c", plus tests/checkers_d27/ (R-1).
- Reader count: the design said 68 files; the grep found 102 (59 mech rows + 43 others).
- IDENTITY vs 4b (emit_sweep, `docs/dev/lanes/u3flip_evidence/sweeps_4c.sh`, 4b = 329ac6ac8's binaries, 4c =
  bc59ecf30's): default streams c-default, c-vm, emit-ir, facts, emit-ir-auto (four arms), stderr, dumps: 0 movers,
  0 asymmetric, population 8088; `--engine=dfa`, `-e utf8`, `-fno-long-lookaround-dfa`: 0 movers each.
  The sweeps exit 1 on emit_sweep's OWN pinned population floors (not movers): TAG FLOOR emit-ir-auto `yes`
  1554 < 2187, `no-nullable-exact` 156 < 204, `no-fno-prefilter` 1577 < 2211 on BOTH sides (4a's sweep M read
  them on its 4a side only: the flip moved lookarounds out of the VM listings). FOLLOW-UP, named: re-pin
  emit_sweep's VARIANT_PINS (`--variant all --emit-pins`, the block's own procedure) at the landing; no
  make target reads them, every later identity run does.
- Verified on the 4c tip: make strict clean; make test-core green (harness_levers 5 plants); test-lookaround
  green (run_decline_pins on the twin: sites A=14 B=47 C=7 admit=26 yields=47; the product's site counts pinned;
  d27_restart pinned arm 332 cases, 15 reach); test-codegen green after 822f47be7;
  `pcrec-harness --harness=product` is refused as an unknown option.

## Spec hunks

- tuning.md §2.32 row 2 (deny cell, applies cell without the lever), ¶2, ¶3 (the `--engine=dfa` refusal example now
  needs `-fno-ctx-node -fno-long-lookaround-dfa`), ¶5 (under `-fno-ctx-node` the island's product exclusion
  refuses first); §2.57¶2's last sentence; NEW §2.57¶3a "The named slower cells" (anchor `s2-57-p3a`): the four
  predicted cells plus the five accepted 2026-12-13 (lka-verb, lkb-pos x2, end-alt-z-lb under `-fno-rev-end`,
  asr-lb-fixed = K189, OPEN, cited); §2.18¶5 and §2.41¶8a's primed-machine lever clauses.
- registry.md §6¶3b (`primed` reached by the default's checker product) and the `cli_flag` cell (4c: a test-only lever
  is never listed; a row reached by default lists its deny).
- pattern_language.md §7.4¶1: the engines cell stays `vm`; other bodies run on the DFA by default.
- match_api.md: the RX_ENGINE moves (the handoff row and the K<0 note lose the lever) and 4b's abi sentences.
- FOLLOW-UP, NAMED, NOT DONE: the compliance page's lookaround lines (`docs/pcre2_compliance.md`) need a
  `compliance-refresh` run after the landing.

## Binding checks

| check | verdict |
|---|---|
| the look-row plant (S3898 inverse, default-flip row) and 6.3's plants (S3895, S3994, S4022, S4423, S4424, S3992, S126) | witnesses green on the tip; S3895 re-anchored; mech kill run OWED (`main-u3flip-mechbind`) |
| registry_check | green (test-registry, 4b tree); registry.md's cli_flag cell reworded in 4c |
| the ctxnode tests (tests/ucp/run_ctxnode_tests.sh) | OWED (`main-u3flip-ctxnode`) |
| S342 | in `main-u3flip-mechbind`: the denied row admitting erased evidence still fires before row 2 |
| reach witnesses S122-S125, S127, S129-S132, S140 | in `main-u3flip-mechbind` (kill run) and `main-u3flip-reach` |
| m6read anchors | green on the tip (1715 rows, 0 stale) after S3895's re-anchor |
| start_readers_check | green |
| run_axes REFUSAL_PATTERN for -fno-ctx-node | RE-AIMED: the island's product-exclusion text alone (87 of 87); the VM-need text retired (unreached) |
| the floors' rule (half the measured count) | -fno-ctx-node 43 (of 87), --engine=dfa 12370 (of 24740); AXES run green, 0 mismatches |
| make test on the tip | OWED (`main-u3flip-test`); expected red on test-checkers-d27 ONLY (R-1) |

## Observed (for step 0(a)'s comparison)

Facts only, from this lane's runs (R-1). emit_sweep tuples, base b95e667b9 default vs 4a default:

| sweep (tuple) | stream | movers | asymmetric |
|---|---|---|---|
| byte default (M) | c-default | 766 | 0 |
| | c-vm / emit-ir-vm | 767 / 767 | 0 |
| | facts | 807 | 0 |
| | emit-ir-auto / [-fno-prefilter] / [-fno-prefilter-collapse] | 766 / 767 / 766 | 0 |
| | emit-ir-auto[-fprefilter], stderr | 0, 0 | 0 |
| `--engine=dfa` (MD) | c-default | 0 | 765 (every one: base refused, 4a compiles) |
| | stderr | 799 | 0 |
| `-e utf8` (MU) | c-default | 812 | 0 |
| `-fprefilter` base (P) | every stream | 0 | 0 |
| dumps (D) | `--list-axes` | 1 (row 2's applies text) | 0 |

Mover CLASSES (RX_ENGINE/RX_ENGINE_SEL, base -> 4a, per distinct pattern of the c-default movers;
`classify_movers.py`; 588 byte keys = 544 patterns, 630 utf8 keys = 584 patterns):

| class | byte | utf8 |
|---|---|---|
| vm/selected -> dfa/selected | 511 | 544 |
| vm/declined-nullable-default -> dfa/selected | 31 | 35 |
| vm/selected -> vm/declined-lookaround-dfa | 2 | 5 |

run_axes (4c tree): `-fno-ctx-node` 87 documented refusals, all the island's product-exclusion text;
`--engine=dfa` 24740 documented refusals, 0 mismatches; `--engine=vm` 8728 (unchanged).

S122-S140 survivor names: NOT YET READ; the kill run is queued (`main-u3flip-mechbind`, its `== mech run
COMPLETE` trailer names each row's verdict). tests/checkers_d27/ untouched (R-1).

## Carried rows

- PROJECTION-NONMONOTONE: discharged by the decline (manager ruling `projection-clause`): the r161 family declines to
  the twin's artifact at site B in every arm; run_decline_pins.py pins it.
- r175 item 7 (the twin/edge table comments' abi event): rides 4b's bump (117).
- [REACH-PROBE-GAP] (trigger: "the next landing that flips a default"): the lookaround rows re-aimed here keep or gain
  a REACH probe (59 rows keep theirs without the lever; S3898 gains `default-flip`). The full REACH_ONLY sweep over
  every row is owed (below); the row itself (652 rows with no probe) stays open for the manager.
- U3's NOTE prerequisites (plan [CHECKERS]): each discharged before this step (the size policy, the island wording,
  rev-end vs unanchored, LANDING-DELETE-OR-PROVE, the `pinned` assert); nothing left for step 4.
- docs/dev/guide/architecture.md part 3: looked up; the flip opens, closes and rides NO register row (rows 1, 4, 5,
  6c, 15, 19, 23 checked against checkers.md's verdict table: none fires at step 4). The lever column's deletion is a
  simplification with no row. No edit.
- Plan rows: [U3-REBENCH] is unblocked by the landing; [CHECKERS]'s next moves to step 5. Left to the manager.

## Owed runs

| key | what | when |
|---|---|---|
| 100-main-u3flip-ctxnode | tests/ucp/run_ctxnode_tests.sh | queued, no hold |
| 100-main-u3flip-mechbind | mech kill run: S342, S122-S125, S127, S129-S132, S140, S126, S133, S3895, S3898, S3992, S3994, S4022, S4423, S4424 | queued, no hold |
| 100-main-u3flip-reach | REACH_ONLY mech over every row | queued, no hold |
| 100-main-u3flip-test | make test (expected red on test-checkers-d27 only) | queued, no hold (est 110 min; queue was empty at 15:25) |
| 100-main-u3flip-axes | make test-axes | `not-before 2026-12-14T01:00` |
| (in lane) emit_sweep identity runs | 4a: X, M, MD, MU, P, D; 4c: C, CD, CU, CN | DONE, logs under $PCREC_TMPDIR/scratch/u3flip/ |

Follow-ups named, not done: the compliance page's lookaround lines (`compliance-refresh`); emit_sweep's
VARIANT_PINS re-pin; plan rows [CHECKERS] (next = step 5) and [U3-REBENCH] (unblocked); the scratch worktree
`worktrees/u3flip-4b` (detached at 4e95da2a7, wtprune kept it as modified < 120 min: prune it later).

## STATE AT HANDOFF

Branch lane/u3flip, tip = the report commit on 822f47be7 (4a a5d3b4417; 4b f1f00d1eb, 329ac6ac8, 4e95da2a7;
4c bc59ecf30, 822f47be7). Last ruling applied: R-1 (`step0a-missing`). Owed keys: 100-main-u3flip-ctxnode,
100-main-u3flip-mechbind, 100-main-u3flip-reach, 100-main-u3flip-test, 100-main-u3flip-axes (01:00 hold).
Nothing running of mine. No new D/K numbers, no new public flag bit, no S-id from S4518-S4529 used.
