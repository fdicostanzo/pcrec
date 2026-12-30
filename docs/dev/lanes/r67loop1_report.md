# r67loop1 — R-12: the gcc WL arm's start held in range at a RAISE site (review r426 LOOP-1)

Lane r67loop1 (opus), 2026-12-30, branch lane/memfn-r67, worktree worktrees/r67design, from 4c57fae73 (the timed code
was fefe435e8). Mac: gcc-16 16.2 arm64, Apple clang 21. Rulings read: r67design_rulings.md R-1 to R-12, R-D252,
R-D252b, re-read before each commit and long run; the last applied is R-12.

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
- **The spec (D80):** `tuning.md` §2.66¶5 now says neither arm forms a pointer outside the subject.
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

ROW-ID-PENDING. It reverts the clamp: the RAISE branch of START writes `S + C`.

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

## Night job

- `tests/memfn/timing/r67time_job.sh`: N_SHA = 40810e1a3f84ad238750540baf6e0ff2a05d038a (was fefe435e8). It is the
  last commit that moves a timed byte.
- The (A) and (B) bases of `tests/codegen/run_recursion_identity.sh` are self-pinned to 40810e1a3. abi 121 is
  unchanged (D207).
- **The smoke.** It ran on the Mac with rows g0008 (a RAISE row, the clamp in its N text) and g0121 (a table null),
  gcc-16 and `R67T_CYCLES_FROM_NS=1`. Every step ran: the census had 0 findings and the verdict selftest passed. It
  printed:

      R67TIME TIMES N=40810e1a3f84ad238750540baf6e0ff2a05d038a O=a8c7020f0297febfa14ddb05998ed4dd76b8b560 texts=6 manifest-sha256=f8c4c0c42f99a488d0f0c46ee8bccb2af401f6c41b31a17addf406418cdea962
      VERDICT c=FAILS

  That is one judged row in ns on a busy Mac: the job runs end to end, and it is no timing reading
  (`smoke_2row.log`, `smoke_manifest.txt`).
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
| `make test-rxtsource` | RED (see OWED) |

The test-codegen red set (`make: *** [test-codegen] Error 1`) is r67u1's reported base set, item for item:

- K100 (14 of 14);
- case_spelling_identity's empty `.text` cells;
- residual_twins' plant and population;
- SABCOMPILE's 2 rows, S-U11 and S3602. The compile pass has 2646 rows: 2613 compile and 2 are red. S5992's new
  AFTER compiles.

## OWED

OWED-PENDING

## STATE AT HANDOFF

STATE-PENDING
