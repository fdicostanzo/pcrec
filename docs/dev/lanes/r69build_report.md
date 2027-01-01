# r69build: R-69 built, units B0, A and B (walk_bound.md rev 3 §12)

Lane r69build (opus), 2027-01-01, on the Mac: gcc-16 16.2 on arm64; x86 is `clang -target x86_64-apple-macos`, run
under Rosetta 2 where a run was needed. Branch `lane/memfn-r69`, worktree `worktrees/r69d`. Rulings:
`docs/dev/lanes/r69d_rulings.md` R-0 to R-9. Nothing in this lane read a time. The blinded files were not read,
fetched or checked out: `lane/memfn-r69list`, `r69list_evidence/`, `r69time_rule.md` and LIST's report.

## STATE AT HANDOFF

- OWED: none queued on the box. The cloud and Linux runs listed below are OWED to main, each with its command. Last ruling read: R-9.
- **FROZEN TEXT candidate:** this report's commit, the branch tip. The emitted bytes have been final since 2449bb2f3, the abi
  commit. It is its own commit (R-6), and every commit after it carries only evidence and this report.
- **Commits:** B0 ends at 8d8f652e1, A is cfb49dfdf (kept alone, byte-neutral), and B is 41be30aa4 to 81d9f8a9b, WIP
  commits plus the abi commit. All are pushed.
- **Mac checks:** every check the brief allows on the Mac is green at the tip, with one exception.
  test-memfn-stamps is red, but with the same 41 rows as main on the Mac (finding 5).
  Whatever the Mac may not run is listed under OWED.

## Charter vs committed (§12)

| §12 item | artifact / result | state |
|---|---|---|
| B0: R-67 re-based, the merge dropped | 32 cherry-picks (-x) of a8c7020f0..09465a29e onto b100ce22b. e80d2e21f was empty once main's shard table was taken; 30e718ac6 was dropped. Tip 8d8f652e1. The resolutions went toward main (the B0 handback lists them) | done |
| B0: `make`, `make strict` | rc 0 on the Mac (CC=gcc-16) at 8d8f652e1 and at every later tip | done |
| B0: ids S5990-S5999, S6017, S6075 free | grepped on origin/main c51bc6c0a and on main feb75f7a4: none | done |
| B0/B: the Linux build | `make && make strict` at the tip | OWED (Linux) |
| A: kit_compiler_block, its own commit | cfb49dfdf | done |
| A: byte identity, 3,870 pairs, no normalisation | `r69build_evidence/cblock_identity.txt`: 0 of 3,870 differ; per-macro counts equal; floors held. The one-byte control is red on exactly its 1,414 condition rows. BASE = the B0 tip's build | done |
| A: emit_sweep, 0 movers | `cblock_emit_sweep.log`: 0 movers over 22 streams | done |
| A: compiler_agnostic_check | 12 passed, 0 failed at the tip (`macchecks.txt`); its controls are red | done |
| A: pffind.c riding rows | anchors 1 of 1, REACH_ONLY (`cblock_reach.log`) | done |
| A: S5990 run once; `run_landmark_walk.sh` §5 | landwalk is a tests/codegen script (K287) | OWED (cloud mechrows; Linux) |
| B: the mend (§2.3, §3.1, §6.1) | `wf_loop_define`: LIM comes from `w->off[w->stop_ix]` under `if (d > 0)`; `if (!(BOUND)) break; ` goes on the stop path; §6.1's comment sits above them; wl_bits is deleted | done |
| B: the PLACE CLAUSE (R-7 option 2) | the one-arm WL pair in its own bracket directly after the WL block, written by kit_compiler_block with gnu_arm NULL. Its define line is the `#else` line byte for byte at x86-64, x86-64-v3 and armv8-a | done |
| B: R-7's sweep | `placesweep.txt`. At each vector target the movers are exactly the WL sites: 222 byte and 108 utf8, all holding the pair. 0 other movers, 0 WL blocks without the pair | done |
| B: walk_bound.md rev 3.1 note (R-7) | §2.3, one bullet, no other design edit | done |
| B: simd_floor_check taught the clause (R-7) | the WL pair's clause in the exclusivity leg; leg (b) reads OFF through its `#else` arm (`#if 0`, one edit a site, counted); a named WL witness (`\d{8}`) | done |
| B: R-8 (a), the clause's control | "the WL pair ahead of its block" is RED at x86-64, x86-64-v3 and armv8-a; as built it is admitted (GREEN) on a clean mover | done |
| B: R-8 (b), one artifact per level RUN for answers | `vecans/`: 8 witnesses x {armv8-a gcc-16, armv8-a clang, x86-64 and x86-64-v3 clang under Rosetta}. 32 cells, 0 differ against `-fno-memfn-simd` and against the deny. Its control reads content | done (Mac, DIRECTIONAL); Linux x86 gcc OWED |
| B: the options.def row (§5.1) | R-67's `walk-loop` row, unchanged. registry.md §6¶8b floor 27 | done; the registry check is OWED (cloud) |
| B: the shape check, a HARD gate (§6.2, R-9) | details below the table | done |
| B: floors re-pinned | 222 byte / 108 utf8 (R-67's 214 / 104 over a smaller corpus) | done |
| B: S6075 DETECTED by the shape check at each target (R-9) | planted by hand in a scratch copy (`s6075_planted.txt`): the red line `RX_MF1_WL: bound folded` on 8 witnesses x 4 targets. The row's own matrix run | done by hand; the row OWED (cloud mechrows) |
| B: S6075's row file | two edits: SAB_BEFORE/AFTER on the LIM line; SAB_BEFORE2/AFTER2 on the stop path's kb_printf as one multi-line literal. REACH 3 of 3 lines (`\d{8}`, `[a-z][QXZ][a-z][a-z]`); REACH_POP on the 2 WITNESSES lines | done |
| B: S5992 re-aimed (§6.4) | REACH now reads `*rx_mf1_l = rx_mf1_s + rx_mf1_n; for` (`\d{8}`, d = 0) | done; its run OWED (cloud mechrows) |
| B: S5994, S5998 not carried | git rm | done |
| B: S5991/3/5/6/7/9, S6017 kept | `REACH_ONLY=1` over S5990-S5999, S6017, S6075: 10 rows, 10 reached. `m6read_check_sab_anchors.py`: every plant applies | done |
| B: cloud_population.sh, check_sab_reach_arms.py --selftest | 0 FAIL; reach-arm lint green. The row file names were grepped across the tree | done |
| B: shard tables regenerated | `make cloud-reweight KIND=mech` and `KIND=axes` | done |
| B: `r67_census.py` p94 deleted | the plant and its docstring line are gone | done |
| B: comments (§3.1) | `tests/axes/memfn_arm.py`, `tests/memfn/run_simd_floor.sh` | done |
| B: spec §5.2 | tuning.md §2.67 new (TOC line, ¶1-¶6), §2.66¶2's shared sentence, §2.43¶3c and ¶4; registry.md §6¶8a (the row, the scalar list); cli.md §2.4¶1 and §2.16¶1, pointed at §2.67¶1a; match_api.md (guard sample, stamp table, §6¶17, §6.3.10¶15); limits.md §8.3¶1; abi_changelog.md | done; `make test-spec-history` OWED |
| B: pffind.c's shared sentence (§6.6) | "BEFORE ANY CHANGE TO ITS LOOPS, THEIR BOUNDS, THE HINT, THE `#if` OR THE MACRO, A NEW TIMING IS OWED" | done |
| B: the abi EVENT, 126 (R-6), in ONE commit | 2449bb2f3: emit_dfa.c; run_codegen_tests.sh (pin and message); match_api.md (5 lines); tuning.md §2.67¶5; abi_changelog.md; S693's anchors | done; the identity pins OWED (Linux) |
| B: r69why's report and evidence | from origin/lane/memfn-r69why a0458d586, with the history index line (caae7296e) | done |
| B: stoppath.py ported to x86 | `--selftest`: 4 of 4, the arm64 and x86 planted pairs 2 of 2 each. The Mac -O2 row is reproduced byte for byte (`stoppath_mac_O2.txt` == r69d3's: KEPT 93, MERGED 254, UNREAD 18) | done |
| B: objcheck_cmd.sh (§4.2) | `objcheck_cmd.sh` + `objcheck69.py`. Smoke over 5 rows, 3 legs, -O2/-O3: 0 differ, 0 text-fail. Control (unit A's planted build): 20 differ, 5 text-fail, red (`objcheck_smoke.txt`) | done; the full run is unit P's |
| B: the bit-test grep at the tip | `bittest_grep.txt`: each hit is a record, a test naming the chain, or unrelated | done |
| B: summary_lint --drift | rc 0. The one drift (docs/summary/testing.md) is not this lane's | done |
| B: test-memfn-stamps | 43 passed, 41 failed: the SAME 41 rows at main c51bc6c0a on the Mac | red on the Mac before this lane; Linux OWED |
| B: simdfloor target | `make CC=gcc-16 test-memfn-simdfloor` (--every 1): 45,330 passed, 0 failed (`macchecks.txt`) | done (Mac) |
| B: R-5 tests/mixed | 94 rows, 91 compile. 2 reach a WL site (ucp-two-digits, window-and), both portable and at armv8-a. The answer leg `make test-mixed` | OWED (cloud `make test`) |
| B: make test, test-codegen, the registry/codegen/rxtsource suites | | OWED (cloud) |

**The shape check in detail (§6.2, R-9):**
- The literal is mended in two spans, and the bit clause is gone.
- The WV in force is read at the block, not the WV that sits next to it (R-9).
- 8 witnesses, each with its declared class, read back from its artifact.
- 9 controls: §6.2's six, (i) and (iii) red, (ii) green.
- Results: 51 passed, 0 failed at the portable target, x86-64, x86-64-v3 and armv8-a, covered corpus rows included.

## OWED to the cloud and Linux (at the FROZEN TEXT sha)

1. **Cloud `make test`** (test-mixed, test-codegen, and the registry and rxtsource suites with it):
   `scripts/cloudrun --owner <main> --kind <test kind> --ref <FROZEN TEXT>`.
2. **ONE cloud mechrows run.** Rows S5990 S5991 S5992 S5993 S5995 S5996 S5997 S5999 S6017 S6075 S693:
   `scripts/cloudrun --owner <main> --kind mechrows --rows S5990,S5991,S5992,S5993,S5995,S5996,S5997,S5999,S6017,S6075,S693 --ref <FROZEN TEXT>`.
3. **Linux build and tests:**
   - `make && make strict`;
   - `bash tests/codegen/run_landmark_walk.sh` (§5);
   - `make test-spec-history`;
   - `make test-memfn-stamps`;
   - `make test-memfn-simdfloor`.
4. **Linux identity pins.** The identity gate's (A)/(B) pins in `tests/codegen/run_recursion_identity.sh` (FILEPIN and
   ABASEPIN, 8972998f1) move with abi 126: run `bash tests/codegen/run_recursion_identity.sh` at the frozen sha, then
   re-pin both to the sha it names.
5. **Linux rxtsource/C3 pins**, carried from R-67 at B0:
   - the pins: CENSUS 412/9749/137958; RUNSH 386/9742/137939; C3 49005/88860/44364/53720;
   - the commands: `python3 -I scripts/regen_pins.py`, then `make test-rxtsource`.
6. **Linux x86, R-8 (b):**
   `bash docs/dev/lanes/r69build_evidence/vecans/run.sh build/pcrec OUT x86-64=gcc x86-64-v3=gcc x86-64=clang x86-64-v3=clang`.
7. **Unit P, after LIST freezes:**
   - `bash docs/dev/lanes/r69build_evidence/objcheck_cmd.sh -j 8 OUT NEW BASE tests/memfn/timing/u2time_pop.tsv,<the draw>`,
     with BASE = main at the merge base c51bc6c0a;
   - `python3 -I docs/dev/lanes/r69build_evidence/stoppath.py compile gcc -O2 SRC OUT IDS..` over the draw's WL rows and the 606.
8. **A mech row for R-8 (a)'s lint control**, if main wants one. It needs an id from main.

## Findings

1. **The walk-vector form of `wrap_shape_check.py` was red at every vector target from B0 on.** This was a re-base merge defect.
   - The cause: the merge joined U3's level denies (`--memfn=no-walk-vector-w16,..`) and R-67's DEFAULT_EXTRA
     (`--memfn=no-walk-loop`) as TWO `--memfn=` flags. With two flags the later one wins (cli.md §1.16¶4), so the level
     denies were lost and the default carried the vector walk.
   - The size of it: 36 of 42 checks were red on the B0 build. Main's own check on main's build is 18 of 18 green.
   - The fix: `memfn_one` joins each side's words into one flag.
   - The defect class is two writers of one CLI word list. By grep, `compile_pair` is the one place the check adds a
     `--memfn=` flag on top of another.
2. **The walk-loop form was also red at every vector target from B0 on (R-9 asks why).** Its WL_BLOCK regex required the
   walk macro's base `#define` directly before WT. At a vector level, bracket B's `#undef WV` / `#define WV ... = <H>wv(..)`
   stands there instead, so every witness read "the walk macro's body is not B-walk's". R-9's form reads the WV in
   force at the block.
3. **The PLACE CLAUSE could not be built as R-67 wrote it.** The WV pair comes before the WL block. Ruled by R-7 (option 2).
4. **The one-arm pair counts in `<UP>_SIMD_GUARDED_BYTES`** (248 bytes at `\d{8}`, x86-64). The shape check's undo takes
   the pair's bytes off that stamp. The spec calls the pair bracketed text (match_api.md §6.3.10¶15, limits.md §8.3¶1).
5. **test-memfn-stamps is red on the Mac at main too:** 41 LIBC rows, because gcc-16 calls memset. Not this lane's.
6. **Size (§2.67¶3, re-read on the landed text).**
   - The landed text: 649 to 718 bytes per walking window search (median 676), over the 365 covered rows of R-67's
     census at `-p rx`.
   - R-67's own text, by the same script: 614 to 724 (median 655).
   - A two-digit handle adds about 45 more bytes (the handle occurs 44 to 46 more times).
7. **How R-9's "judge against the WV in force" is read here.**
   - The gcc arm's literal is still built from the base walk macro's body: under a vector level the in-force WV is
     bracket B's call, not a walk.
   - The in-force definition decides whether the one-arm pair is required (a vector level) or refused (portable).
   - The block must stand directly after the in-force definition.
   - On this reading, R-9's controls (i) and (iii) are red and (ii) is green.
8. **§2.67¶4 names the timing's result file but states no verdict** (`docs/dev/lanes/r69time_result/README.md`). Unit T writes the verdict.
