# Lane neonn4: NEON V unit N4, the Mac's card tooling (no timing)

Lane `neonn4` (sonnet), branch `lane/neonn4`, cut from the kit branch at bc98f6507. Box: the Mac (Apple M1 Max, arm64),
`gcc-16` (GNU, Homebrew 16.2) and Apple clang 21. Scope: `memfn/` tooling only (cards.py, c6n_rule.md, the two guides, the card
table's comment); NO emitted byte moved (no `src/`, `cli/`, `lib/` or `memfn/src` edit), NO timing of any kind (no card time
run, no benchmark; the warm-up spin program is compiled by a row and never run).

## Summary

- `cards.py` has the Darwin box path: layer rows `on-a64`, `off-a64`, `on-a64-clang`; the V-body arm
  (`--memfn=no-span-vector-q16`) in `arm_flags`; three cards `C6N` (V-N, H64, H64.b, V-body at `on-a64`; the GATED one),
  `C6Ni` (V-off, H64-off at `off-a64`) and `C6Nc` (V-N-clang, H64-clang at `on-a64-clang`), the last two REPORTED, never gated
  (neon_v.md §6.2); `C6N_DISJOINT` (V-body joins; the re-read's round-2 pool against the first pass); the Darwin timer
  (`time --prepare` / `time` / `time --dry`), the RECORD's added fields and their reader (`c6n_read`, `c6n_header_check`),
  the decider (`c6n_*`, over C6's own `c6_arm`/`c6_pass`/`c6_cell`/`c6_decide`/`c6_owes`/`_standing`) and `c6ndecide`.
- The failing-depth histogram has its NEW instrumented build (`depth_instrument`, `c6_reach_depth`): a counter at every failure
  point of V-N's block loop beside the reach counter.
- `c6n_rule.md`'s fenced block gained the §6.3/§6.5 clauses' remaining text, the warm-up spin's definition, the P-core reference
  as an `UNMEASURED DEFAULT:` placeholder (D149; the timing run replaces it), MEASURE-1's BUSY reader and calibrated NIVCSW_MAX,
  MEASURE-3's three real patterns by text. Its sha moved (`aa50856b5cf79d86` at this commit; computed, never typed).
- `cards.py c6selftest --only c6n`: 111 rows, 0 failed (47 drill rows, 15 mutant rows: m1..m15, two declared EQUIVALENT
  with their reasons, 13 killed, 0 survive). The full `c6selftest` on the Mac runs those rows first, then dies where it died
  before my change (an x86 `time --prepare` plant compiles x86 text on arm64): 177 ok rows, 0 FAIL rows, then the traceback.
  That is the K187 family's neighbour, not fixed here.
- EMITTED-1 is CONFIRMED from the generated assembly only (below); the gcc-16 whole-search reading at K 31 hit-sparse is a
  declared cell of the timing run (C6N next to C6Nc, six cells), not run.

## Cards Darwin rows

PREMISE TEST (run first, before any edit, at bc98f6507 on the Mac): `CC=gcc-16 python3 -I -B memfn/tests/span_forms/cards.py plan`
listed 0 lines naming `a64` (grep count 0); `... dry RUNDIR --cards C6` failed to BUILD every x86 cell on the Mac
(`#pragma GCC target("avx2")` is not valid on arm64), as expected: no `on-a64` row existed. Plan after the change: x86 lines
byte-identical (the diff of the plan before and after, ignoring the added C6N lines and the added C6-N block, is empty).

(a) Rows, arms, pools, launch order
- Layers (`LAYER`): `on-a64` ([`-fmemfn-simd=armv8-a`], gcc-16, -O2), `off-a64` (SIMD off), `on-a64-clang` (Apple clang -O2).
  Pool alignment variants (`ALIGNS`): gcc `-falign-functions=16` / that plus loops, jumps, labels 16; clang
  `[]` / `-falign-functions=16 -mllvm -align-all-nofallthru-blocks=4`. Both found by `dry`'s pool proof (first tries refused
  11 of 54 pools: gcc's default function alignment on arm64 snaps the prelude's 16-B moves back; Apple clang has no
  `-align-loops`). `layout_of` reads Mach-O (`_rxa_search`, the out-of-line `_rxa__search` behind clang's one-branch stub,
  arm64 branch mnemonics).
- `arm_flags`: `V-N` (default), `H64` (`--memfn=no-span-vector`), `H64.b` (H64's text, own pool), `V-body`
  (`--memfn=no-span-vector-q16`, own pool via `POOL_SALT`). `C6N_DISJOINT` is 10 pairs (C6's, V for V-N, V-body's re-time pair, and
  round 2 against round 0 for every arm). `arm_pool` now also avoids every earlier round's exes (round 2), after `time --dry`
  caught one exe belonging to two pools (a WiringFault).
- Launch order: `round_arms` was already arm-generic; row `(a) launch_order` pins 52 cells x 4 arms x 5 launches = 1040 and V-body
  five times in every cell.
- `cells()` omits the a64 cards unless named, so every x86 population and every Linux command is unchanged; on Darwin `dry` and
  `time --prepare` default to the a64 cards.
- `dry` (Mac, default = C6N, C6Ni, C6Nc): 352 cells built and gated, 0 failures, 46 distinct compiles, 54 pools x 4 variants proved,
  0 refused (counts in Validation). Its checks (a)-(c) each print a line: (a) the V-body arm check
  (`check_c6n_body`: V-body is the wrapper + `__body` alone, differs from V-N and from H64) and the layer/arm texts
  (`check_c6_texts` per family stamp: x86 `w32`, a64 `q16`); (b) the pool proofs and, through `time --prepare` / `time --dry`
  (run on `--patterns c6_hex32,c6_dig32`), the record; (c) the failing-depth histogram ("72 of 124 cells carry one", buckets
  sum to the span calls inside `c6_reach_depth`, HIT non-zero at hit-dense, a DEPTH CONTROL for a SIMD layer with none).

(b) The RECORD's added fields and their reader
- Per cell: `ratio` lines (V-N/H64, V-N/V-body, H64.b/H64 from the first pass's medians); the reader RECOMPUTES them from the rows and
  REFUSES a record whose line differs (a field with no reader is a field nobody checks). Per cell `depth` lines.
- Per launch attempt: `attempt` lines (pass, cell, arm, attempt number, spin rate it/ms, QoS class, core class P/E, ru_nivcsw,
  void reason); `load` lines (run start and each cell's start, BUSY flag); `#qc` (calibrated NIVCSW_MAX, reference, floor).
- `c6n_header` / `c6n_header_check` (`#c6n`: rule, rule710, harness, form `span-vector-q16`, binary, `spin=` (sha of the spin
  program), widths, run, cc.<layer>); the reader refuses a stale rule sha, another spin program, a missing re-time or re-read where the
  writer's own `c6n_owes` / `c6n_unread_first` say one is owed, an exe outside its recorded pool, a re-time/re-read that ran a
  first-pass exe, an unknown line, a missing `#end`. The three passes are `first`, `retime`, `reread` (pool rounds 0, 1, 2).

(c) Failing-depth histogram: `depth_instrument` reads V-N's block loop exactly (refuses a loop it cannot read) and plants
`c6_depth[j]++` at each failure point; bucket j = the j-th block failed, last bucket HIT. A SIMD-off layer has no loop: `-`.

(d) `time` on the C6N cards (Darwin): no taskset (`prepare_cell`'s argv is the bare exe on a64 layers, `argv_exe`), warm-up spin
before every attempt (`c6n_spin`, a C program built under gcc-16), void on spin / on ru_nivcsw (re-launched up to `QC_RETIMES`),
re-time of all four arms (trigger-owed), the re-read, the record, and the verdict read back through `c6ndecide`.
`time --dry --dry-model tie|exercise|espin|ecore`: no clock (the guard counts clock calls 0). A non-dry `time` is REFUSED while the
reference is the placeholder.

## Rule fixes

c6n_rule.md (the fenced block; shas computed):
- Written into the block: the warm-up spin's definition; the P-core reference as `1000000 UNMEASURED DEFAULT:` (not a measurement: the
  value is the order of r212's reading with a different loop; the timing run's first stage replaces it with the median of 5
  `c6n_spin` launches BEFORE any timing, which moves the sha and is why a record under the placeholder's sha is refused);
  the VOID ATTEMPT and REFUSED clauses now also refuse an `UNMEASURED DEFAULT:` reference and a BUSY start; the RECORD's added lines.
- MEASURE-1: LOADAVG_MAX 2.0's BUSY flag now has a reader: the verdict is prefixed `BUSY: ` (as TRUNCATED is) naming the cells, ACCEPTANCE
  refuses a BUSY record (`NOT ACCEPTED: BUSY ...`), a BUSY sample at the run's start REFUSES the run. NIVCSW_MAX 20 was a fixed number
  where 710's analogue is calibrated: it is now CALIBRATED at the run's quiet sample (`c6n_niv_max`: min(NIVCSW_CAP 20, max(2, 2 x the
  calibration's max), scaled by launch seconds over the calibration's mean); 20 stays only as a labelled ceiling (`NIVCSW_CAP`,
  UNMEASURED DEFAULT:). Drilled: row `MEASURE-1 NIVCSW_MAX is calibrated`, drill `MEASURE-1 [m15]` (a new mutant: the BUSY flag read by
  nobody), record rows for a BUSY cell and a BUSY start.
- MEASURE-2: `c6selftest` compares the rule's CONSTANTS (every `NAME number` of its clause, parsed) to cards.py's module constants, to
  `docs/design/memfn/neon_v/c6n_drill.py`'s literals (TRIGGER, SPIN_FLOOR, SPIN_VOID_MAX) and to neon_v.md §9's register (TRIGGER,
  SPIN_VOID_MAX, the spin-rate floor, the warm-up ms), mechanically, plus a pinned literal set for the clause itself (K35).
  LOADAVG_MAX and NIVCSW_CAP are not in §9's table (named in the rule only): stated, not compared.
- MEASURE-3: the garbled REAL/SYNTHETIC sentence now states the three real patterns by text (`[0-9a-f]{32}` window,
  `\b[0-9a-f]{32}\b` with --features all window, `\d{32}` scan, k 31, width 32), and a row compares the parsed texts to `PATTERNS[p][0]`
  of `C6_REAL`, with width, k and role.

## EMITTED-1

Claim (r224): under gcc-16 the q16 tables (`m`, `bb`) are reloaded per CANDIDATE in the caller's skip loop, whereas Apple clang
hoists them. CONFIRMED, from generated assembly only (no clock). Commands (scratch, nothing committed):

    build/pcrec -p rxa --features all --window-search-width=32 -fmemfn-simd=armv8-a -o dig.c --pattern '\d{32}'     # K 31, scan site, hit-sparse
    gcc-16 -std=gnu11 -w -O2 -march=armv8-a -S -o dig.gcc16.s dig.c      (dig.c prefixed with stddef/stdint/string includes)
    clang  -std=gnu11 -w -O2 -S -o dig.clang.s dig.c

- gcc-16, function `rxa__search`: the skip loop (`L18`/`L20`: `ldrb; sub; and; cmp; bhi`, two induction variables `x2`, `x4`) falls through
  to the block at `L29`, which executes `ldr q30, [x7, lC0@PAGEOFF]` (m's low 16 B), `movi v31.4s, 0` (m's high half is zero) and
  `ldr q26, [x6, lC1@PAGEOFF]` (bb) EVERY time a candidate reaches it: 2 loads + 1 movi per candidate, inside the loop. Only the
  constant `movi v29.16b, 0x7` and the two `adrp`s are hoisted.
- Apple clang, `rxa_search` (it inlines `rxa__search`): `ldr q0 (lCPI0_0)`, `movi.2d v1, 0`, `movi.16b v2, #7`, `ldr q3 (lCPI0_1)` all sit in
  `LBB0_2`, BEFORE the loop; the candidate block (`%bb.9`/`%bb.10`) has none. The skip loop has one induction variable.
- So the reload is gcc-16's text-to-assembly response, not a property of the emitted C. It adds 3 instructions per candidate (not per
  skipped byte); how much it costs is a timing question, so it is a declared cell below. The two-induction-variable skip loop is the
  separate effect §13 item 9 SUSPECTED (this asm of the same pattern agrees with it).
- DECLARED CELL for the timing run (`C6N_EMITTED1`, six cells, in `plan`'s output and in the report of `c6ndecide`): the gcc-16
  whole-search reading at K 31 hit-sparse, `random` and `miss-heavy` at each real site (`c6_hex32`, `c6_hexb32`, `c6_dig32`), C6N
  (`on-a64`, gcc-16) beside the same cell in C6Nc (`on-a64-clang`): `c6ndecide` prints the gcc-16 V-N/H64 next to the clang V-N/H64.
  REPORTED as the compiler axis, never gated. A row checks the six are cells of both cards. NOT RUN.
- OPTIONS, not built (a fix is a byte move: a pcrec abi event, out of scope): (1) `m`/`bb` at file scope: removes nothing by itself, since
  gcc already loads constant data it did not hoist; unlikely to change the decision, would need an asm look first; (2) emit the two
  `vld1q_u8` loads once in the caller's scan prologue (a per-search `t`/`b` the selector receives): explicit invariants, but a change
  of the selector's signature at every NEON V site and of the caller's text (pcrec's F-5, the skip loop's owner). Neither before the
  declared cell reads (D77: build under measurement).

## c6selftest drills

`cards.py c6selftest RUNDIR --only c6n` (the narrow selector; it needs no x86 compile and runs beside the K187 red): 111 rows, 0 failed.
- 47 `c6n drill` rows, ported from `docs/design/memfn/neon_v/c6n_drill.py`'s 45 plus the two MEASURE-1 rows, against the BUILT
  decider (`c6n_outcome` etc. over `c6_decide`), each row naming the clause and, where it kills one, the mutant (`[m1]`, `[m2]`, `[m3]`,
  `[m4]`, `[m6]`, `[m7]`, `[m9]`, `[m10]`, `[m11]`, `[m12]`, `[m13]`, `[m14]`, `[m15]`): the 1.06 real-site TIE re-timed and FIRES; re-time NOISE
  fires (m1); 1.050 not fired / 1.051 fired (m3); V-body short UNREAD (m4) and on the re-time FIRES (m7); the narrowing order, k range
  first (m6); TRUNCATED: LOSS BLOCK (m10) and TRUNCATED: NO LOSS NOT ACCEPTED (m2); a NOT-RUN and a HARNESS real-site cell UNREAD; the
  re-read (m11) and its single-pass WIN as TIE (m12); a fire with no LOSS, arm 1 adopted, ACCEPTED on N4-1's numbers (m13); drill B
  NOT ACCEPTED; drill G NARROW then NARROWED -> ACCEPTED; G' and G'' BLOCK; drill H fires; a NOISE real-site cell unread (m9);
  the spin VOID attempt and REFUSED (m14).
- THE MUTANT PASS: 15 rows `mutant m1 ... m15`, one per mutant, each re-running every drill with that mutant (`C6N_MUT`) and reading
  `KILLED by k drill(s), first: <drill>`; m5 and m8 are EQUIVALENT with the design's reasons (printed in the row); the closing row reads
  13 killed, 2 equivalent, 0 survive. m15 is new (the BUSY reader).
- Constants, MEASURE-2/3, the Darwin control (scripted probe: E-core draw then P-core valid; three E-core draws fall short; a
  nivcsw void), the reader's refusals (ratio mismatch, stale rule sha, another spin program, an x86 header, no `#end`, unknown line,
  re-time owed and missing), REFUSED (placeholder reference; BUSY start; 6 of 100 and 10 of 10 attempts void on spin) and the
  `depth_instrument` / `check_c6n_body` plants.

Parallelism review (owner 2026-11-23; item (i)): I did not touch `selftest`'s unit runner (`parpool.py`). c6selftest's rows are serial
and take about 1 s (pure Python plus pcrec's text); `cmd_dry` and `c6_prepare` had a thread pool fixed at 4: it is now `jobs_default()`
(`$JOBS`, else every CPU), results collected in submission order (`ex.map`), and `JOBS=1` (serial) against `JOBS=10` printed byte-identical
output on the C6Nc dry (diff empty).

## Validation

All on the Mac, gcc-16, under `worktrees/.mac-suite.lock` (owner neonn4; waited for neonn3's release), TMPDIR under the lane scratch:
- `cards.py plan`: rc 0; x86 lines identical to the base's; C6N/C6Ni/C6Nc blocks and the C6-N rule block added.
- `cards.py dry RUNDIR` (Darwin default = the a64 cards): rc 0; cells 352, built and gated 352, failures 0; 46 distinct compiles; 54 pools x 4
  variants proved, REFUSED 0; V-body check 8 pairs; depth histogram on 72 of 124 reach cells, failures 0.
- `time RUNDIR --prepare --patterns c6_hex32,c6_dig32`: 32 pools (rounds 0-2) proved, 20 disjoint pairs, refused 0; `time RUNDIR --dry`
  models: exercise rc 0 (NOT ACCEPTED: 1 real-site cell UNREAD, the model's every-attempt void), tie rc 0, espin rc 0 (1 of 481 attempts
  void on spin: read), ecore rc 3 (REFUSED, 1440 of 1440), clock calls 0.
- `c6selftest RUNDIR --only c6n`: 111 rows, 0 failed. Full `c6selftest`: 177 ok, 0 FAIL, then the x86 prepare-plant traceback as at the base.
- `make CC=gcc-16 strict`: rc 0. `bash tests/memfn/run_arch_blind.sh`: rc 0, checks failed: 0.
- Not run: `make test`, `test-memfn-finder` (the card table's comment line changed only; owed to the manager's merge run).
OWED: none.

## Linux legs

For the dev box (`pcrec@192.168.1.17`, the worktree's path there), none run here:

    python3 -I -B memfn/tests/span_forms/cards.py c6selftest $PCREC_TMPDIR/scratch/neonn4/cst        # the full one: C6-N's rows first (pure Python plus pcrec text, host-independent), then the x86 rows (K187's red is theirs)
    python3 -I -B memfn/tests/span_forms/cards.py c6selftest $PCREC_TMPDIR/scratch/neonn4/cst2 --only c6n    # the C6-N rows alone: expect 111 rows (the two Darwin-only rows absent: 109), 0 failed
    python3 -I -B memfn/tests/span_forms/cards.py plan > plan.txt    # x86 lines identical to the base's; the C6N block added
    python3 -I -B memfn/tests/span_forms/cards.py dry $PCREC_TMPDIR/scratch/neonn4/dry --cards C6,C6c    # x86 rows unchanged (the full `dry` too: sel is None off Darwin, so C1-C6c exactly as before)

Expected on Linux: `cells()` omits the a64 cards, so the dry's population is the base's. Not exercised off the Mac: `layout_of`'s
Linux branch (its header-regex change, `start = at` initially, is equivalent for one function) and `argv_exe` (identity on a `taskset` argv).

## Charter vs committed

(a) done; (b) done; (c) done; (d) done, with the P-core reference as the labelled placeholder the brief ordered (not measured: no timing);
(e) MEASURE-1, MEASURE-2, MEASURE-3 done; (f) confirmed from asm, cell declared, not run, options written; (g) 47 drill rows + 15 mutant
rows, K187 not touched (the full `c6selftest`'s Mac abort is the x86 prepare plants, same site as the base's); (h) the two guides
(`memfn/tests/CLAUDE.md`, `memfn/data/cards/CLAUDE.md`), `span_forms/CLAUDE.md`, the kit-grid card's comment; two long lines of
`memfn/tests/CLAUDE.md` moved to its NOTES.md to stay under the size limit; (i) reviewed (above). No emitted byte moved; no src edit;
no abi, deny row, D/K/R number or sabotage row taken. Added beyond the charter: `C6N_EMITTED1` plumbing, the `c6ndecide` command, mutant m15.
Not done (stated): a non-dry `time` on the C6N cards has not RUN (no clock allowed; the clock-bound pieces, `DarwinProbe.measure` and the
spin program, are compiled/parsed by rows but never executed as a measurement); the timing run's first stage (measure the reference, fill
the rule's line) is the owner's Mac bench (I-186).

## STATE AT HANDOFF

OWED: none (the manager's merge-time `make test` / `make test-memfn-finder` cover the comment-only card-table edit).
Rulings file `docs/dev/lanes/neonn4_rulings.md`: empty (0 bytes) at every checkpoint; last applied entry: none.
Branch lane/neonn4; tip: the commit that adds this report (`git -C worktrees/neonn4 log -1`). Worktree clean after it.
Not done / for the next lane: a non-dry `time` on the C6N cards (the owner's Mac bench, I-186: first stage measures the spin
reference and edits c6n_rule.md's line); the duplicated `_time` / `_time_c6n` bodies could merge once a Linux leg can test `_time`;
the full c6selftest's x86 plants should skip off x86 hosts (K187's neighbour).
