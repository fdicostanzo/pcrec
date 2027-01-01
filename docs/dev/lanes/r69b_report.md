# r69b: R-69 v2's loop, P1, and the bar by listing

Lane r69b (opus, kit code), branch `lane/memfn-r69b`, worktree `worktrees/r69b`, cut at 9bfb41d76 (R-69 v1 with its Linux
pins), on the Mac. Rulings: `docs/dev/lanes/r69b_rulings.md` (R-0 items 1-6, R-1, R-2, R-3). NOTHING WAS TIMED. Every count below is
a LISTING, read by `r69b_evidence/jumps_all.py` from gcc-16 arm64 assembly or objects, unless marked otherwise.

## What was asked

1. One script that reads, for every row of both populations (fresh69.tsv 190, fresh69z.tsv 133), the taken jumps a non-stop
   byte in O and in N, with the Linux command for main (ruling item 2).
2. P1 (ruling item 1): under gcc, N's walk becomes `while (p < l && !STOP(*p)) p++;` then the stop block, one loop for every
   row.
3. The bar on the Mac for all 323 rows: no row with more taken jumps a byte in N than in O, and the `wt test` rows keep
   the single back edge. If P1 fails the bar, show P2 as the fallback and tell main before building it.

## Results

### 1. The listing script (`r69b_evidence/jumps_all.py`; selftest 16 of 16)

- **How it reads.**
  - The STOP set of each walk site comes from the TEXT: the `RX_MFk_WV` macro's expression, or its stop table, evaluated
    for the bytes 0 to 255.
  - The byte loops come from the listing: x86 or arm64 objdump output, or gcc -S text.
  - For every byte value, the path from the subject byte's load to the same load again is SIMULATED. Known flags decide a
    branch. A bound check (unknown flags, not derived from the byte) takes the side nearer the next load. A test on another
    load forks.
  - A loop REALIZES a site when every non-stop byte goes around and no stop byte takes a non-stop byte's path.
  - Per row it prints `j` (the most taken jumps any non-stop byte pays, and how many bytes pay it), `i` (that byte's
    instructions) and `b` (the kinds of backward edge).
  - The verdict is `BAR FAIL` when N's `j` is above O's, and `FAILV` when the maxima agree but some byte pays more in N.
- **Borrowed with a diff:**
  - from backedge.py (r69zwhy), the byte loop and the cond/uncond split. It is read here from the simulated path, not from the
    static jump.
  - from loopplace.py, the objdump reading, extended to arm64 and to gcc -S text.
  - Both are in the script's header.
- **The selftest plants:**
  - O's step-before-head loop and N's step-after-test loop, in x86 objdump text, x86 gcc -S text and arm64 gcc -S text. Each
    O/N pair must read BAR FAIL, and the O/O pair must read ok;
  - a table walk;
  - a bit-test mask built by `mov`/`movk`.
- **Cross-checks on the Mac:**
  - the arm64 `.so` objects of r69zero's bundle, read through objdump, give the same answer as the `.s` reading on all 133
    fresh69z rows, row by row;
  - the hand reads of r69zwhy agree: g0004 O 8 instructions and 1 taken, N 6 and 1; z0020, z0045 and z0084 O 2 taken, N 1;
    z0098 and z0101 N 2 taken on the out-of-window bytes.
- **Texts.** `r69b_evidence/emit_texts.py` emits the texts with the jobs' command (`pcrec -p rx --features all ARGS`). It was
  run with r69zwhy's builds of c51bc6c0a and 2e68a0b40. The 266 fresh69z texts are byte-equal to r69zero's Mac bundle.
- **The Linux command** is `r69b_evidence/linux_cmd.sh`. It makes three readings on both build-2e68a0b40 dirs:
  - the timed `.so` objects, through GNU objdump;
  - Nelse: N's text through its `#else` branch (`-D__clang__`), the one-change check;
  - the same texts through gcc -S.
  Main runs it. Its results are OWED (below).

### 2. TODAY'S N (2e68a0b40) against O (c51bc6c0a), gcc-16 arm64, all 323 rows (`arm64_O_N0.txt`)

- 3 BAR FAIL:
  - z0098 and z0101, as r69zwhy read them;
  - z0090 `\b[9ert]`, new. O takes 1 jump a byte and N takes 2, on 252 of 252 non-stop bytes.
- 320 ok; 0 unmatched.
- 1 `wt test` row has an uncond back edge in N.
- **The one-change control** (`arm64_O_N0else.txt`): N's text through `#else` against O reads equal on ALL 323 rows (worse 0,
  better 0 on every row). On arm64, the `#else` text is O's loop.
- **clang x86** (`clangx86_obj_O_N0.txt`, objects): 0 fail; 258 ok; 65 unmatched in BOTH arms. The reader cannot follow
  clang's loops on those 65 rows (they are not read). So the listing shows no clang difference, but it does not prove
  identity. An object-byte comparison of O and N under clang is not done.

### 3. P1 FAILS THE BAR (`p1.diff`, `arm64_O_P1.txt`, `arm64_p1_variants.txt`)

- **P1 as briefed:** `for (;;) { while (P < L && !(STOP)) P++; if (!(P < L)) break; C = ..; if (!(BOUND)) break; if WT {..}
  P++; }`. It was built (`make CC=gcc-16`) and all 323 rows were emitted.
- **O against P1:** 87 BAR FAIL, 6 FAILV, 230 ok. P1 also loses today's wt-test gains: z0020, z0045 and z0084 go back to 2
  taken.
- **The cause, read in z0016's listing:** gcc merges the outer `P++` (after a failed test) and the `while`'s own step into ONE
  block placed after the test. A non-stop byte jumps forward to that block, then back to the head: 2 taken, the cause's own
  shape, now on rows that had 1.
- **Four one-change variants, on 13 rows** (`p1_variants.py`): the step in the `for` header; no stop-path bound; `if
  (!(++P < L)) break`; a do-while form. None mends it. The best still fails 4 of 13.
- The source change is reverted. The branch holds no kit code change.

### 4. P2 (ruled R-2): built, and the bar read (`arm64_O_P2.txt`, tip 6def6554c for the code)

- **The code.** `wf_loop_define` calls `kit_compiler_block` with a NULL gcc arm where C-find's test writes no entry:
  `wf_test_is_true` (window_test.c), which reads the ONE skip rule `wf_entry_skipped` that `wf_test_to` now reads too.
  - WL is then one `#define`, the `#else` line.
  - 60 of the 323 texts change (the WT (1) walk-loop sites). The other 263 are byte-equal to 2e68a0b40.
- **The bar, gcc-16 arm64, O against P2, 323 rows:** 1 BAR FAIL, 0 FAILV, 322 ok, 0 unmatched. 93 wt-test rows take fewer
  taken jumps than O, and 1 wt-test row has an uncond back edge.
  - The one failure is z0090 `\b[9ert]`, a w > d row. O takes 1 taken jump on its 252 non-stop bytes, N takes 2.
  - Its listing shows the cause's shape: gcc's bit-test window `cmp w4, 59; bhi` jumps forward to the step, and the step's
    `bne` jumps back. O's lands on the step placed before the head.
  - P2 does not touch w > d sites by design.
- **clang x86:** `rx__search`/`rx_search` are instruction-for-instruction equal to O's on 323 of 323 rows
  (`clangx86_ident_O_P2.txt`; `clang_ident.py`), and N0's were too.
- **Deny:** `--memfn=no-walk-loop` at P2 gives texts byte-identical to 2e68a0b40's deny (646 of 646 files), and O's texts but
  the abi number.
- **What w > d needs (arm64 so far; x86 OWED).**
  - At w > d no one shape wins every row. The `#else` walk (O) takes 2 taken jumps where gcc threads the window's test into it
    (29 rows with an uncond back edge in O; z0020, z0045, z0084). The gcc arm takes 2 where a stop-test branch leaves on "not
    a stop" (z0090).
  - So either a per-site choice, which the kit could make only from the stop test's text (how many branches leave on "not a
    stop" is gcc's layout, not a kit fact), or z0090-like rows are accepted as named.
  - R-2: nothing freezes before main has read the x86 listing.
- **The package so far** (639265224):
  - `wrap_shape_check.py` reads the one-arm block: the clause `one-arm` with its planted control, and the w = d = 0 witnesses
    read the one arm.
  - `compiler_agnostic_check.py` (d) now uses a d > 0 witness where `(?:[.!?])` stood: 15 passed, 0 failed.
  - Spec hunks: `tuning.md` §2.67¶1a and ¶3, `registry.md`'s `walk-loop` row, `match_api.md`'s pair sentence.
  - `walk_bound.md` rev 4 §2.5 (DRAFT).
  - REACH 11 of 11 walk-loop rows at 6def6554c. The sabotage anchors are clean, and `make strict` is clean.
  - G2: its window family's `loops report` floor (5 < 7) is red on the Mac. This is PRE-EXISTING and Mac-only
    (memfn/docs/journal.md, 2026-12-12).

### 5. R-3: the instrument, not the text (main's x86 reading of today's N)

- Main read today's N on x86 (R-3 item 1): 0 fails on fresh69, and 2 on fresh69z (z0098, z0101), which P2 mends. g0004 and
  g0024 read 1 taken jump in both arms, so there is no w > d mend (R-3 (a)).
- **(b)+(c): `r69b_evidence/placements.py`** (selftest 4 of 4).
  - It pads with `.p2align 6` + `.skip Z` directly before the function that holds the walk, in gcc's -S text.
  - It PROVES by listing that each row's and arm's hot cycle takes four offsets mod 64, and prints each arm's crossing count.
  - Its read mode runs the same proof over an earlier job's so/ dir. The Linux command is `linux_place_cmd.sh`.
  - Two facts from the Mac trial:
    - gcc's own `.p2align 5,,15` inside a function moves the cycle by more or less than Z (g0004 O: 60 bytes at Z = 48), so
      the proof reads each cycle's place;
    - jumps_all's loop list is a module global, so a thread pool read other rows' loops (the tool uses processes).
  - Mac trial, gcc-16 arm64, six rows: O 6 of 6 PROVED, P2 6 of 6 PROVED.
- **(d):**
  - mkso (top-of-TU padding, `tests/memfn/timing/r67time_job.sh`) served R-67 (300-kit-r67time) and R-69 v1's 111 and 113.
  - R-71 (`r71_evidence/time/r71t.py` l.191) used a pad object linked before each arm's object. The linker aligns each
    object's `.text` to its own alignment, so the pad is absorbed at every arm whose `.text` is aligned 2**6.
  - R-72 rode R-71's timing.
  - Which arm was pinned needs the Linux objects: OWED to main's run of `linux_place_cmd.sh` (read mode). Nothing changed.
- **(e), from listings:**
  - z0071 (w = d = 0) compiles under P2 to O's code instruction for instruction (gcc-16 arm64), so no text cause is left
    there.
  - g0060 (w > d) has no listing cause: O runs 11 instructions and 1 taken jump, N runs 9 and 1.
  - The hypotheses and their checks (prose's predictor or op-cache state; placement; perf counters) went to main. They need
    Linux timing.
- **The kit, one more change (38d77fe89):** at a vector level, a one-arm site writes no place-clause WL pair. The pair was the
  one arm's byte copy, and simd_floor_check's guard lint read it as inserted text, which was that suite's only red. The spec
  sentence in `match_api.md` and walk_bound rev 4 §2.5 say so.

## STATE AT HANDOFF

- STATE: working, UNFROZEN (R-2, R-3).
  - P2 is the code (6def6554c, plus 38d77fe89's no-pair rule); the package is in WIP commits.
  - The R-3 tools are committed and their Linux command is sent.
  - The last rulings entry applied is R-3.
- Branch `lane/memfn-r69b`, pushed. Nothing was timed.
- Checks on the Mac (gcc-16):
  - make strict clean;
  - REACH 11 of 11 walk-loop sabotage rows;
  - compiler_agnostic 15 of 15;
  - G2 red only on the pre-existing Mac `loops report` floor;
  - simdfloor and rows rerunning after the no-pair change (see the latest commit message for their verdict).
- Left in scratch (`/var/tmp/pcrec-claude/scratch/r69b/`): the texts (`mac/c/{O,N0,P1,P2,...}`), the listings and the
  placement trial (`place/`). All of it can be regenerated.

OWED: main's Linux run of `linux_place_cmd.sh` (the (b) proof and the (d) pinned arms); the P2 x86 bar reading (main's, or a
command from the lane); the 107 build job files (by 18:30); a mech row for wrap_shape_check's `one-arm` clause (id main's);
the squash of the WIP commits into one package commit; the freeze (only on main's word).
