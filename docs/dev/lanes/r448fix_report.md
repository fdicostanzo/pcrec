# r448fix: review r448's findings on R-69's build, fixed as main ruled them (R-10)

Lane r448fix (opus), 2027-01-01, on the Mac: gcc-16 on arm64, clang native. Branch `lane/memfn-r69`, worktree `worktrees/r69d`,
from tip 377f2ebde. Charter: `docs/dev/lanes/r69d_rulings.md` R-10 (R-0 to R-9 bind). The review:
`worktrees/memfn-r64/docs/dev/reviews/2027-01-01-r448-memfn-walkbound-code.md` and its directory, read there. The draw was
not read.

## STATE AT HANDOFF

- OWED: nothing queued on the box. The x86 vector-answer leg (item 5) is main's, on Linux, with the command below. The identity
  pins and regen_pins are main's (item 8). Last ruling read: R-10.
- **NO EMITTED BYTE MOVED (item 7).** `scripts/emit_sweep.py`, reference 2e68a0b40 (built by the sweep from `git archive`),
  working the fix build: 0 movers in every stream of every run (table below). The FROZEN TEXT stays 2e68a0b40. The swept binary
  was built at 829a118c2; `git diff --stat 829a118c2..<tip> -- src cli lib memfn/src memfn/include include shared Makefile` is
  empty, so the tip builds the same program.
- Every built-source change in this lane is a C COMMENT (memfn/src/window_find.c: the owner's comment's words, and the slot
  order note). Everything else is checks, evidence and documents.
- **Mac checks:** all at the tip build (CC=gcc-16).
  - `make strict`: clean.
  - `make test-memfn-simdfloor`: 45,371 passed, 0 failed. The walk-loop corpus is at its floors, 222/108, at `--every 1`. The
    per-clause controls and the lint's three WL plants are red at every vector target.
  - `make test-memfn-stamps`: 43 passed, 41 failed. These are the same 41 LIBC rows (gcc-16 calls memset: 40 rows and the
    "and 239 more" line) that r69build recorded at main c51bc6c0a on the Mac, so they were there before this lane.
  - `wrap_shape_check.py --form walk-loop`: 86 passed, 0 failed (`--every 100000`; the full run is inside simdfloor).
    `--form walk-vector`: 18 passed, 18 at 377f2ebde's script too.
  - D252 (`compiler_agnostic_check.py`): 15 passed, 0 failed.
  - `m6read_check_sab_anchors.py`: every anchor applies.
  - `make test-plan-lint` and `make test-spec-history`: green.
  - `summary_lint --drift`: one drift, docs/summary/testing.md against full_suite_ledger.md. This lane did not cause it.
  - S5892: REACH_ONLY reads REACHED, and the full row reads DETECTED.

## The one x86 command (item 5; main runs it on Linux, at the fix tip, from the worktree root after `make`)

    bash docs/dev/lanes/r69build_evidence/vecans/run.sh build/pcrec /var/tmp/pcrec-$(id -un)/scratch/r448fix/vecans_x86 x86-64=gcc x86-64-v3=gcc

Exact-size heap subjects (`malloc(m)`, no slack), every start 0..m, ASan on all three builds (vec, off, old), each answer against
libpcre2, the cells in parallel (`VECANS_JOBS`, default the cores). Last line `vecans: COMPLETE cells 16 differ 0 red 0` is the
pass. It needs `pcre2.h` and `-lpcre2-8` (pkg-config, else `P2_CFLAGS`/`P2_LIBS`). Each cell names the arm each side runs: on a
gcc leg `off` runs the mended gcc arm, and `vec` runs the PLACE CLAUSE's one-arm `#else` line (as under every compiler).

## By id (every r448 finding)

| id | ruled | what was done | commit |
|---|---|---|---|
| ROWS-3 | FIX-NOW | S5892's REACH counts `^#undef RX_MF[0-9]*_WV$`, not every `#undef`; REACH_ONLY on HEAD: REACHED (ONE-PAIR); the row run once on the Mac at 75eb69e15 (`PCREC_BOXLOCK=0 bash tests/mech/run_sabotage_matrix.sh S5892`): reach ok(1/1), simdfloor 2340 fail / 44164 pass, DETECTED (`r448fix_evidence/s5892_row.txt`) | 8b6924daa |
| SHAPE-1 | FIX-NOW | per-clause control `[undo]`: the bound written from d in every WL arm, red by the undo alone | 8b6924daa |
| SHAPE-2 | FIX-NOW | `[pair-copy]` at armv8-a: the one-arm's bound cut, GUARDED kept | 8b6924daa |
| SHAPE-3 | FIX-NOW | every control runs at the portable layout and at armv8-a; `[pair-dropped]` added | 8b6924daa |
| SHAPE-4 | FIX-NOW | `[redefined]` (iii) planted in both texts: red by the clause alone | 8b6924daa |
| SHAPE-5 | FIX-NOW | `[bound-folded]` on S6075's text and `[class]` assert the two named lines | 8b6924daa |
| ROWS-4 | FIX-NOW | WL_PLANTS: one plant per admission clause (1) copy, (2) place, (3) walk pair, judged by the clause's own line | 8b6924daa |
| ROWS-2 | FIX-NOW | READERS reads every code mention of the name; three controls (a `#define` wrapper, a pointer in a row array, a non-static array) | 352e78335 |
| CONTRACT-1 | FIX-NOW | "up to 1.27 times today's cycles on the 13 cells at one and two compares", citing cause.md's RESULTS night column: the comment, tuning §2.67¶2, walk_bound.md §6.1 | 30a4d2e58, 829a118c2 |
| CONTRACT-3 | FIX-NOW | "a later compiler owes a timing too, because the check reads our text only": the comment, the check header, tuning §2.67¶2, walk_bound.md §6.1 | 30a4d2e58, 829a118c2 |
| CONTRACT-2 | FIX-NOW | tuning §2.67¶3: 649 to 718 is the census's range, not a bound; larger with more compares, at d > 0 and at a RAISE site; 723 and 744 measured at the tip | 30a4d2e58 |
| EMIT-1 | FIX-NOW | vecans remade: exact-size heap subjects, every start, ASan, libpcre2, a charter line naming each side's arm | 2f1bf49ac |
| EMIT-2 | FIX-NOW | ONE x86 command (run.sh's header, above); the old OWED line marked superseded | 2f1bf49ac |
| ROWS-1 | FIX-NOW | tests/memfn/timing/CLAUDE.md: plants p92 and p93 (p94 left with the bit test) | 30a4d2e58 |
| IDENT-3 | FIX-NOW | tests/axes/memfn_arm.py: walk-loop cites tuning §2.67 | 30a4d2e58 |
| IDENT-1 | DOC | cblock_identity.txt and walk_bound.md §4.1: at A leg 3 reaches the two-arm branch only; the one-arm branch's evidence is unit B's | de67c46d6, c7646daa9 |
| IDENT-2 | DOC | cblock_identity.txt quotes the trimmed `control-shape:` line, names the stderr DIR rewrite and the over-determined control; cblock_identity.py's docstring names the rewrite | de67c46d6, c7646daa9 |
| HOUSE-3 | DOC | a comment at wf_find_define's slot sequence: the fn slot's define before the loop slot's, and the fused path | 30a4d2e58 |
| HOUSE-6 | NOTED; folded into item 5 | vecans cells run in parallel | 2f1bf49ac |
| EMIT-3 | NOTED | nothing | — |
| HOUSE-1 | NOTED | nothing | — |
| HOUSE-2 | NOTED | nothing | — |
| HOUSE-5 | NOTED (no plan row, R-10 item 6) | nothing | — |
| HOUSE-4 | REJECTED | nothing | — |
| lessons (item 6) | the first two accepted | in `docs/dev/guide/addenda/kit.md`, the kit's own guide addendum: memfn/docs/journal.md (the guide's start, "addenda/kit.md (mine)") and memfn/docs/responses.md (the measurement-card rule "for main's guide (critics.md / addenda/kit.md)") name it as where the kit's rules go | d40b24915 |

Also: `make test-spec-history` had two reds already at 377f2ebde (tuning §2.67¶2's "lane r69why", a narrative marker; and
r67loop1_report.md citing §2.66¶5, R-67's section that the re-base renumbered 2.67). Both fixed, no byte: 75eb69e15.

## Item 4: the per-clause tables

### The hard gate (wrap_shape_check.py, walk-loop form)

Each control is run on `\d{8}` (d = 0 < w) at the portable layout and at armv8-a, and must be red by EXACTLY its declared set.
The set holds the clause, so deleting the clause fails its own control even where another clause reds the same text.
`shapemut.py` deletes each clause in turn: 22 of 22 fail their own control (`r448fix_evidence/shapemut.txt`). The run's lines
are in `r448fix_evidence/controls_walkloop.txt` (86 passed, 0 failed). The two older controls stay at the d > 0 witness: the
bound cut and LIM written with w, each red by `[literal]`.

| clause | control | red by (declared, held) | portable | armv8-a |
|---|---|---|---|---|
| no-walk-macro | (i) every walk-macro line ahead of the block cut | no-walk-macro, stray, undo | red | red |
| place | the block moved into the function body | place | red | red |
| pair-at-scalar | a one-arm pair written where no level's walk is in force | guarded, pair-at-scalar | red | N/A |
| pair-dropped | the PLACE CLAUSE's pair dropped (its GUARDED bytes with it) | pair-dropped | N/A | red |
| pair-copy | the one-arm's window bound cut (the live loop at a vector level) | pair-copy | N/A | red |
| guarded | SIMD_GUARDED_BYTES written under the pair's bytes | guarded, undo | N/A | red |
| else-arm | the #else arm's advance cut | else-arm, stray, undo | red | red |
| not-b-walk | the walk macro's body not B-walk's (both texts) | not-b-walk | red | red |
| band | the walk's stop test at five compares (both texts) | band | red | red |
| not-chain | the walk's stop test not a compare chain (both texts) | not-chain | red | red |
| bound-folded | the gcc arm written as R-67's first form (S6075's text) | bound-folded | red | red |
| literal | the gcc arm's window bound cut | literal | red | red |
| redefined | (iii) the walk macro redefined between the block and the use (both texts) | redefined | red | red |
| uses | the use written twice | undo, uses | red | red |
| stray | a loop macro's name outside the block and the use (both texts) | stray | red | red |
| undo | the window bound written from d (0) in every WL arm (SHAPE-1) | undo | red | red |
| move-call | a mover holding no loop macro's use | move-call, undo | red | red |
| class | the witness declared at another class | class | red | red |
| holds | the witness's body without the substring it names | holds | red | red |
| no-move | a witness that does not move | no-move | red | red |
| null-no-walk | a null with no walk macro | null-no-walk | red | red |
| null-text | a null holding the loop macro | null-text | red | red |

N/A: the portable layout writes no one-arm pair and no GUARDED count; a vector level's walk is always in force at armv8-a.

### The lint (simd_floor_check.py, the one-arm WL pair's admission)

One plant per admission clause of `wl_pairs`, judged by the line only that clause writes. The portable layout writes no pair, so
the lint runs at the vector targets only: all three, not only one. `lintmut.py` deletes each clause in turn
(`r448fix_evidence/lintmut.txt`): the as-built text stays green, and each deletion turns its own control, and only its own,
"NOT" at x86-64, x86-64-v3 and armv8-a.

| clause | plant | its own line | x86-64 | x86-64-v3 | armv8-a |
|---|---|---|---|---|---|
| (1) the `#define` is the `#else` line's byte copy | the one-arm's window bound cut | `guard lint: '#define ..._WL(...' inserted` | red | red | red |
| (2) the pair stands directly after its block | the pair moved ahead of the WT line (R-8 (a)) | `... does not stand directly after its block` | red | red | red |
| (3) the site's walk pair is admitted | the walk pair renamed to `_MF9_WV` | `... stands at a site with no admitted walk pair` | red | red | red |

## Item 7: emit_sweep, 2e68a0b40 against the fix build (0 movers)

Command per row: `PCREC_BOXLOCK=0 CC=gcc-16 python3 -I scripts/emit_sweep.py --tree <worktree> --ref 2e68a0b40 --bin <fix build>
--jobs 4 [row's flags]`; the driver is `r448fix_evidence/sweep/run_sweeps.sh`, the logs `r448fix_evidence/sweep/*.log`.

| run | flags (both sides) | streams (real run) | movers | self-check | rc |
|---|---|---|---|---|---|
| default | none | all 11: c-default 9,066 reach, c-vm 8,985, emit-ir-vm 9,009, facts 9,081, emit-ir-auto x4 9,749, stderr 9,749, composition 40 of 541, dumps 7 | 0 in every stream, 0 asymmetric | PASSED | 0 |
| deny | `--memfn=no-walk-loop` | the same 11, same reach | 0 | PASSED | 0 |
| von_x86-64 | `-fmemfn-simd=x86-64` | c-default 9,066, c-vm 8,985 | 0 | PASSED | 0 |
| deny_x86-64 | `-fmemfn-simd=x86-64 --memfn=no-walk-loop` | the same | 0 | PASSED | 1 * |
| von_x86-64-v3 | `-fmemfn-simd=x86-64-v3` | the same | 0 | PASSED | 1 * |
| deny_x86-64-v3 | `-fmemfn-simd=x86-64-v3 --memfn=no-walk-loop` | the same | 0 | PASSED | 1 * |
| von_armv8-a | `-fmemfn-simd=armv8-a` | the same | 0 | PASSED | 1 * |
| deny_armv8-a | `-fmemfn-simd=armv8-a --memfn=no-walk-loop` | the same | 0 | PASSED | 1 * |

\* rc 1 comes from the one-binary arms table only: that arm (flag set) has no DIFFER floor pinned in emit_sweep
(`NO DIFFER FLOOR PINNED`). The counts are equal on both sides: 396/396 at x86-64, 523/523 at x86-64-v3, 443/443 at armv8-a
(c-default), and 35/35 (c-vm). The identity streams read 0 movers and 0 asymmetric at full reach.
Total: 8 runs, 38 real-run streams, 0 movers.

## Item 5 on the Mac

`r448fix_evidence/vecans_mac.txt`: armv8-a under gcc-16 and clang, 8 witnesses, 16 cells, 334,796 libpcre2 cases a side a cell,
0 differ, 0 ASan reports, vec/off/old byte-equal. The controls are red. The gcc arm's LIM planted to `S + N + 1` stops with an
ASan heap-buffer-overflow. Under clang the same plant stays green, as it must, because clang runs the `#else` arm. The one-arm's
bound cut under clang stops with an ASan heap-buffer-overflow. A libpcre2 pattern other than the artifact's differs (65,535). The
Mac has no x86 libpcre2, so no x86 cell ran here.

## Findings of this lane

1. `scripts/borrowtree` refuses on the Mac: "/var/tmp/pcrec-claude: Not a directory (a link, or not there)". `/var` is a link to
   `/private/var`. r69build reported the same. So the 2e68a0b40 reference was built by emit_sweep's own `--ref` (`git archive`
   into the sweep's out directory).
2. The two test-spec-history reds above were already at 377f2ebde. This lane did not make them.
