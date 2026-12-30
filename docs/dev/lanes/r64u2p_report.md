# Lane r64u2p — R-64 U2': the walk macro by default

Lane r64u2p (opus), 2026-12-29, on the Mac. Branch lane/memfn-r64u2p, cut from lane/memfn-r64rev4 @ 1c85db268 (origin/main 3a139fb2d plus the rev 4 and 4.1 docs). The design is docs/design/memfn/walk_vector.md rev 4.1 §0. Rulings applied: R-1 to R-4 (docs/dev/lanes/r64u2p_rulings.md).

## Summary

The window search's byte walk (B-walk-table or B-walk) is now written in the DEFAULT output as a file-scope macro, `#define <UP>_MF<h>_WV(<H>s, <H>n, <H>c) T`. Its body T is the walk's own text, and the statement names it as `<UP>_MF<h>_WV(<H>s, <H>n, <H>c) ` with no `;`. `--memfn=no-walk-vector` writes the build before's text, byte for byte. Only U2' was built: no vector function, no bracket, no C18 amendment (those are U3).

- **Code:** de44e34dc is the last src commit. The (B) identity pin is re-pinned to it, with abi 121 unchanged (D207).
- **Token proof:** 606 rows through gcc-16 and clang-21 give 1212 of 1212 streams equal. pcrec-bench is absent on this Mac (0 bench rows).
- **Mac machine-code census:** PASS in all 4 cells at de44e34dc. NEW movers are 0 on 605 compared rows per cell. With U2NOW deciding (R-2), FUNC moves 99/99 rows under gcc-16 -O2/-O3 and 12/12 under clang -O2/-O3, equal by id to U2NOW. U2NOW in turn equals U2's original census by id (R-3: no drop).
- **x86 census:** a committed box job, `300-kit-u2pcensus` (tests/memfn/timing/u2p_census_job.sh). It is main's to queue (R-1), and the sha has been sent.
- **make test CC=gcc-16:** red in 26 sections on the Mac. Each red section is red at base 1c85db268 with the same FAIL lines, by section (Checks run).

## What was built

- **The macro (memfn/src):**
  - `wf_fn_define` writes `#define <WV>(<S>, <N>, <C>) <find text>` through `kit_out`, as plain text, never through a stamp primitive. `wf_fn_call` writes the use.
  - The names come from `wf_name`. The uppercase prefix `mf_art.up` is derived once in `mf_art_begin` (kit.h, compose.c, window_text.c).
  - The macro sits at file scope before the matcher, with no `#undef`. Its parameters carry no parentheses, and its arguments are plain names equal to the parameters.
  - U2's function slot, deny and trace are kept as U2 built them (d0382ee93 plus r411's fixes, ported with `git apply --3way`). U2's function writers (`wf_fn_head`, `wf_fn_sel_head`, `wf_fn_sel_call`) are removed and return at U3.
- **The deny row:** `walk-vector` (options.def, MF_OPT_DENY, MF_L_SCALAR) is U2's row.
  - Its caller line is reworded by its EFFECT (r414 W16): "the window search's byte walk costs about 90 more bytes of source a site, with the same machine code, and those bytes count toward the size caps (a pattern at a cap's edge can change form); denied, the artifact's text is the build before's, byte for byte (its `abi` digits aside), at every setting, level and target".
  - **Deviation from the design:** I dropped the design's "(U3)" SIMD clause from the caller line. It describes a level that is not built (D77).
  - The `--list-axes` memfn floor (registry.md §6¶8b) is 22. U2 raised it when it added the row; U2' adds none.
- **Spec hunks (D80):**
  - registry.md §6¶8a: the walk-vector row now describes the macro, with its 89 bytes (97 for two-digit handles) and the cap-edge sentence. The span-vector and byte-table rows get "the walk macro aside".
  - tuning.md §2.43¶3c (macro, 89/97 bytes), ¶3d and §2.65¶4.
- **Sabotage rows** (ids from the design §0.7):
  - New: S5890 (the use's arguments reordered), S5891 (the cursor argument written as `(C)`) and S5899 (the facts exemption by name alone).
  - Re-aimed: S5665 (its REACH reads `_WV(`) and S5667 (its REACH reads the `#define` line).
  - Withdrawn: S5666, until U3.
- **Census tools** (tests/memfn/timing/, its own CLAUDE.md):
  - u2p_census.py, the two proofs. It has the arms OLD, NEW, FUNC and U2NOW and verdict lines per R-2.
  - u2p_census_job.sh, the x86 job.
  - u2time_lib.py and u2time_pop.tsv, brought over unchanged from lane/memfn-r64u2 d2f59a339.
- **Design erratum:** walk_vector.md §0.4 gets a dated rev-4.1 erratum (R-2), naming the vacuous exclusion, U2NOW, the vacuity guard and the output-path trap.

## The two proofs

**(a) Tokens.** `CC -E -P` of OLD (deny) and NEW (default), split into C tokens, is the same stream on all 606 rows through both gcc-16.2.0 and clang-21.0.0: **1212 of 1212 equal**. The bench leg reads 0 patterns because pcrec-bench is not on this Mac (the verdict line says so). The x86 job reads the box's checkout. FUNC's tokens equal U2NOW's NEW (U2's kit-written function) on 605 of 605 rows: the control's own check.

**(b) Machine code**, per cell (docs/dev/lanes/r64u2p_evidence/census_mac/verdict.txt):

    VERDICT PASS at de44e34dc: Darwin-arm64 gcc-16.2.0 O2 compared 605 >= 605; NEW movers 0; reference U2NOW read 605; FUNC movers 99 >= U2NOW's 99; FUNC set == U2NOW's; bench 0 patterns (pcrec-bench absent: ...)
    VERDICT PASS at de44e34dc: Darwin-arm64 gcc-16.2.0 O3 compared 605 >= 605; NEW movers 0; reference U2NOW read 605; FUNC movers 99 >= U2NOW's 99; FUNC set == U2NOW's; ...
    VERDICT PASS at de44e34dc: Darwin-arm64 clang-21.0.0 O2 compared 605 >= 605; NEW movers 0; reference U2NOW read 605; FUNC movers 12 >= U2NOW's 12; FUNC set == U2NOW's; ...
    VERDICT PASS at de44e34dc: Darwin-arm64 clang-21.0.0 O3 compared 605 >= 605; NEW movers 0; reference U2NOW read 605; FUNC movers 12 >= U2NOW's 12; FUNC set == U2NOW's; ...
    CENSUS COMPLETE PASS cells 4 at de44e34dc

- **U2NOW's mover count against U2's census (R-3):** gcc-16 99/99 against U2's 99/99, and clang 12/12 against 12/12, of 606. INFO-DRIFT reads "equal" by id in all four cells, so there is no drop to explain.
- **The design-literal reading (INFO-LITERAL)** excludes 605 of 605 rows in every cell, so it is vacuous. Every OLD text here differs from U2's bundle's (main's capture_spans store rewrite). The two hash lists in the evidence directory share no line.
- **Found and fixed on the way: the output-path trap.**
  - A Mach-O dylib records its `-o` path as its install name, and the arms were named with different lengths (`<id>.OLD.so` and `<id>.NEW.so` have 3 characters, `<id>.FUNC.so` has 4). When the path crossed a padding boundary, clang's data layout moved by 8 bytes, so FUNC "moved" in one run directory and not in another, from the same source.
  - NEW against OLD was never affected, because those two names are the same length.
  - Every arm is now `<cell>/<letter>/<id>.so`, with one constant Darwin install name. Two runs in different directories gave byte-identical rows, tokens and census.
- **Why the deciding reference changed:** the design-literal exclusion would have passed checks 3 and 4 over empty sets. I asked (`census-exclusion-vacuous`), and R-2 ruled U2NOW the reference, with the vacuity guard. This is the one place the census departs from §0.4 as written. It is now §0.4's erratum.
- **Committed:** the census script (tests/memfn/timing/u2p_census.py at 7b3dc0f6b) and its output. Run 4 is committed. Run 3 was identical, from the tool before the bench-absent wording.

## Readers and pins

Every reader was found by grep (§0.7, items 1-15). None could not be re-aimed.

**Moved (11):**
1. The (B) pin `FILEPIN`/`ABASEPIN` (tests/codegen/run_recursion_identity.sh), now de44e34dc, abi 121.
2. wrap_shape_check.py's `wv_shape`, re-spelled as the literal declared shape (define line cut, use replaced by its body, leftover `_MF\d+_WV` reds), with FLOORS 407/120 → **411/122**.
3. span_vector_identity.py's walk-vector `FLOORS_BY_FORM`, → 411/122.
4. emit_sweep.py `DIFFER_PINS`, → 411/122. Measured by the one-binary arm: byte and utf8, c-vm 0, no stamp moves.
5. memfn_arm.py `MEMFN_CLASS` walk-vector, → 411/122 at both layers. Measured with `--measure`.
6. g2_win_gen.c `wv_body` takes the first `#define <UP>_MF<h>_WV(` line. Its floors are kept: e-find walk 395 against floor 103.
7. run_codegen_tests.sh `gensc`, by the same rule: the first `#define RX_MF<h>_WV(` line.
8. The size figures in registry.md and tuning.md: +89 bytes, +97 for two-digit handles.
9. run_facts_checks.sh §5. The exemption goes by the function-like name pattern `^#define [A-Z_][A-Z0-9_]*_MF[0-9]+_WV[(]`. Its in-script control is a value stamp `RX_MF7_WV 3`, which is compared (`[facts-decisions-control]`).
10. tests/ci/cloud_mech_shards.tsv, regenerated with the brief's command: S5667→7, S5665→8, S5899→69, S5890→91, S5891→96, and S5666's line gone.
11. tests/ci/cloud_axes_shards.tsv gets `--memfn=no-walk-vector` on shard 1.

All the floors moved for one reason: the corpus grew since U2's tree (6297 → 6739 byte compiled patterns). The slot predicate is unchanged.

**Checked, no move (5):**
- decider_census: 122 passed, 0 failed.
- `code_undef_live`'s inline-C population: **0**. A logging PCREC wrapper ran test-code and test-callouts (220 artifacts). The one artifact that holds the macro is `\d\d`, a plain pattern with no inline C.
- Form hashes and cards: they ride test-memfn-finder in make test.
- partlayout §6 and captures/split_check: they ride make test.
- S5751 and S5752: their BEFOREs still apply.

**Pins:** D207 (B) self-pin, no abi step. The text-length pins are whatever make test finds (Checks run).

**Sabotage, verified locally.** For each row, BEFORE applies, and REACH was run on both the clean and the planted compiler (docs/dev/lanes/r64u2p_evidence/sab_reach.txt):

| row | REACH, clean | REACH, plant | witness through the plant |
|---|---|---|---|
| S5665 | `DENY-HONOURED` | `DENY-IGNORED` | memfn_arm: "WITNESS `\d{8}` did not differ under the deny" |
| S5667 | `WALK-TABLE-BODY` | `NO-WALK-TABLE-BODY` | wrap_shape_check: 11 FAILs |
| S5890 | `WV-USE-IN-ORDER` | `NO-...` | wrap_shape_check: 40 FAILs ("not one use per defined site") |
| S5891 | `WV-USE-PLAIN` | `NO-...` | wrap_shape_check: 40 FAILs |
| S5899 | 1 | 0 | `[facts-decisions-control]` red |

`VALIDATE_ONLY` gives 5 of 5 definitions valid. m6read_check_sab_anchors and the `check_sab_reach_arms --selftest` are green. This lane does not run them through the matrix: more than three rows go to ONE cloud mechrows run, and that run is main's.

## Checks run

On the Mac, with CC=gcc-16 throughout:
- **Build:** `make` and `make strict` are clean.
- **Doc lints:** `make -s test-plan-lint` 11/0, `make -s test-spec-history` 2/0, `summary_lint --drift` rc=0.
- **Cloud tables:** `tests/ci/cloud_population.sh` holds every population (axes 20 shards / 146 jobs).
- **Sweeps:** the emit_sweep one-binary arm ran with `PCREC_BOXLOCK=0 --jobs 4`, and `memfn_arm --measure` with `--jobs 6`. The full wrap shape check is 18/0 (411/122).
- **g2win:** the tip and the base (1c85db268 export) each give 31821 passed and the same 2 failures, "floor default loops report: 5 < 7" and "floor head 64 loops report: 5 < 7". Both are pre-existing, as the brief said.
- **Code and callouts:** test-code is 135/4 and test-callouts 98/1, the same failures at base. Three are arm64 or callout reads that are x86-only, plus one list-callouts diff and the req_set_maxoff fact.
- **make test CC=gcc-16** (FILE lock held, background, polled in the foreground) is **RED in 26 sections, and every red is pre-existing at 1c85db268.**
  - *The run.* The first run hit my 2.5 h bound inside test-vars, its section 43 of 94. Sections 43 to 94, plus test-codegen again, were then run at the tip (2 h 42 min). Every red section was then run in the base export at 1c85db268 (2 h 24 min).
  - *The red sections:* alloc, callouts, cli, code, codegen, compound, encoding-checks, findall, findings, island, lookaround, memfn-d27frame, memfn-d27region, memfn-g2, memfn-stamps, partlayout, possessify, remover, resource, rxtsource, stackdepth, subst, subst-d27, tune-dial, ucp and uprops. test-vars passed when re-run.
  - *The comparison.* Base reds the SAME set of sections. Normalized for numbers, temp paths, hashes and addresses, the FAIL lines are equal section by section: tip-only 0 in 25 sections. In findings, one case reads SEGV at the tip and heap-buffer-overflow at base. That case is pcrec-analyze under ASan, a binary that links neither libpcrec nor `memfn/`.
  - *Where it is:* the tool, its output and the raw FAIL and make-error lines are in docs/dev/lanes/r64u2p_evidence/maketest_mac/.
  - *What the reds are:* Mac-side, with this lane's changes not involved. Examples: x86-only assembly readers, Mach-O objects reading "empty .text", `/var/folders` against `/private/var/folders` (K256), the d27 frame/region and stamps cells, and lookaround's search-build traces. The g2 floor pair is among them, the one the brief named as red at base. simdfloor, which the brief also named red at base, is GREEN at the tip.
  - *This lane's own red, found and fixed.* K37 read the job script's `$PCREC_TMPDIR` as a compiler call. It is fixed at 1bec7f47e with `${PCREC_TMPDIR}`, and test-codegen's re-run shows K37 PASS. codegen's other 40 FAIL lines equal base's.
  - *Codegen, registry and rxtsource (D94):* codegen and rxtsource are red the same as base. registry is green. The (B) identity gate is not in make test (D136, the battery runs it), so I ran it alone (`tests/codegen/run_recursion_identity.sh`, CC=gcc-16, under the lock): **15 passed, 0 failed**. (B) whole-file and (A) program-region give 6259 of 6259 identical against de44e34dc in every cell (default, vm, noprefilter, nocaptures, ...), and the positive controls refuse 599 of 599. The output is in r64u2p_evidence/recursion_identity_mac.txt. make-tier wrap shape is 411/122, at its floors. partlayout §6 NEUTRAL passes (397 artifacts). The facts checks pass with their control.

## OWED

- **The x86 census:** `300-kit-u2pcensus`, tests/memfn/timing/u2p_census_job.sh at lane/memfn-r64u2p 52f10376d.
  - It builds TOOL 7b3dc0f6b, whose src is de44e34dc's (the dry run checks that), and U2NOW from 794c3c778..2ec23723d at 1c85db268.
  - The header carries est 2400 / cap 5400 and `expect verdicts=4`. There is no idle-ok.
  - The pool is min(8,nproc), with a 40-row --jobs 1 == --jobs J control. Its floor is 617.
  - `bash -n` and `--dry-run` are clean here. The job is main's to queue (R-1), and the sha went to main as u2p-census-ready.
- **The cloud mechrows run:** S5665, S5667, S5890, S5891 and S5899 through the matrix. Main owns it, because there are more than three rows.
- **The landing:** the manager re-pins the (B) pin to the landing merge.

## STATE AT HANDOFF

OWED: none of the lane's own; the x86 census `300-kit-u2pcensus` and the cloud mechrows run are main's (above).

- **Tip:** lane/memfn-r64u2p, pushed. The last rulings entry applied is **R-4** (R-1 to R-4 all applied).
- **Stops:** none fired. No compared row moved. No reader was left un-aimed. Every red met is shown pre-existing at 1c85db268.
- **Scratch:** /var/tmp/pcrec-claude/scratch/r64u2p holds the base export, U2NOW's tree, the plant tree and the census runs, all reproducible from the commits above. The Mac suite lock (worktrees/.mac-suite.lock) is released.

**Charter against committed:**
- [x] The macro sits at file scope with no #undef, unparenthesized parameters, a use with no `;`, plain-name arguments, and plain text through the kit's writers (de44e34dc).
- [x] The deny row's caller line is worded by effect. No row was added, so the floor stays 22 (U2's raise, ported).
- [x] The §0.7 readers are re-aimed by grep in the same change: facts-decisions exemption and control, cloud_mech_shards regenerated, spec hunks in registry.md §6¶8a and tuning.md §2.43¶3c and §2.65¶4.
- [x] S5890, S5891 and S5899 are added and S5666 withdrawn. Each has BEFORE, REACH on clean and plant, a shard line and a witness red.
- [x] The (B) re-pin at abi 121 with no abi step, in the change's commits (de44e34dc, then 1db85a4a3). The gate is green (15/0). Codegen, registry and rxtsource are run in make test: registry green, the other two red as at base.
- [x] Proof (a) tokens: 606 rows plus bench (0 on this Mac).
- [x] Proof (b) machine-code census, four Mac cells PASS. The script, output and verdict naming the sha are committed.
- [x] The x86 census job is written, with `bash -n` and `--dry-run` run and the sha sent. It is OWED to main.
- [x] Checks: make, make strict, make test, plan-lint, spec-history and the cloud population check.
- [x] The report is committed and lanecheck passes.
