# kitpins report (D209 item 4 on the kit: EXACT population pins for directory walkers)

Branch lane/kitpins, cut from lane/memfn-neonv @ e471b38cf. No `memfn/src`, `src/`, `cli/` or `lib/` edit; no emitted byte moves.

## Summary
- 29 walks in 17 files now pin their EXACT population count, read BY NAME from `tests/lib/populations.tsv`
  (the house shape countpins round 2 settled on: `list_files.mismatch/pin` in python, `pop_pin` in sh; the failure names the
  population, the walked and the pinned count and "re-pin in the same change"). 15 new rows: `kit_src_c` 39, `kit_src_ch` 41,
  `kit_src_chdef` 49, `kit_files_c16` 50, `genenc_ch` 29, `srccli_files` 165, `src_chdef_nosites` 132, `kit_cards` 3,
  `kit_sets` 5, `measure_sets` 2, `r4h_target` 8, `n7_target` 3, `m6_target` 6, `c4_pop_dirs` 1, `c4_pop_dumps` 18.
  Existing rows reused: `src_c`, `src_ch`, `srccli_ch`. Every number was counted by `git ls-files`/`ls`, never read from a check.
- A lost or added kit file now reds the check that walks it, in all three shapes (sh lister, python lister, self-walking pop_pin),
  shown by drills below. Green paths add no PASS line: every touched check's `checks passed` count equals its pre-change count
  (the three that had a floor `ok` keep exactly one `ok`).
- Walks deliberately NOT pinned, each with a reason, are listed after the table (generated outputs, compiler/host dirs, an external
  bench dir, the whole `tests/` tree).
- Churn the manager should judge (brief's "how many kit changes per month"): since 2026-11-12, 22 commits added or deleted a
  `memfn/src/*.c` (22 distinct files; 24 distinct `memfn/src` files of any kind incl. `.h`/`.def`), so the `kit_src_c`, `kit_src_ch`,
  `kit_src_chdef` and `kit_files_c16` rows would each have needed about 22-26 re-pins in a month (one kit commit that adds a `.c`
  moves `kit_src_c`, `kit_src_chdef` and `kit_files_c16` together, and `kit_src_ch` too for an `.h`). Almost all came from the window split.
  `src/`+`cli/`+`lib/` any-file adds/deletes: 7 commits (10 files) in the same month. `memfn/data/{cards,sets}`, `measure_store`,
  `pins/*_target`, `c4_populations`, `src/gen|enc`: 0.

## Walker table
Line numbers are at this branch's tip. "Old" is the guard before; "Pin" the population row (count); "Ran green" the command whose
output was read (all on the Mac, `CC=gcc-16`, under `worktrees/.mac-suite.lock` except where noted; logs in
`$PCREC_TMPDIR/scratch/kitpins/`).

| file:line | walks | old guard | new EXACT pin | ran green |
|---|---|---|---|---|
| memfn/tests/run_g2_win.sh:369 (kit_objs, loop 362) | `$src/*.c` (live kit and every plant copy) | none | `kit_src_c` 39 | `bash memfn/tests/run_g2_win.sh` standalone: pin silent; run ends 2 FAILs `floor ... loops report: 5 < 7`, NOT mine (see Validation) |
| memfn/tests/run_g2_pres.sh:469 (kit_objs, loop 462) | `$src/*.c` | none | `kit_src_c` 39 | `bash memfn/tests/run_g2_pres.sh`: checks passed 5623799, failed 0 |
| tests/memfn/run_proof.sh:114 (kit_objs, loop 107) | `$src/*.c` | none | `kit_src_c` 39 | via `make test-memfn-finder` (it runs run_proof): green |
| tests/memfn/run_finder.sh:37 (loop 31) | `memfn/src/*.c` traced build | none | `kit_src_c` 39 | `make test-memfn-finder`: green (sections 1212/31/44/15/107/13272/54/16/5/33/888/4/28965 passed, 0 failed) |
| tests/memfn/run_finder.sh:219 (plant, loop 211) | the plant copy's `src/*.c` | none | `kit_src_c` 39 | same run (two purity plants RED as they must be) |
| tests/memfn/run_purity_reach.sh:63 (loop 57) | the kit copy `$W/src/*.c` | none (its row ids are cmp'd EXACT against purity_rows.tsv) | `kit_src_c` 39 | via `make test-memfn-finder` (13272 passed) |
| tests/memfn/mk_mftrace_lib.sh:28 (loop 19) | `memfn/src/*.c` re-traced into the lib | one member-name check per file | `kit_src_c` 39 | `make test-memfn-finder` (builds libpcrec_mftrace.a first) and the plain `make CC=gcc-16`: rc 0 |
| tests/memfn/run_link_checks.sh:256 (was 251) | `"$KITDIR"/src/*.c` (R-28 frames) | FRAME_FLOOR 100 on the FUNCTION count (~183, the compiler's) | `kit_src_c` 39 on the FILE walk; the function floor stays (host/compiler dependent by design) | `make test-memfn-link`: passed 12, failed 0 |
| tests/memfn/run_link_checks.sh:219 | C16: `find memfn/include memfn/src` all files but CLAUDE.md | `-lt 1` | `kit_files_c16` 50 | same run |
| tests/memfn/run_arm_pins.sh:395 | `pins/r4h_target/*.c` | R4H_TARGET_FLOOR 8 | `r4h_target` 8 | `make test-memfn-arms`: passed 398, failed 0 |
| tests/memfn/run_arm_pins.sh:490 | `pins/n7_target/*.c` | N7_TARGET_FLOOR 3 | `n7_target` 3 | same |
| tests/memfn/run_arm_pins.sh:640 | `pins/m6_target/*.c` | M6_TARGET_FLOOR 6 | `m6_target` 6 | same |
| tests/memfn/run_deleg_sites.sh:113 (walk 94) | `src/` `.c` `.h` (decl-by-value scan) | none | `src_ch` 121 | `make test-memfn-deleg`: passed 14, failed 0 |
| tests/memfn/run_deleg_sites.sh:158 (walk 141) | `src/` `.c` `.h` `.def` minus `src/gen/memfn_sites.c` | none | `src_chdef_nosites` 132 | same |
| tests/memfn/form_checks.py:96 (glob 80) | `src/gen`, `src/enc` `*.[ch]` (C12) | none | `genenc_ch` 29 | `make test-memfn-forms`: passed 5, failed 0 |
| tests/memfn/form_checks.py:151 (walk 137) | `src` `cli` `lib` `.c` `.h` (C13) | none | `srccli_ch` 123 | same |
| tests/memfn/site_manifest_check.py:210 (206-207) | `src/gen`, `src/enc` `*.c` + `*.h` | none | `genenc_ch` 29 | `make test-memfn-manifest`: passed 15, failed 0 |
| tests/memfn/site_census.py:143 (walk 130) | `src/` `.c` (find_callers; a library: raises SystemExit) | none | `src_c` 104 | `make test-memfn-manifest` (calls it) |
| tests/memfn/rows_check.py:257 (250) | `memfn/src` `.c` | KIT_SRC_FLOOR 15 | `kit_src_c` 39 | `make test-memfn-rows`: passed 265 and 118, failed 0 |
| tests/memfn/decider_census.py:434 (census walk 288) | `memfn/src` `.c` `.h` `.def` (real tree only; plants pass count=False) | none | `kit_src_chdef` 49 | `make test-memfn-rows` (118 passed, 0 failed) |
| tests/memfn/decider_census.py:447 (run_callers walk 338) | `memfn/src` `.c` `.h` | none | `kit_src_ch` 41 | same |
| tests/memfn/finder_check.py:497 (listdir 492) | `memfn/data/cards/*.tsv` | `>= 3` | `kit_cards` 3 | `make test-memfn-finder` |
| tests/memfn/finder_check.py:530 (524) | `memfn/data/sets/*.tsv` | none | `kit_sets` 5 | same |
| tests/memfn/finder_check.py:599 (glob 589) | `measure_store/*/*/set.tsv` | none | `measure_sets` 2 | same |
| tests/memfn/finder_check.py:926 (913) | `memfn/src` `.c` `.h` ("digest" scan) | none | `kit_src_ch` 41 | same |
| tests/memfn/arch_blind_check.py:824 (walk 200, files_of CODE_DIRS) | `src` `cli` `lib` every file but `.o .a .png .gz .bin .pyc` (real tree only; the control trees add planted files) | none | `srccli_files` 165 | `make test-memfn-arch`: passed 32, failed 0; `bash tests/memfn/run_arch_blind.sh` (as run by that target): checks failed 0 |
| tests/memfn/arch_blind_check.py:766 (758) | `tests/memfn/c4_populations/*` directories | `if not dirs` bad | `c4_pop_dirs` 1 | same |
| tests/memfn/arch_blind_check.py:793 (738) | flag-set dumps read, summed over the population dirs | `not files` bad | `c4_pop_dumps` 18 | same |

### Walks examined and NOT pinned (reason each)
| file:line | walks | why no pin |
|---|---|---|
| memfn/tests/g2n/g2n_job.py:263 | `os.listdir` of the job's own scratch dir to delete `*.o`/`drv_*` | cleanup of a generated dir, not a population a check reads. Not touched (G2-N is the blinded author's). |
| memfn/tests/run_g2.sh:440,559 and run_g2_gate.sh:86 | `$gd/batch_*.c` | the generator's OUTPUT (a generated artifact, not a committed population); the count is the generator's, held by G2's own site floors. |
| tests/memfn/run_arm_pins.sh:138 | `os.listdir` of the fixture driver's output dir | generated output; the fixture count is `wc -l ids` of the same run. |
| tests/memfn/libc_census.py:374 | `os.listdir` of a pcrec compile's output dir | generated output of a compile. |
| tests/memfn/arch_blind_check.py:471 | the compiler's own include dir (`-print-file-name=include`) | HOST/compiler dependent by design (a different file set per gcc/clang version and arch); no one literal can hold it. The committed dumps it is checked against ARE pinned (`c4_pop_*`). |
| tests/memfn/arch_blind_check.py:252 | `tests/` whole tree minus `tests/memfn` (hygiene scan) | every `.rxt`/script add moves it: 206 commits adding or deleting 629 paths under `tests/` since 2026-11-12; same class countpins left unpinned (scan_bare_exec, ucd_wall_check). Manager's call. |
| tests/memfn/site_census.py:278 | `.rxt` under `tests/` (pattern sample) | the corpus; its exact population is the rxtsource pin (countpins round 2's reasoning). |
| tests/memfn/g1_span_vector.py:131,135 | `--bench DIR/*/patterns/*.rx` | an EXTERNAL pcrec-bench checkout passed by flag (absent by default); not this repo's population. |
| tests/memfn/decider_census.py:378 (holder) | `.c` files containing a needle | a search for the ONE file holding a text, not a census (its None return is already red). |
| tests/memfn/run_finder.sh:201,203 and run_purity_reach.sh:55,29 | `cp memfn/src/*` and the `window*.c kit_pick.c kit_pos.c` family list | copies feed the pinned loops above; the family list's rows are cmp'd EXACT against purity_rows.tsv. |
| tests/memfn/target_text.py, memfn/tests/g2_vspan.py, tests/memfn/simd_floor_check.py, tests/mech/run_sabotage_matrix.sh (other-family class, `SKIPPED-other-family`) | none | the brief lists them as N3 additions; grep for `os.walk\|listdir\|glob\|iterdir\|Path(\|find ` finds no directory walk in any of them (the only `find` hits in the matrix are in unrelated prose, and its other-family class counts rows, which the cloud manifest EXACT-pins). Nothing to pin. |

## Drills
All in scratch copies under `$PCREC_TMPDIR/scratch/kitpins/dr/` (script `scratch/kitpins/drill.sh`; drill 1 re-run with scripts/ and
memfn/ copied in, `drill1.log`). The drills ran WITHOUT the Mac suite lock (another lane, mechfam, held it for the rest of the
session; each drill is seconds of work, one `run_link_checks.sh` run is the heaviest).

1. `.py` lister: `run_form_checks.sh` on a scratch tree, planted `src/gen/zz_added.h`. rc 1:
   `FAIL: C12 walk: population pin: genenc_ch: walked 30, pinned 29 in tests/lib/populations.tsv (a lost or new file: edit that row in the same change)`
   and `FAIL: C13 walk: population pin: srccli_ch: walked 124, pinned 123 ...`; `checks failed: 2`. Control, dummy removed: rc 0, `checks failed: 0`.
2. `.sh` lister: `KITDIR=<scratch copy of memfn> bash tests/memfn/run_link_checks.sh`.
   Plant `memfn/src/zz_added.c` (with SPDX + Provenance, so only counts and PROVENANCE speak):
   `FAIL: [C16 population] population pin: kit_files_c16: walked 51, pinned 50 ...` and
   `FAIL: [R-28 population] population pin: kit_src_c: walked 40, pinned 39 ...`, `checks failed: 3` (the third is C16's own PROVENANCE row).
   Hide `memfn/src/vany.c` instead: `kit_files_c16: walked 49, pinned 50`, `kit_src_c: walked 38, pinned 39`.
3. self-walking pop_pin: `python3 tests/memfn/decider_census.py --root . --src <scratch copy of memfn/src>`.
   Control (real kit): 118 passed, 0 failed. Plant `zz_added.h`: `census walk: ... kit_src_chdef: walked 50, pinned 49` and
   `run-callers walk: ... kit_src_ch: walked 42, pinned 41`. Hide `vany.c`: `kit_src_chdef: walked 48`, `kit_src_ch: walked 40`.
4. library shape (SystemExit): `site_census.find_callers(<scratch root with src/core/zz_added.c>)`:
   `population pin: src_c: walked 105, pinned 104 in tests/lib/populations.tsv (a lost or new file: ...)`, rc 1.

## Validation
All on the Mac, `CC=gcc-16`, base e471b38cf + this change; logs under `$PCREC_TMPDIR/scratch/kitpins/` (`run1.log`, `run2.log`).
- `make CC=gcc-16` rc 0; `make CC=gcc-16 strict` rc 0.
- `make test-memfn-arch` (32 passed, 0 failed), `-forms` (5/0), `-manifest` (15/0), `-link` (12/0), `-arms` (398/0), `-deleg` (14/0),
  `-rows` (265/0 and 118/0), `-finder` (all sections 0 failed incl. 13272 purity, 28965 last section). Each pass count is the
  pre-change count by construction (green pins print nothing; the three floor-`ok` sites keep one `ok`).
- `bash tests/memfn/run_arch_blind.sh` (inside `make test-memfn-arch`): checks failed 0.
- `bash memfn/tests/run_g2_pres.sh` standalone (`LIB=build/libpcrec.a`): 5623799 passed, 0 failed.
- `bash memfn/tests/run_g2_win.sh` standalone: 30211 passed, 2 failed, both `floor default loops report: 5 < 7` / `floor head 64 loops report: 5 < 7`.
  Not a pin: no `population pin` line in `run_g2_win.sh.log`, and the failing floor counts the generator's `loops report` sites.
  NOT VERIFIED AGAINST BASE: a base-tree run of the same command (`git archive e471b38cf` into scratch, build, run) is queued behind
  `.mac-suite.lock`, which another lane (mechfam) held from 14:54 until this report was written. That job (scratch/kitpins/run4.sh) is
  STILL WAITING and will write `$PCREC_TMPDIR/scratch/kitpins/base_win.log` and a `BASE run_g2_win.sh rc=` line in `run4.log`; read those.
  Circumstantial evidence it is not this change: no `population pin` line in the log, my change only adds an object count to kit_objs,
  and the floors are the generator's Linux-measured `loops` counts. If the base reds the same two floors the failure is pre-existing.
- `python3 scripts/m6read_check_sab_anchors.py`: `sabotages checked: 1715 (1795 anchor sites)`, `all anchors resolve` (0 stale).
- Not run: `make test` (the whole suite), `make test-memfn-g2` (the composite that calls win/pres): neither is needed for the touched files beyond the runs above; the manager's merge gate runs them.

## Linux legs
The pins hold the same number on every host (counts are of committed files, `git ls-files -co`; no host-dependent population was pinned: the compiler include dir and the function-count floor were left alone). The checks that ALSO run differently on Linux (G2's floors were measured there; the arm64-only/x86-only rows SKIP counted) -- run on the dev box, `pcrec@192.168.1.17:/home/pcrec/projects/pcrec` with this branch checked out:
- `make -j16 && make test-memfn-arch test-memfn-forms test-memfn-manifest test-memfn-link test-memfn-arms test-memfn-deleg test-memfn-rows test-memfn-finder` (expect each `checks failed: 0`).
- `LIB=build/libpcrec.a bash memfn/tests/run_g2_win.sh` and `LIB=build/libpcrec.a bash memfn/tests/run_g2_pres.sh` (G2's own floors were measured on Linux; the Mac `loops report` shortfall above should not appear), or `make test-memfn-g2`.
- `python3 scripts/m6read_check_sab_anchors.py` (expect 0 stale).

## Charter vs committed
- The brief said "the number sits at the call site". At e471b38cf the house shape (countpins round 2) keeps the numbers by NAME in
  `tests/lib/populations.tsv` with no literal at any call site; the kit pins follow that (the PREMISE TEST's `list_files`/`pop_pin`
  are present). 15 rows added to that file; `tests/lib/CLAUDE.md`'s description still holds; `tests/memfn/CLAUDE.md` gained one line.
- Every walker named in the brief was re-derived by grep at the base: all pinned or listed above with a reason. `run_g2*.sh`
  `$src/*.c` is two files (win, pres). target_text.py, g2_vspan.py, simd_floor_check.py and the matrix's other-family class
  contain no directory walk (brief's "walkers N3 added" premise does not hold for them); g2n only a cleanup listdir, untouched.
- The `run_link_checks` R-28 pin is on the FILE walk; the function-count floor (FRAME_FLOOR 100 of ~183) is the compiler's count and stays a floor.
- No sabotage rows, no abi/emission change, no spec hunk (checks only), no `memfn/src`/`src` edit.
- Drills ran lock-free (see Drills); everything else under the lock.

## STATE AT HANDOFF
Tip committed on lane/kitpins; lane report committed; nothing owed except the manager's merge gate. Rulings file
`docs/dev/lanes/kitpins_rulings.md`: re-read before the report, EMPTY (no entries), so no ruling applied.
Open for the manager: (1) the `memfn/src` rows churn about 22 re-pins a month (above); (2) `run_g2_win.sh` standalone on the Mac
reds two `loops report` floors (unverified against base: see Validation); (3) the `tests/` whole-tree walk in arch_blind is unpinned on purpose.

OWED: none (the base-tree run_g2_win.sh comparison above is informational and still queued in scratch; the manager reads its log)
