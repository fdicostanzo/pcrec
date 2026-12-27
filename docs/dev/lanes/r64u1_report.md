# r64u1 report: R-64 unit U1, the ONE (form, level) table, 0 bytes

Lane r64u1 (opus), 2026-12-27, branch `lane/r64u1`, cut at e48edfdb0 (the design of record: `docs/design/memfn/walk_vector.md` rev 3.1 §9.1). Mac dev box (gcc-16); x86-only legs go to the cloud (§Cloud runs).

## Summary

U1 is built: §9.1's eight steps, at **0 bytes moved** in pcrec output at every target.

- **The render diff is EMPTY** after every step, base e48edfdb0 against each step's tree (96 files: vany's, vrun's and mfind's kit text through G2's generators at x86-64-v3, x86-64 and generic, and V's four witnesses through build/pcrec at default, x86-64, x86-64-v3 and armv8-a).
- **Its reach plant passes.** The plant moves files of all four members (any 2, simd 4, mfind 4, V 8) and no level-less target, so the empty diff covers every member's level text.
- **The identity sweep shows movers 0 and asymmetric 0** at default, x86-64-v3, armv8-a and x86-64, for step 1's commit and for the unit's tip (§Identity sweep).
- `make strict` is green, and every base-vs-tip check reads identically, apart from the census pins this unit owed (§Base vs tip).

The render diff, its plant and a runner are adopted into `memfn/tests/`, with an opt-in home: `make test-memfn-render RENDER_REF=<built tree>`.

**What the unit changes:**
- **H6, the shared writers.** `kit_level_block` and `kit_note_form` in levels.c; vany's include loop is deleted.
- **H2, the table.** `memfn/src/formlevels.def` is the ONE (form, level) table: 8 rows over vrun, mfind, vany and span-vector. Its index `FLV_*` and `mf_formlv[]` are generated from the same lines.
  - `mf_formdecl` is widened, and `mf_lvin` is `fn_in`'s named member `lv`.
  - fn_rows' PREFIX slots and vany read the table.
  - V's level choice is ONE `kit_walk` over table `wfV`; `wf_rc`'s `opts` becomes `site` and `handle`.
- **Spellings.** vrun's, mfind's and vany's intrinsic spellings are `levels_c.def` cells, read through `kit_level_c`; both `ops_of[]` tables are deleted.
- **H5.** V's block writers split into a membership writer per algorithm (truffle, bitmap) and V's all-lanes reduction. `kit_pos_ranges` is the set's range enumerator, and `kit_set_test` is its text writer.
- **Register row 56's index half.** generic.c's `at` is deleted; its positions go through `wf_at`.
- **H1's mask columns.** vany reads its row's mask type, ctz builtin and lane shift.

Nothing stopped the unit. One step order was merged (steps 2 and 3, §Charter vs committed).

## Commits

On `lane/r64u1`, in order (base e48edfdb0):

| sha | step | what |
|---|---|---|
| 658d938cd | 1 | H6's shared writers `kit_level_block`, `kit_note_form`; vany's include loop deleted; 7 sabotage re-anchors |
| 10fa252f5 | 2-3 | `formlevels.def`, `FLV_*`, `mf_formlv[]`, widened `mf_formdecl`, `mf_lvin`; fn_rows' PREFIX rows and vany read the table; run_g2_pres.sh and simd_guarded_check.py read it; 10 re-anchors |
| 3973dfbb9 | 4 | V under `kit_walk` (`v_level_table` "wfV"), `wf_rc.site`/`handle`; S4506 re-anchored; deny probes |
| e65d687e8 | 5 | spellings via `levels_c.def` (`vrun_ops_of`, `vany_ops_of`); step 1's sweep evidence |
| a435c36ec | 6 | H5 membership writers + `vs_all_lanes`; `kit_pos_ranges`; S4502 re-anchored |
| 5a7ed1c97 | 7 | row 56 index half: generic.c through `wf_at`; runner plant S1408 re-aimed, run once (RED, detected) |
| 69ab800c9 | 8 | vany reads its row's mask columns (`vany_lane`) |
| 2e03e16bc | - | the render diff adopted: `memfn/tests/g2_gen_render.sh`, `g2_render_plant.py`, `run_g2_render.sh`, `make test-memfn-render` |
| 3de18fab4 | - | decider census member `vs_level_of` (HITS 80, MEMBER_COUNT 85); populations `kit_src_chdef` 50, `kit_files_c16` 51 |
| (this) | - | this report, its evidence index lines |

## Render diff

`memfn/tests/run_g2_render.sh REF TREE` (adopted at 2e03e16bc; before that, the same `g2_gen_render.sh` was run from `docs/dev/lanes/r64rev3_evidence/`), with REF the built base export of e48edfdb0:

| tree | files | diff lines |
|---|---|---|
| step 1 (658d938cd) | 96 | 0 |
| steps 2-3 (10fa252f5) | 96 | 0 |
| step 4 (3973dfbb9) | 96 | 0 |
| step 5 (e65d687e8) | 96 | 0 |
| step 6 (a435c36ec) | 96 | 0 |
| step 7 (5a7ed1c97) | 96 | 0 |
| step 8 (69ab800c9) | 96 | 0 |
| tip (runner, `make test-memfn-render`) | 96 | 0: `PASS: 0 bytes moved` |

**The reach plant** (`memfn/tests/g2_render_plant.py`, r64rev31's strings, all still found once): it was run over a `git archive` of 69ab800c9, built, then `run_g2_render.sh --reach`.
- 18 files moved: any- 2 (x86-64-v3, x86-64), simd- 4, mfind- 4 (lever 1 at both x86 targets), and V 8 (the four witnesses at x86-64-v3 and armv8-a).
- No `-generic` directory moved, and no default-target V file: PASS.
- Census: `docs/dev/lanes/r64u1_evidence/reach_plant_census.txt`.

**Step 4's six `\d{30}` deny probes** (armv8-a and x86-64-v3; none, `--memfn=no-span-vector-q16` and `--memfn=no-span-vector`) are byte-identical to base with the output file name masked. MEMFN_FORMS: `span-vector@q16`/`none`/`none` and `span-vector@w32`/`span-vector@w32`/`none` (`r64u1_evidence/deny_probes_step4.txt`).

## Identity sweep

`scripts/emit_sweep.py --ref-bin BASE/build/pcrec --bin CANDIDATE --tree BASE --jobs 4 --streams c-default,c-vm,composition`, PCREC_BOXLOCK=0, non-default arms with `--extra=-fmemfn-simd=ARM --no-differ-floor`. The driver is `r64u1_evidence/sweep.sh`, run under the Mac suite lock.

| binary | arm | movers (3 populations) | asymmetric | arm effect (c-default / c-vm differ, same at both) | rc |
|---|---|---|---|---|---|
| step 1 658d938cd | default | 0 / 0 / 0 | 0 | - (self-check PASSED) | 0 |
| step 1 658d938cd | x86-64-v3 | 0 / 0 / 0 | 0 | 107/107, 35/35 | 0 |
| step 1 658d938cd | armv8-a | 0 / 0 / 0 | 0 | 31/31, 0/0 | 0 |
| step 1 658d938cd | x86-64 | 0 / 0 / 0 | 0 | 76/76 (floor 22/0), 35/35 (floor 19/0) | 0 |
| tip 2e03e16bc | default | 0 / 0 / 0 | 0 | - (self-check PASSED) | 0 |
| tip 2e03e16bc | x86-64-v3 | 0 / 0 / 0 | 0 | 107/107, 35/35 | 0 |
| tip 2e03e16bc | armv8-a | 0 / 0 / 0 | 0 | 31/31, 0/0 | 0 |
| tip 2e03e16bc | x86-64 | 0 / 0 / 0 | 0 | 76/76 (floor 22/0), 35/35 (floor 19/0) | 0 |

Evidence: `r64u1_evidence/sweep_step1.txt`, `r64u1_evidence/sweep_tip.txt`. The tip binary is 2e03e16bc's build: 3de18fab4 and the report commit change no compiled source (`git diff 2e03e16bc HEAD -- memfn/src memfn/include src cli lib shared Makefile` is empty).

Each arm's three populations: 8858 (8179 both ok, 679 both refuse), 8858 (same), 521 (40 both ok, 481 both refuse). The self-check (ref vs an independent rebuild of the same rev) passed. The `differ=N/N` lines are the arm's own effect, the same N against both binaries, never a mover.

## Sabotage re-anchors

18 rows re-anchored, each in the SAME commit as the line it plants, keeping the planted line's column and the function its witness reaches. Every re-anchored file carries a `# Re-aimed at R-64 U1 step N ...` line. `python3 -I scripts/m6read_check_sab_anchors.py` reads `all anchors resolve` (2469 rows, 2561 sites) and `all runner plants apply` (117 plants) at every commit; `scripts/anchor_map.py` gives count 1 for every moved function's rows.

| step | rows | new site |
|---|---|---|
| 1 | S2995, S3001, S3002, S724, S3004 | levels.c `kit_level_block` (its bracket open and its includes OR) |
| 1 | S3526, S3535 | window_vform.c `vs_blk_text` / `vs_span_fn`'s final line |
| 2-3 | S718, S753, S796, S799, S817, S819 | vrun.c (`vrun_kb(x, &mf_formlv[FLV_VRUN_W32])` and its siblings) |
| 2-3 | S815, S816, S721 | formlevels.def's vrun rows (`npos` cells, `MF_NAMES("fn-pair")`) |
| 2-3 | S3002 (AFTER) | `(void)includes;` (unused-parameter clean) |
| 4 | S4506 | formlevels.def's V_Q16 row `opt` cell |
| 6 | S4502 | window_vform.c `vs_all_lanes`' all-ones arm |
| 7 | runner plant S1408 (tests/memfn/run_proof.sh) | generic.c's `wf_at(b, cand, (int32_t)(off + len));` |

**REACH re-checked.** `REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh` over the 18 rows at 3de18fab4 gives `rows=18 reached=4 unreached=0 no-probe=14`:
- S3526, S3535, S4502 and S4506 are REACHED.
- The other 14 declare no SAB_REACH. Their witness reach is shown by the render diff's reach plant instead: every planted line sits in a function whose level text the plant moves (kit_level_block under all four members, vrun's level text, formlevels.def's vrun rows read by `vrun_kb`). Detail: `r64u1_evidence/reach_only_reanchored.txt`.
- The runner plant S1408 was RUN once: `PLANT S1408 RED (... site 0 READS: a fault (guard at s + n), n 1 from 0)`, detected.

No sabotage row was ADDED or deleted (none of S5671-S5689 used), so cloud_population.sh was not owed. `check_sab_reach_arms.py --selftest`: `reach-arm lint: green` (132 arms). `check_sab_after_idents.py`: 2469 rows read, no finding.

S4500, S4501, S4503 and S3525 (§9.1's H5 list) keep their anchors: the lines moved verbatim into the membership writers, at the same column. S818's `v->mmask` did not move (vrun_ops is kept as the filled spellings).

## Base vs tip

Every command was run in BOTH trees (base = the built `git archive e48edfdb0` export; tip = this worktree at 3de18fab4), niced, with CC=gcc-16. The driver is `$PCREC_TMPDIR/scratch/r64u1/cmp.sh`, with logs beside it. A red at both is PRE-EXISTING (a Mac host line), and the tip's numbers equal the base's.

BASE_TIP_TABLE

## Cloud runs

CLOUD_LINE

## Charter vs committed

- **Steps 2 and 3 are ONE commit** (10fa252f5), not two. The table (step 2) cannot coexist with the members' own `vrun_*_decl`/`mfind_*_decl` records (step 3's deletion) without a second hand-kept list of the same rows. That list is exactly what H2 removes, and the intermediate tree would carry both. The commit message says so.
- **The render diff's adoption is its own commit** (2e03e16bc), after step 8, not inside step 1. Step 1 ran the same script from the rev 3 evidence directory, so step 1's evidence is unchanged; the adopted copy was then re-run on the tip.
- **The census and population pins landed late** (3de18fab4). `kit_src_chdef`/`kit_files_c16` were owed by 10fa252f5 (formlevels.def), and the `vs_level_of` member and HITS 80 by 3973dfbb9. They were found by decider_census.py at the tip, which the step commits did not run. The steps in between are therefore red at test-memfn-rows and test-memfn-link's C16 pin.
- **V's contract row names** are `span-vector-w32`/`span-vector-q16` (the prototype's `V-w32`/`V-q16`). They are trace-only names; no census or check reads them (decider_census green, rows green).
- **V's contract shape**: one `WF_SERVES_SPAN` macro (window.h), shared by Table wfS and V's rows, instead of a second copy of `WF_CT_S`.
- **H5's truffle tables** come from one function, `vs_truffle_tables`. The bitmap still comes from `vs_set_bitmap`, as before.
- **Row 56**: the index half is taken, the bound half "fires, not taken" (U1 edits neither `wf_lower` nor `kit_back_bound`), and the choosers stay NAMED, as §3.7 states.
- **Not built** (correctly U3's or later): the walk form's q16 rows, `wv_table`, the kernel's offset column, the first-lane reductions.
- **A process slip**: the runner's first trial wrote `$PCREC_TMPDIR/scratch/render/` (outside this lane's scratch). It was listed (mine alone) and removed by literal path, and the runner gained `RENDER_OUT`.
- **No abi, D, K or R id was used**; no pins moved; no stamp changed.

## STATE AT HANDOFF

STATE_LINE
