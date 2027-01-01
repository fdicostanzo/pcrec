# r67loop1 — R-12: the gcc WL arm's start held in range at a RAISE site (review r426 LOOP-1)

Lane r67loop1 (opus), 2026-12-30, branch lane/memfn-r67, worktree worktrees/r67design, from 4c57fae73 (the timed code
was fefe435e8). Mac: gcc-16 16.2 arm64, Apple clang 21. Rulings read: r67design_rulings.md R-1 to R-12, R-D252,
R-D252b, re-read before each commit and long run; the last applied is R-15 (R-13's id S6017, R-14's four items and
R-15's five cloud reds are in this lane too, below).

## Summary

At a RAISE site the statement raises C to |clo| before the loop macro's use. A RAISE site has a core offset clo < 0,
for example a leading `\b`. With N < |clo| (N = 0), the gcc arm's `P = S + C` was a pointer past one past the end.
No byte was read and no answer moved, but forming that pointer is UB (C11 6.5.6p8).

- **The fix.** Where RAISE writes, the gcc arm's start is `S + (C < N ? C : N)`. Everywhere else it stays `S + C`.
- **One fact.** The choice reads the fact RAISE itself reads: `wf_raises(w)`, a core offset below the candidate.
  `wf_raise`, the floor's F read and the start all share that one predicate.
- **What moves.** Against fefe435e8, only the three judged RAISE rows g0008, g0026 and g0040 move, and only in the gcc
  arm. No row of the 606-row census population is a RAISE site, so none of those rows moves.
- **Clang.** Clang is unmoved in tokens and in machine code: 365 of 365, plus 3 of 3 judged rows.
- **The `#else` arm** (today's loop) is byte-identical. It forms no pointer.

## The fix

- **The code:** `memfn/src/window_find.c`.
  - `wf_raises()` is the one predicate. `wf_raise` and `wf_find_reads_fl` now read it too.
  - `wf_loop_define` writes START as clamped where `wf_raises` holds, and plain elsewhere.
  - The section comment is corrected. It no longer says "no pointer outside [S, S + N] is formed" without the RAISE
    case.
- **The design:** `docs/design/memfn/walk_loop.md` is now rev 2.2. In §2.2, the false sentence "C <= N at entry, so
  S + C is at most S + N" is replaced by the RAISE case and its clamp.
- **The spec (D80):** `tuning.md` §2.67¶5 (R-67's section; it was numbered 2.66 when this was written, and R-69's re-base renumbered it) now says neither arm forms a pointer outside the subject.
- **The place condition.** The u3-pair rule needs the WL pair to be a byte copy of OFF's `#else` line. The clamp does
  not conflict with it: the clamp is in the gcc arm only and is chosen from the site's facts, never from the SIMD
  setting, so SIMD-off and SIMD-on texts write the same WL define. The `#else` line is unchanged.
- **Emitted text, g0008** (`\b[\xc7-\xff][A-Z]`). The gcc arm now opens
  `{ const unsigned char *rx_mf1_p = rx_mf1_s + (rx_mf1_c < rx_mf1_n ? rx_mf1_c : rx_mf1_n), *rx_mf1_l = ...`.
  It costs +36 bytes a RAISE site (census: the judged rows add 676 to 696 bytes against the deny, inside §2.66¶3's
  614 to 724).

## Siblings

I searched every kit writer for a pointer formed from S plus an offset, by grep for `%s + %s` and `%s + (` over
memfn/src/*.c, and read each hit. The question was whether any of them forms such a pointer before a bound that
holds after RAISE.

**Count: 1, the R-67 site `wf_loop_define` (fixed here). There are no siblings outside R-67.**

The others, and why each is safe:

| site | why it is in range |
|---|---|
| today's `#else` loop, and the walk macro WV (B-walk) | index arithmetic only (`C + d < N`, `S[C + d]`); no pointer |
| B-walk-table | index only (`K + d < N`) |
| B-memchr (window_find.c `wf_b_search`) | guarded: `P < N ? memchr(S + P, ..) : 0` |
| B-pair (`wf_b_pair`, ofsskip.c `ofs_pair_text`) | `if (p >= N) break;` first; every frontier is below n at its `memchr` |
| D-hors | the bound is tested before `S[C + hl]` |
| the window test's run base (window_test.c), the vector span functions (window_vform.c `S + C`) | asked only after the bound `C + w < N` holds |
| runcmp `S + LO` | not after RAISE: not in E-find's loop |
| vany (the vector any-byte walk) | guarded: `pos >= n` returns first |
| precheck/pffind/ofsskip `memchr(S + x, ..)` | not after RAISE: each guarded by its own `x < n` or `n > x` |

### The kit-wide census (R-13): a start plus a shift formed before the length is compared

The grep:

    grep -nE '"[^"]*(%s|subject|\bs|\bp) \+ (%s|\(|%u|%d|i\b|pos)[^"]*"' memfn/src/*.c

It reads every emitted text in which a base pointer or offset is written plus a shift. It finds 31 lines in 11 files;
I read each one in its writer. Of the 31, **9 form no pointer**: they are integer arithmetic, compares or index forms
(generic.c 96 and 527, mismatch.c 150, 163 and 182, ofsskip.c 370, window_find.c 382, window_text.c 176 and 193).
**22 form a pointer or a `memchr` start:**

| class | count | sites |
|---|---|---|
| formed BEFORE its bound holds, with nothing proving the start <= N | **1** | window_find.c 352/353, START: R-67's, fixed here |
| in range by construction | 2 | window_find.c 349/350, LIM `S + (N > w ? N - w : 0)` |
| guarded on the same line | 6 | window_find.c 78 (`P < N ?`); precheck.c 320 (`N <= LO \|\|` first), 355 and 370 (`N > LO ?`); ofsskip.c 448 and 450 (`while (pos + maxk < n)`) |
| after a guard or bound on an earlier line | 5 | precheck.c 392 (after the gate); ofsskip.c 379 (frontier < n, `if (p >= N) break;` first); window_vform.c 340, 353 and 354 (the span function, asked only after `C + w < N`) |
| the host's start contract (LO <= N, never raised) | 3 | pffind.c 274; runcmp.c 237 and 534 (the run compare, asked after its bound) |
| a vector block load inside a loop bounded by `n - i >= W` (G2's guard-page drivers run them) | 4 | vany.c 169; vrun.c 270, 537 and 546 |

Siblings of LOOP-1's class: **1**, R-67's own. Outside R-67: **0**.

## Census and answers

| run | result | evidence |
|---|---|---|
| full census, 606 rows, `--floor 365 --plants`, BASE a8c7020f0 | `R67CENSUS PASS rows=606 compared=365 nulls=241 stops=0 findings=0 floor=365` | `census.log`, `census_movers.tsv` |
| — clang tokens arm64 / x86 | eq 365 / eq 365 | |
| — clang machine code arm64 -O2 / -O3, x86 -O2 / -O3 | eq 365 at each | |
| — gcc | moved 365 vs the deny (R-67's own move); fold scan ok 365 | |
| — answers | five arms equal at six guard modes with the floor, 365 of 365; plants p92 / p93 / p94 caught 365 / 9 / 91 | |
| the judged rows g0008, g0026, g0040 | tokens and machine code equal on clang 3 of 3; gcc moved 3; anchor 3 of 3 | `census_judged3.log` |
| — its answer leg | 1 of 3: g0026 and g0040 STOP on the FLOOR (a vacuous witness, K35) | see below |
| fefe435e8 against the tip, default and deny, 606 + 190 rows | default movers 3 (g0008, g0026, g0040), every one a RAISE site carrying the clamp; deny movers 0; non-RAISE movers 0 | `movers_vs_fefe435e8.log` and its `.py` |
| emit_sweep, the tip built by gcc-16 against the tip built by clang | 0 movers in every stream (c-default 8958, c-vm 8958, emit-ir 8982, composition 40 artifacts); `emit_sweep: DONE rc=0` | `emit_sweep_gcc_vs_clang.log` |
| D252 check and controls (`tests/memfn/run_class_population.sh`) | 9 passed, 0 failed; d252 8 passed; controls (a) to (d) each red | |
| S5990-S5999 REACH (`REACH_ONLY=1`) at f4c2f88d3 | 10 of 10 REACHED | |

**Why the census floors at two judged rows.** The census's planted subjects come from Python's sre walk of the pattern.
For `\b([\xc5-\xff]{3})\b` and `\b([\x10-\x15]{3})\b`, the walk writes the three bytes without the word bytes that the
two `\b`s need on each side, so no planted subject matches. That is a limit of the census tool's generator; the fix
does not cause it.

**`tests/memfn/walkloop_raise_check.py` carries those rows' answers.** It runs every subject of length 0 to 3 over a
five-byte alphabet drawn from the set, plus the spec's own subjects, in the census's five arms at six guard modes:

| row | matches | five arms equal |
|---|---|---|
| g0008 | 12 | yes |
| g0026 | 3 | yes |
| g0040 | 3 | yes |

Its last line is `walkloop raise: PASS rows=3 failed=0` (`raise_check_tip.log`).

**The pinned test (R-12).** `tests/memfn/walkloop_raise.rxt` has 45 cases.

- **How it was made:** generated by `tests/lib/p2gen.py tests/memfn/walkloop_raise.gen.py` against libpcre2
  (Homebrew's, on the Mac). The g0008 and g0026 blocks are `# pcre2-only`, because Python's str `re` reads
  0xc5-0xff as word bytes.
- **What it covers:** subjects of N = 0..|clo| (|clo| = 1) and on, from start 0 and from starts past the raise.
- **Its groups** are non-capturing, so the harness's default flags reach the loop macro.
- **Results:**
  - The harness passes it under gcc-16 and under clang: 45 of 45.
  - `verify_rxt.py`: 100 %.
  - `run_axes.sh --engine=dfa` on it: 0 mismatches and 0 UNDOCUMENTED refusals. The K35 floor lines are the
    expected subset noise.
- **Guard pages** are the check's: `walkloop_raise_check.py` runs it under the two-sided driver.

## Sabotage row

**S6017** (id from main, R-13). It reverts the clamp: the RAISE branch of START writes `S + C`.

- **Its net is STRUCTURAL.** The net is `tests/memfn/wrap_shape_check.py --form walk-loop`, in the suite simdfloor.
  The shape check's gcc-arm literal now rebuilds START from the USE's own RAISE text (`WL_RAISED`, read from the text,
  never from the kit's plan), and a new witness `\b[\xc7-\xff][A-Z]` must hold the clamped start at every target.
- **Red on the plant** (a plant build at aea2f53b9, the one-line revert):
  - `--every 50`: 8 failures, all at the RAISE witness, 2 a target at 4 targets (`the gcc arm is not the design's
    literal` and `its body does not hold 'rx_mf1_s + (rx_mf1_c < rx_mf1_n ? ..'`); `shape_every50_plant.log`.
  - The tip is green: 34 passed, 0 failed (`shape_every50_tip.log`).
  - `walkloop_raise_check.py` on the plant: 6 SHAPE failures, with the answers EQUAL (`raise_check_plant.log`).
- **No answer leg can be this row's net.**
  - The plant reads no byte, so the census and guard-page arms stay equal on it.
  - gcc-16 `-fsanitize=undefined,pointer-overflow` on the plant's text, at both guard modes, is clean
    (`ubsan_on_plant.log`). UBSan checks for address wrap-around, not for a pointer past its object.
- **Whole corpus at the tip,** `--every 1`:

  | encoding | movers | floor |
  |---|---|---|
  | byte | 220 | 214 |
  | utf8 | 107 | 104 |

  Every mover is in the declared shape, clamp clause included (`shape_walk-loop_every1.log`). The rise over the
  floor is the new .rxt files' patterns.
- **S5992 is re-anchored.** Its BEFORE line was the start's `kb_printf`, which this change rewrote.
- **The row's own run:** `PCREC_BOXLOCK=0 bash tests/mech/run_sabotage_matrix.sh S6017` at e80d2e21f (the commit
  that adds the row) prints `reach:ok(1/1),simdfloor:12fail/44669pass DETECTED`. The 12 are the RAISE witness at 4
  targets x 3 lines. `mech run COMPLETE: 1 rows (unexpected: 0 ..)` (`mech_S6017.log`).
- **The REACH**, by `$PCREC` = the gcc-16-built and the clang-built tip, prints `WL-RAISE-START` on both. The plant's
  pcrec does not print it (its miss line is `no-wl-raise-start`). So the probe tells the clean text from the planted
  one.

## R-14 and R-15 (review r426's other FIX-NOW; the cloud reds at 4c57fae73)

| item | what was done |
|---|---|
| SPEC-1 | `tuning.md` §2.66¶1 and the `walk-loop` row in `registry.md` §6 now state R-9's candidacy: the bytes the position accepts, or else the bytes it refuses, lie within 64 values. They no longer say "the bytes they compare with" |
| JOB-1 | the night job's manifest hashes `*.[ch]`: the generated `.h` is in the timed `.so`, so it counts too |
| CHECK-1 | S5899's REACH greps its BEFORE line's own spelling `_W[VLT][(]`. It prints `1` on the clean tree and `0` on the plant |
| CHECK-2 | S5999's REACH greps its BEFORE line (`const unsigned k = kit_set_cmps(..)`). It prints `LOOP-HOLDS` on the clean tree and `no-loop-holds` on the plant |
| every REACH, both binaries | all 12 rows (S5990-S5999, S6017, S5899) REACH-OK with `$PCREC` = the gcc-16-built and the clang-built tip |
| g2 (test-memfn-g2) | `memfn/tests/g2_vspan.py` counts selector calls where the walk macros EXPAND: in the body and, for each use of an `_MF<h>_W[VLT]` macro the text defines, in that macro's body, transitively. A name the `#if` defines twice counts once a use, and its arms must agree, or the count is -1. No new name was added. Section V alone (`run_g2_win.sh --v`): 2837 passed, 0 failed (`g2_section_v.log`) |
| startset | `manifest_s2_vm_forced.tsv` +6 rows by its own generator (`census_s1.py`, `NO_BENCH=1 MANIFESTS=..`): walkloop_mixed.rxt 8, 20 and 31, and walkloop_raise.rxt 18, 40 and 58. The generator's corpus rows differ from the committed ones by those 6 alone: auto +0, s3_dfa +0 |
| gentimeout | `tests/memfn/run_class_population.sh` sources `scripts/tmpdir.sh` before its `mktemp` (K287's class) |
| rxtsource | CENSUS_FILES/BLOCKS/LINES 405/9633/137440 -> 407/9639/137511; RUNSH_* 379/9626/137421 -> 381/9632/137492. The +2 files are walkloop_mixed.rxt (r67u1's, never pinned) and walkloop_raise.rxt. The figures are the check's own "found" line; `scripts/regen_pins.py` cannot run on the Mac (it reads `/proc`) |
| S5997 (mechrows ANOMALY) | re-planted to compile. The plant writes the define through the use sink on lines of its own (a leading newline), so every artifact builds warning-clean under gcc-16 and clang, and the second definition is token-identical. The plant's window_find.c compiles warning-clean under both compilers. Its suite is simdfloor alone. Red by hand on a plant build at `--every 50`: 56 failures (`text naming a loop macro .. lies outside the declared block and use`) |

**The REACH miss lines.** mech reads each `SAB_REACH_EXPECT` line with `grep -qF`, as a SUBSTRING. A probe whose miss
branch echoes `NO-<expect>` therefore matches its expect either way, so it can never fail. The R-67 rows S5990-S5994,
S5997-S5999 and S6017 had that shape. Their miss lines are now lower case (`no-wl-limit`), which the expect does not
match. The plant-side miss was shown for S5997, S5999, S5899 and S6017.

The same shape outside R-67 (S5667, S5890, S5891, S5950) was REPORTED to the manager, not fixed.

## Night job

- `tests/memfn/timing/r67time_job.sh`: N_SHA = 40810e1a3f84ad238750540baf6e0ff2a05d038a (was fefe435e8). It is the
  last commit that moves a timed byte.
- The (A) and (B) bases of `tests/codegen/run_recursion_identity.sh` are self-pinned to 40810e1a3. abi 121 is
  unchanged (D207).
- **The smoke.** It ran on the Mac with rows g0008 (a RAISE row, the clamp in its N text) and g0121 (a table null),
  gcc-16 and `R67T_CYCLES_FROM_NS=1`. Every step ran: the census had 0 findings and the verdict selftest passed. It
  printed:

      R67TIME TIMES N=40810e1a3f84ad238750540baf6e0ff2a05d038a O=a8c7020f0297febfa14ddb05998ed4dd76b8b560 texts=12 manifest-sha256=59636807fe4cd47dbed21b854e70da99a7884fc31311a83905b82ad50939a2c7
      VERDICT c=FAILS

  That is one judged row in ns on a busy Mac: the job runs end to end, and it is no timing reading
  (`smoke_2row.log`, `smoke_manifest.txt`). The manifest now hashes 12 texts, `.c` and `.h` (JOB-1). The first smoke,
  before JOB-1, hashed the 6 `.c` alone (`texts=6 manifest-sha256=f8c4c0c4..`).
- Any verdict from the old N_SHA fefe435e8 is VOID (R-8 (1)), since g0008/g0026/g0040's N texts moved.

## Checks run

Every check ran on the Mac at the tip build (gcc-16) unless the row says otherwise.

| check | result |
|---|---|
| `make CC=gcc-16` | built |
| `make strict CC=gcc-16` | clean |
| `make test-codegen CC=gcc-16` | red, with r67u1's base red set and nothing more (details below) |
| `make -s test-plan-lint` | 2 passed, 0 failed |
| `make -s test-spec-history` | 11 passed, 0 failed |
| `python3 scripts/m6read_check_sab_anchors.py` | first run: 1 stale (S5992); after the re-anchor, all runner plants apply |
| the harness on walkloop_raise.rxt, gcc-16 and clang | 45 passed, 0 failed each |
| `verify_rxt.py` on walkloop_raise.rxt | 100 % (31 pcre2-only blocks skipped by design) |
| `run_axes.sh --engine=dfa` on walkloop_raise.rxt and walkloop_mixed.rxt | 0 mismatches, 0 UNDOCUMENTED refusals; K35 floor lines only (a file subset) |
| `tests/compound/check_admitted.py` | PASS (105 admitted, manifest 105) |
| `tests/memfn/run_class_population.sh` (D252) | 9 passed, 0 failed |
| wrap_shape_check walk-loop `--every 1` | 34 passed, 0 failed (byte 220 / utf8 107 movers) |
| `make test-gentimeout CC=gcc-16` (R-15) | GREEN: `checks failed: 0`, RC 0 |
| `make test-startset CC=gcc-16` (R-15) | GREEN: RC 0; `[vm-movers] vm: movers == manifest_s2_vm_forced.tsv by ID (.. 0 off-diagonal ..)` |
| `make test-rxtsource CC=gcc-16` (R-15), after the re-pin | `make: *** [test-rxtsource] Error 1`, with 2 reds left, both reds of the base fefe435e8 on this Mac: `C3: verify_rxt.py reported failures` (global.rxt line 964, `\B` on `""`: python 3.9's `re.finditer`) and `K255 .. does not name: '[value-shape] /var/tmp'` (the Mac's `/var/tmp` is a link). Every population pin is green (`sec_test-rxtsource.log`; base `rxtsource_base_fefe435e8.log`) |
| `make test-memfn-g2 CC=gcc-16` (R-15) | `make: *** [test-memfn-g2] Error 1`, `checks failed: 5`, all of them the Mac host's base set (lc1afix_report.md: window plain and traced, `loops report 5 < 7`, 2 each; find-any `kernels 40 < floor 96` and one-member `sites 160 < floor 384`, both x86 floors; rows (b) `fn/mfind-w16 fn/mfind-w32`). No other FAIL line. The cloud red R-15 named, the selector-call count, is green in the run and alone (`g2_section_v.log`). The x86 cloud shard is the judge (`sec_test-memfn-g2.log`) |

The test-codegen red set (`make: *** [test-codegen] Error 1`) is r67u1's reported base set, item for item:

- K100 (14 of 14);
- case_spelling_identity's empty `.text` cells;
- residual_twins' plant and population;
- SABCOMPILE's 2 rows, S-U11 and S3602. The compile pass has 2646 rows: 2613 compile and 2 are red. S5992's new
  AFTER compiles.

## OWED

- **Linux pins.** `scripts/regen_pins.py` reads `/proc` and cannot run on the Mac. The rxtsource pins were set by hand
  from the check's own "found" figures; the Linux or cloud run confirms them.
- **The walk-loop counts.** The `MEMFN_CLASS`/emit_sweep walk-loop counts move by walkloop_raise.rxt's 3 patterns. If the
  cloud axes run pins them by number, it is a re-pin.
- **The REACH miss line outside R-67.** S5667, S5890, S5891 and S5950 have the vacuous `NO-<expect>` miss line. I
  reported them to main and did not fix them here.
- **The Mac base reds.** test-rxtsource (C3 global.rxt `\B`, K255 `/var/tmp`), test-memfn-g2 (5, x86 floors and
  Linux-measured floors) and test-codegen (r67u1's set) are reds on this host only, unchanged by this lane.
- **The timing.** The night job (N_SHA 40810e1a3) is main's to queue, on the x86 box.

## STATE AT HANDOFF

- The last ruling applied is R-15. The fixed code is 40810e1a3 (memfn/src/window_find.c, unchanged since). Every later
  commit is tests, rows, pins and docs.
- The Mac suite lock is released by this lane at hand-back.
- The scratch worktrees under /var/tmp/pcrec-claude/scratch/r67loop1/ (plant, fefe, base, tipc and job/wt) are
  registered git worktrees. I left them for the manager's `scripts/wtprune`; nothing was removed by hand.
- No background runs are left.
- OWED: none of the brief's items is left undone. The OWED section lists confirmations that need the Linux box, the cloud and main.

## Addendum (resumed for two checks, 2026-12-30 17:29-17:35; evidence only, no code)

**UBSan on the answers, fixed code 40810e1a3** (`ubsan_answers_tip.log`). The compilers were wrappers,
`san_gcc-ubsan.sh` and `san_clang-ubsan.sh`: gcc-16 and Apple clang, each with
`-fsanitize=undefined,pointer-overflow -fno-sanitize-recover=all`. Their control, `san_control.c`, wraps a pointer, and
both trap it (rc 134).
- The harness on walkloop_mixed.rxt + walkloop_raise.rxt: 71 passed, 0 failed, under each compiler.
- walkloop_raise_check.py, all 5 arms built with those wrappers: `walkloop raise: PASS rows=3 failed=0` (matches 12/3/3,
  5 arms x 6 modes equal).
- No `runtime error` line anywhere.

**The bigram lines.** The three `'bigram' is not an analysis-bundle directive` lines on cloud shard 16 are not a defect
of their own. When the W23-S7 corpus-control check in test-rxtsource fails, it dumps every refused head. The three
golden files that hold `bigram` are refused by design (the findings design, its section 16). The check failed only because the population moved
(402 entry files, 401 wanted: walkloop_mixed.rxt, never pinned). At the re-pinned tip it reads
`PASS: W23-S7 corpus control: entry files: 403`, and the lines do not print.
- At base a8c7020f0 (`rxtsource_base_a8c7020f0.log`) the population pins hold, so 0 bigram lines print. It is red on C1
  leg A != leg B and C1 leg B != leg C, and on the two Mac reds the tip shares (C3, K255). So the population reds the
  triage saw arrive with R-67, and the tip clears them.
- The two C1 leg reds belong to base a8c7020f0 and are gone at the tip.

**ASan and UBSan over the emitted matchers, widened (17:33-17:44).** The fixed code is 40810e1a3, under gcc-16 and
clang. For ASan the compilers were wrappers, `san_gcc-asan.sh` and `san_clang-asan.sh` (`-fsanitize=address`,
`ASAN_OPTIONS=detect_leaks=0:abort_on_error=1`). Their control, `san_asan_control.c`, overflows the heap, and both catch
it (rc 134). UBSan used the wrappers above.

| leg | ASan | UBSan (pointer-overflow on) |
|---|---|---|
| harness, walkloop_mixed.rxt + walkloop_raise.rxt, gcc-16 / clang | 71/0, 71/0 | 71/0, 71/0 |
| walkloop_raise_check.py, 5 arms x 6 guard modes, N = 0..3 | PASS 3/3 | PASS 3/3 |
| r67_census.py, the 606 rows: the five answer arms at six guard modes, every arm sanitized | `R67CENSUS PASS rows=606 compared=365 .. stops=0 findings=0`, answers 365 of 365 | the same, 365 of 365 |

There is no sanitizer report in any log (`asan_answers_tip.log`, `census_asan.log`, `census_ubsan.log`,
`ubsan_answers_tip.log`).
