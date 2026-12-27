# r64u1 report: R-64 unit U1, the ONE (form, level) table, 0 bytes

Lane r64u1 (opus), 2026-12-27, branch `lane/r64u1`, cut at e48edfdb0 (the design of record: `docs/design/memfn/walk_vector.md` rev 3.1 §9.1). Under ruling R1, the kit branch `lane/memfn-r64` (main's R-59, R-61 and R-63 at 966ccccd3) was merged in at 53913badd. **The delivery BASE is a `git archive 966ccccd3` export**, and every delivery result below is against it. The per-step results against e48edfdb0 are kept as the steps' history. Mac dev box (gcc-16); x86-only legs go to the cloud (§Cloud runs).

## Summary

U1 is built: §9.1's eight steps, at **0 bytes moved** in pcrec output at every target.

- **The render diff is EMPTY**: merged tip against 966ccccd3, and after every step against e48edfdb0 (96 files: vany's, vrun's and mfind's kit text through G2's generators at x86-64-v3, x86-64 and generic, and V's four witnesses through build/pcrec at default, x86-64, x86-64-v3 and armv8-a).
- **Its reach plant passes.** The plant moves files of all four members (any 2, simd 4, mfind 4, V 8) and no level-less target, so the empty diff covers every member's level text.
- **The identity sweep shows movers 0 and asymmetric 0** at default, x86-64-v3, armv8-a and x86-64, for the merged tip against 966ccccd3, for step 1's commit against its parent e48edfdb0, and for the pre-merge tip (§Identity sweep).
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
| c8651489d, 6757f0be2 | - | WIP: report draft and evidence; the lanes index and history lines (the quiet-window pause) |
| 53913badd | - | merge of `lane/memfn-r64` (966ccccd3 + a36a61e9c, a journal line), ruling R1: one conflict, the history index (both kept) |
| (this) | - | this report against the 966ccccd3 base |

## Render diff

`memfn/tests/run_g2_render.sh REF TREE` (adopted at 2e03e16bc; before that, the same `g2_gen_render.sh` was run from `docs/dev/lanes/r64rev3_evidence/`), with REF a built base export.

**Delivery (REF = 966ccccd3):** merged tip 53913badd, `make test-memfn-render RENDER_REF=<base966>`: 96 files, 0 lines, `PASS: 0 bytes moved`.

**The steps (REF = e48edfdb0):**

| tree | files | diff lines |
|---|---|---|
| step 1 (658d938cd) | 96 | 0 |
| steps 2-3 (10fa252f5) | 96 | 0 |
| step 4 (3973dfbb9) | 96 | 0 |
| step 5 (e65d687e8) | 96 | 0 |
| step 6 (a435c36ec) | 96 | 0 |
| step 7 (5a7ed1c97) | 96 | 0 |
| step 8 (69ab800c9) | 96 | 0 |
| pre-merge tip (runner, `make test-memfn-render`) | 96 | 0: `PASS: 0 bytes moved` |

**The reach plant** (`memfn/tests/g2_render_plant.py`, r64rev31's strings, all still found once): it was run over a `git archive` of 69ab800c9, built, then `run_g2_render.sh --reach`. The merge did not touch the four planted files (vany.c, vrun.c, window_vform.c, and the generators), so it was not re-run.
- 18 files moved: any- 2 (x86-64-v3, x86-64), simd- 4, mfind- 4 (lever 1 at both x86 targets), and V 8 (the four witnesses at x86-64-v3 and armv8-a).
- No `-generic` directory moved, and no default-target V file: PASS.
- Census: `docs/dev/lanes/r64u1_evidence/reach_plant_census.txt`.

**Step 4's six `\d{30}` deny probes** (armv8-a and x86-64-v3; none, `--memfn=no-span-vector-q16` and `--memfn=no-span-vector`) are byte-identical to base with the output file name masked. MEMFN_FORMS: `span-vector@q16`/`none`/`none` and `span-vector@w32`/`span-vector@w32`/`none` (`r64u1_evidence/deny_probes_step4.txt`).

## Identity sweep

`scripts/emit_sweep.py --ref-bin BASE/build/pcrec --bin CANDIDATE --tree BASE --jobs 4 --streams c-default,c-vm,composition`, PCREC_BOXLOCK=0, non-default arms with `--extra=-fmemfn-simd=ARM --no-differ-floor`. The driver is `r64u1_evidence/sweep.sh`, run under the Mac suite lock.

| binary | base | arm | movers (3 populations) | asymmetric | arm effect (c-default / c-vm differ, same at both) | rc |
|---|---|---|---|---|---|---|
| **merged tip 53913badd** | **966ccccd3** | default | 0 / 0 / 0 | 0 | - (self-check PASSED) | 0 |
| **merged tip 53913badd** | **966ccccd3** | x86-64-v3 | 0 / 0 / 0 | 0 | 107/107, 35/35 | 0 |
| **merged tip 53913badd** | **966ccccd3** | armv8-a | 0 / 0 / 0 | 0 | 31/31, 0/0 | 0 |
| **merged tip 53913badd** | **966ccccd3** | x86-64 | 0 / 0 / 0 | 0 | 76/76 (floor 22/0), 35/35 (floor 19/0) | 0 |
| step 1 658d938cd | e48edfdb0 | default | 0 / 0 / 0 | 0 | - (self-check PASSED) | 0 |
| step 1 658d938cd | e48edfdb0 | x86-64-v3 | 0 / 0 / 0 | 0 | 107/107, 35/35 | 0 |
| step 1 658d938cd | e48edfdb0 | armv8-a | 0 / 0 / 0 | 0 | 31/31, 0/0 | 0 |
| step 1 658d938cd | e48edfdb0 | x86-64 | 0 / 0 / 0 | 0 | 76/76 (floor 22/0), 35/35 (floor 19/0) | 0 |
| tip 2e03e16bc | e48edfdb0 | default | 0 / 0 / 0 | 0 | - (self-check PASSED) | 0 |
| tip 2e03e16bc | e48edfdb0 | x86-64-v3 | 0 / 0 / 0 | 0 | 107/107, 35/35 | 0 |
| tip 2e03e16bc | e48edfdb0 | armv8-a | 0 / 0 / 0 | 0 | 31/31, 0/0 | 0 |
| tip 2e03e16bc | e48edfdb0 | x86-64 | 0 / 0 / 0 | 0 | 76/76 (floor 22/0), 35/35 (floor 19/0) | 0 |

The delivery rows are the bold ones; the e48edfdb0 rows are history (R1: they do not count for delivery). Evidence: `r64u1_evidence/sweep_tip_base966.txt` (delivery), `sweep_step1.txt` and `sweep_tip.txt` (history). The pre-merge tip binary is 2e03e16bc's build (3de18fab4 changes no compiled source); the merged tip's is 53913badd's.

Each arm's three populations: 8858 (8179 both ok, 679 both refuse), 8858 (same), 521 (40 both ok, 481 both refuse). The self-check (ref vs an independent rebuild of the same rev) passed. The `differ=N/N` lines are the arm's own effect, the same N against both binaries, never a mover.

## Sabotage re-anchors

18 rows re-anchored, each in the SAME commit as the line it plants, keeping the planted line's column and the function its witness reaches. Every re-anchored file carries a `# Re-aimed at R-64 U1 step N ...` line. `python3 -I scripts/m6read_check_sab_anchors.py` reads `all anchors resolve` (2469 rows, 2561 sites) and `all runner plants apply` (117 plants) at every commit, and after the R1 merge (2488 rows with main's new S57xx, 2580 sites, 117 plants). `tests/memfn/purity_rows.tsv` holds no line from a U1 file, and run_finder.sh's two purity plants key lines in files U1 did not edit (r392's quoted-source readers, re-checked after R1); `scripts/anchor_map.py` gives count 1 for every moved function's rows.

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

Every command was run in BOTH trees: base = the built `git archive 966ccccd3` export (ruling R1), tip = this worktree at the merge 53913badd. All ran niced with CC=gcc-16; the drivers are `$PCREC_TMPDIR/scratch/r64u1/cmp966.sh` and `g2full966.sh`, the latter under the Mac suite lock. A red at both trees is PRE-EXISTING (a Mac host line). Evidence: `r64u1_evidence/base_vs_tip_base966.txt`.

| check | base 966ccccd3 | tip 53913badd | verdict |
|---|---|---|---|
| `make strict` | - | rc 0 | green |
| run_g2_any.py | 12 / 1 | 12 / 1 | same (Mac: population kernels 40 < floor 96, no x86 run) |
| run_g2_mfind.py | 35 / 1 | 35 / 1 | same (population sites 320 < floor 384) |
| run_g2_simd.py | rc 1 | rc 1 | same (host-level probe: clang rejects `-march=x86-64`); its guarded-bytes lines equal |
| run_g2_pres.sh (setup included) | inside test-memfn-g2: not failing | not failing | same |
| test-memfn-guarded (simd_guarded_check.py) | 21 / 0 | 25 / 0 | green; tip's 4 more are the table's new rows: vany-w16/w32 UNROUTED, span-vector-w32 1700 / -q16 1300 pinned |
| test-memfn-simdfloor (simd_floor_check.py) | rc 2, 32 PASS | rc 2, 32 PASS | same (host `setrlimit(RLIMIT_CORE)` refused in compile_class_selftest) |
| test-memfn-targets (targets_check.c) | 4 / 0 | 4 / 0 | same |
| test-memfn-rows (+ decider_census) | 280 / 0, census 119 / 0 | 280 / 0, census 120 / 0 | green; the one more is the `vs_level_of` member |
| run_link_checks.sh (C16 pin) | 13 / 0 | 13 / 0 | same |
| test-codegen | rc 2 | rc 2 | same: every section's counts and every FAIL line identical (e.g. [SABCOMPILE], [K100] on this host) |
| test-registry | rc 0 | rc 0 | same counts |
| test-rxtsource | 341 / 4 | 343 / 2 | tip's 2 are base's 2 (C3, K255). Base's extra C1 legs A/B come from the export's location: a sorted listing of absolute corpus paths under `scratch/r64u1/base966/`, not code |
| test-memfn-n2sample (new, R1) | 1 / 0 | 1 / 0 | same |
| make test-memfn-g2 | rc 2 | rc 2 | failure lists IDENTICAL (18 lines: the SIMD family's x86 legs, window 2, any 1, mfind 1, rows (b) mfind never chosen: no x86 execution on the Mac) |
| summary_lint --drift | 5 drifted | 5 drifted | none of their sources is touched by this lane (`git log e48edfdb0..HEAD -- <sources>` empty in the lane's own commits) |

The same set was run against e48edfdb0 before R1 (`cmp/` and the interrupted `g2full/`; the pause stopped test-codegen and test-memfn-g2 there) with the same verdicts on every completed line.

## Cloud runs

ONE run, the lane's last act: `scripts/cloudrun --owner kit --kind test --ref <this report's commit> --name r64u1-<sha7>`. It pushes branch `cloud/kit/test/r64u1-<sha7>` and runs make test's shards on x86 Linux, the legs the Mac cannot execute: G2's SIMD, window, find-any and one-member families at x86-64-v3/x86-64, and test-codegen's host lines.
- The ref is this report's commit. Its code equals the merge 53913badd, which every Mac result above measured; the report commit adds only `docs/dev/lanes/` files.
- The run id, the ledger line and `git ls-remote origin 'refs/heads/cloud/kit/*'` are in the lane's reply to the kit manager. The verdict reaches the owner `kit` as CLOUD-DONE (scripts/queuewatch); the lane does not wait for it.
- **Offered, not dispatched** (the brief allows one run): `--kind mechrows --rows S2995,S3001,S3002,S3004,S3526,S3535,S4502,S4506,S718,S721,S724,S753,S796,S799,S815,S816,S817,S819`, the full kill of the 18 re-anchored rows. 14 of them declare no reach probe, and several kill only on x86.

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

- **Last ruling applied: R1** (kit manager, ~04:05): the merge (53913badd), BASE 966ccccd3, every delivery result re-run against it, the anchors re-checked, and test-memfn-n2sample added. Rulings file read at each commit and before this report; R1 is its only entry.
- **The tip** is this report's commit on `lane/r64u1`, pushed to origin; its code is 53913badd's.
- **Nothing is running**: no background run, and the Mac suite lock file is absent (released at 05:07). PAUSE was honoured 02:34-03:58: both runs stopped by `scripts/safekill`, WIP committed (c8651489d), then a foreground poll.
- **Scratch** (`$PCREC_TMPDIR/scratch/r64u1/`, not committed): base/ (e48edfdb0) and base966/ (966ccccd3) exports, built; planted/ (the reach plant's copy); sweep_*, cmp*, g2full*, render*, rendrun*, reach/ logs; the drivers sweep.sh/sweep2.sh, cmp*.sh, g2full*.sh. Nothing outside it or the worktree was written, except `scratch/render/`, which was removed (§Charter vs committed).
- **Owed: none.** For the kit manager: the cloud verdict, and the offered mechrows run over the 18 re-anchored rows.
