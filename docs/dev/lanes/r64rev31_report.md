# r64rev31 report: walk_vector.md rev 3.1, answering review r396

Lane r64rev31 (opus), 2026-12-27, branch `lane/r64rev31`, cut from the kit branch `lane/memfn-r64` @ 8a09eb083. This lane is design only: nothing under `src/`, `cli/`, `lib/` or `memfn/src/` was edited in the worktree. The prototypes ran in `git archive` copies under the lane scratch.

## Summary

Rev 3.1 of `docs/design/memfn/walk_vector.md` answers every r396 finding by the disposition the kit manager ruled (R0: all accepted). Its header names rev 3.1, its changelog has a rev 3.1 line, and every "today" number keeps its command.

**AGG-1 (the evidence item): V moves under `kit_walk` in U1.** The prototype is `r64rev31_evidence/v_under_kit_walk.patch`, written by `v_walk_make_patch.py`. V's level rows become a `kit_table` ("wfV"). Each row has V's span-row contract shape, its predicate is "the art admits the level", and its `opt` is the deny. `vs_level_of` becomes one `kit_walk` call, and `wf_rc` carries the site and the handle in place of `opts`. The prototype was applied to a copy of 8a09eb083 and built with gcc-16. It was compared with the unpatched build of the same copy:
- **The render diff is EMPTY over 96 files** (`g2_gen_render.sh`). V's witnesses are among them: 4 q16 and 4 w32 stamps.
- **The identity sweep shows movers 0 and asymmetric 0 at all four arms** (default, x86-64-v3, armv8-a and x86-64), over the c-default, c-vm and composition streams, with the self-check passed at each arm.
- The six `\d{30}` deny probes are byte-identical, and the anchor map strands S4506 only, which §9.1 already lists.

So rev 3.1 takes the move. vany keeps its walker as the one noted deviation, with AGG-2's trigger of its own. The false "neon_v.md §4.8 'one walk'" citation is dropped.

**AGG-3:** there is no `fn` column. `fn_walk_holds` reads the plan's pick (WALK), its frame (E-find) and the absence of a fused row. The WV rows' OVER names the slot row `walk-fn`.

**READY-U1-3, evidence:** the render diff's reach plant was re-aimed and RUN (`r31_reach_plant.py`):
- mfind's byte now sits on its level helper's `if (fall)` line, and a V byte was added.
- The diff moves files of all four members and no generic or lever-0 file, so every byte sits in a level line.

**The other items are text, as dispositioned:**
- H6's writers are taken on r396's measurement, as U1's first commit, and vany's include loop is deleted.
- `render` is NULL for V and vany; `mf_lvin` is the named member `lv`.
- The UNROUTED rule for the guarded-bound check.
- `MF_FORMLV`'s identifier and its row order.
- The enumerator is `kit_pos_ranges` in kit_pos.c, with its signature. R-62's sum reads it under U1-first, handed over as `vector-loop-r62-ranges`.
- §9.1's anchors, files and cites are completed.
- `ren_fn[]` is a stated exception to window_ren.c's one-accessor rule, and the ladder walker is generalised at U3.
- Row 61 is stated as WALK-shaped, with a per-member contract gain.
- Row 56 is in its own words: the index half rides at U1, and the bound half "fires, not taken".
- The -O0 rule maps vector-only mnemonics and has its own plant, S5670 (the next free id after S5669).
- The S5651, S5668 and §4.2 sentences are corrected.
- main's r395 answers are marked "record pending".

**For the kit manager:** the V move changes U1's plan by one table and one `wf_rc` field. The brief leaves to the manager whether that needs a review round. r396's own recommendation was a render diff plus a sweep before the go, and both are here.

## Disposition by finding

- **READY-U1-1** (FIX-NOW): FIXED. §9.1 lists the six H6 anchors (S2995, S3001, S3002, S724, S3526, S3535), each with its re-anchor site (`kit_level_block`'s bracket and OR line, vs_span_fn's final-block line, `vs_blk_text`) and a REACH re-check for the now-shared site.
- **READY-U1-2 = AGG-5** (FIX-NOW): FIXED. §3.2 H6 and §9.1 step 1: vany's OR loop is deleted (`*includes = 0` kept), `vany_level` returns the rc, and S3004 is re-aimed at `kit_level_block`'s OR line.
- **READY-U1-3** (FIX-NOW, evidence + text): FIXED and RUN. `r31_reach_plant.py` puts mfind's byte at vrun.c:604 and adds a V byte at window_vform.c:259. The run moved any-x86-64, any-x86-64-v3, mfind-x86-64-1, mfind-x86-64-v3-1, simd-x86-64, simd-x86-64-v3 and v/ (8 files), and no generic or lever-0 file (`v_walk_summary.txt` item 5; §6).
- **READY-U1-4** (FIX-NOW): FIXED. H2's table gives V's and vany's rows a NULL `render`. V's block writer is named per row by V's walker; vany's `vany_level` is named in its own walker.
- **READY-U1-5** (FIX-NOW): FIXED. `mf_lvin lv` is a named member. H2 names the roughly 21 accesses and the literal at ofsskip.c:849, and §9.1 names S718, S753, S796 and S799.
- **READY-U1-6** (FIX-NOW): FIXED. In §6, vany's two rows are listed by name as UNROUTED with a counted floor of 2, and every other row must equal its `simd_bounds.tsv` row.
- **READY-U1-7** (FIX-NOW): FIXED. §3.2 H6: U1 TAKES the writers on r396's evidence, as its first commit with its own render diff and sweep. The per-form fallback is dropped, and the caller sentence is corrected (vany writes no token).
- **READY-U1-8** (DOC): FIXED. H2: `MF_FORMLV(ID, ...)`, and row order is data (vany ascending). The `kit_level_c` art is covered by `render` being NULL with vany's own writer.
- **READY-U1-9** (FIX-NOW): FIXED. H5 gives `kit_pos_ranges`' signature: it returns the true count, its elements are bytes, the full set is one range (0, 255) and the empty set is 0. R-62's sum reads it under U1-first, handed to R-62's owner as §10 `vector-loop-r62-ranges`.
- **READY-U1-10** (FIX-NOW): FIXED. §9.1 adds:
  - formhash.c and window_text.c as callers whose text does not move;
  - memfn/tests/NOTES.md:88, run_g2_pres.sh's other lines, and simd_bounds.tsv:3/:78;
  - S817, S818 and S721, each decided;
  - S4500 and S4502, which move.
  The cites are corrected: rows_check.py dropped, simd_floor_check.py :202 only, and vany.c:45.
- **AGG-1** (FIX-NOW, the kit manager's choice: move if 0 bytes): TAKEN, on 0 bytes (§3.2 H2, §3.7 rows 19 and (4), §10). The neon_v.md citation is dropped. Numbers are under "V under kit_walk" below.
- **AGG-2** (FIX-NOW): FIXED. PROPOSED row (4) is vany only, with the trigger "a pcrec site reaches `mf_kernel_find_any`'s own entry, or vany gains a deny".
- **AGG-3** (FIX-NOW, choice: no column): FIXED. In H3 item 3, §3.4.3 and H2's `over` cell, `fn_walk_holds` reads the plan's pick and frame, and OVER is `{ "walk-fn" }`. There is no search-row column, so S2982's line is untouched.
- **AGG-4 (a)** (FIX-NOW): FIXED. §3.4.1 makes `ren_fn[]` a stated `kit_walk` exception, and §9.2 adds window_ren.c:27-29 and :48-54.
- **AGG-4 (b)** (FIX-NOW): FIXED. In §3.2 H6 and §9.3, `fn_rungs`/`fn_row_named` are generalised over the table at U3 and read by `wv_table`.
- **AGG-6** (DOC): FIXED. §3.7 row 61 and §8 say the slot is WALK-shaped, and give per member what the contract would gain. B-pair's trigger is now "a PAIR form on E-find outside B-fn", with row 38 deciding.
- **AGG-7** (FIX-NOW): FIXED. §3.7 row 56 is stated in its own words:
  - it fires at U1;
  - its index half rides at U1 (generic.c `at` through the one writer);
  - its bound half "fires, not taken", with a trigger;
  - U3's offset column writes through the same writer (H1 table, §9.3).
- **AGG-8** (FIX-NOW): FIXED. In H5 and §9.1 the enumerator is `kit_pos_ranges` in kit_pos.c, and `kit_set_test` is its text writer. The NOTED mfind K = 1 remark stands as r396 left it.
- **READY-U3-1** (DOC): FIXED. S5651's net sentence now describes the run past N (fault or a hit > N - d).
- **READY-U3-2** (FIX-NOW): FIXED. §6 adds:
  - the vector-only mnemonic map and the selector-to-row key;
  - S5669's net restated as leg (1);
  - a new row S5670 for leg (2) (the map reading V's cell, witness `([.!?])\s` at x86-64), together with the per-writer V_O0_CONTROL.
- **READY-U3-3** (DOC): FIXED. S5668's witness names `--features all,bool-ops --no-captures` (a1_census's h33).
- **READY-U3-4** (DOC): FIXED. §4.2's x86-64-v3 row gains the fit-test cells, and the deny sentence gains "else no token".
- **FREEZE NOTE** (records, DOC): FIXED per the brief. The cites keep "main, 2026-12-27, requests.md (r395 items)", marked **record pending** in §10, in the header and in row 61, with the freeze facts stated in §10.

## V under kit_walk

How it was run:
- Trees, under `$PCREC_TMPDIR/scratch/r64rev31/`:
  - `parent/` is `git archive HEAD` (8a09eb083), built with `nice make -s -j2 CC=gcc-16` (rc 0).
  - `vwalk/` is a `cp -Rp` of parent, then `python3 -I v_walk_make_patch.py vwalk`, with `build/pcrec` deleted and rebuilt (rc 0).
  - The prototype's new contract names (`V-w32`, `V-q16`) are in vwalk's binary and absent from parent's.
- The patch touches three files: `window.h` (the `wf_rc` field), `window_text.c` (`wf_rc_init`) and `window_vform.c` (the contract column, the `kit_table`, the `kit_walk` call).

Results (`r64rev31_evidence/v_walk_summary.txt`):

| check | command | result |
|---|---|---|
| render diff | `bash r64rev3_evidence/g2_gen_render.sh TREE OUT` for each tree, then `diff -r -x bin` | 96 and 96 files; **0 lines** |
| V reach in it | `grep -ho 'MEMFN_FORMS "[^"]*"' render/vwalk/v/*.c` | 4 `span-vector@q16`, 4 `span-vector@w32`, 8 `none` |
| deny probes | `\d{30}` at armv8-a and x86-64-v3, plain, `no-span-vector-q16` and `no-span-vector` | 6 of 6 byte-identical (the include line's file name aside); q16 denied gives `none` through `kit_walk`'s `opt` |
| anchors | `scripts/anchor_map.py --tree T` on the three files | only S4506 stale (count 0), already listed |
| identity sweep | `sweep_vwalk.sh` (`scripts/emit_sweep.py --ref-bin parent --bin vwalk --streams c-default,c-vm,composition --jobs 2`, `PCREC_BOXLOCK=0`) | movers 0, asymmetric 0 at default, x86-64-v3, armv8-a and x86-64 in every stream; reach 8,179 of 8,858 (c-default, c-vm) and 40 of 521 (composition); arm differ counts equal on both sides (x86-64-v3 107/107 and 35/35, armv8-a 31/31 and 0/0, x86-64 76/76 and 35/35); self-check PASSED at each arm; 01:12 to 01:33 |

**Outcome: 0 bytes by both measures, so the move is taken.** vany keeps its walker: it has no site, no art and no hooks, and `walk_row` dereferences a contract. It is PROPOSED row (4): one site, a new reader of levels.c's table after U1, implement-then-replace.

The ruling's two conditions are both met, so no deviation text was needed for V.

## Charter vs committed

| brief item | committed |
|---|---|
| every FIX-NOW and DOC item of r396, by its disposition | yes, one line each above; every edit is in `docs/design/memfn/walk_vector.md` |
| AGG-1: prototype V under `kit_walk` in a git-archive tree; render diff and a 4-arm emit_sweep against the unpatched tree; move iff both show 0 bytes | done: 0 and 0, move taken (§3.2 H2) |
| patch and log summary lines under `r64rev31_evidence/` | `v_under_kit_walk.patch`, `v_walk_make_patch.py`, `sweep_vwalk.sh`, `v_walk_summary.txt`, `r31_reach_plant.py` |
| drop the false neon_v.md §4.8 "one walk" citation | done |
| vany keeps its walker with AGG-2's trigger | done (row (4)) |
| AGG-3: no `fn` column; slot row `walk-fn` as OVER | done |
| r395 rulings marked "record pending" in §10 | done |
| header rev 3.1, changelog line, "today" numbers with commands | done |
| no edit to src/, cli/, lib/, memfn/src/ | none made (`git diff --stat 8a09eb083 -- src cli lib memfn/src` is empty) |
| sabotage ids from S5650-S5699 only, next free | S5670 (S5669 was the last used); no D, K or R numbers taken |
| report in docs/dev/lanes/CLAUDE.md's list | added (also the history index's per-lane list) |
| PAUSE file honoured | checked before each build and sweep; it never appeared |

Not done, by charter: no review round (the manager decides), and no requests.md or walk_table.md edit (the R-62 hand-off is named in §10 and here).

## STATE AT HANDOFF

- STATE: delivered. Tip: see the handback message (`git -C worktrees/r64rev31 log -1`).
- Rulings file `r64rev31_rulings.md` re-read at each checkpoint; the last entry applied is **R0**, the file's only entry, whose last bullet is "R6 is decided" (R6 there is r395's finding id, applied in §3.2 H6; no later entry).
OWED: none. The sweep finished in-lane (four arms, STATUS `DONE`).
- Lints run on the lane: `make -s test-plan-lint` (2 passed, 0 failed), `make -s test-spec-history` (11 passed, 0 failed), `python3 -I scripts/summary_lint.py --drift` (rc 0; 5 summaries drift on anchors this lane did not move: pred_mapping, search_kit, testing and two more; none cites walk_vector.md).
- For main: the r396 FREEZE NOTE records (requests.md r395 items; architecture.md row 61), and `vector-loop-r62-ranges` for R-62's owner.
- Scratch, removable by `scripts/scratchprune` after merge: `$PCREC_TMPDIR/scratch/r64rev31/` (parent/, vwalk/ and plant/ trees, render/, sweep_vwalk/). Everything the report depends on is committed under `r64rev31_evidence/`.
