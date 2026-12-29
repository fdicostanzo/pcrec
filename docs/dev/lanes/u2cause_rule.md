# u2cause: the rule for the CAUSE of R-64 U2's x86 losses, written before any program is timed

STATUS: FROZEN 2026-12-29 kit manager (memfn kit session), after reading lane u2cause's draft; the open choices are settled as recommended (below). Before the freeze:
choices at the end and re-pins `SHA=` in `tests/memfn/timing/u2cause_job.sh` to the freeze commit. The job's `--dry-run` refuses
a rule that is not FROZEN. `tests/memfn/timing/u2cause_ana.py` carries the rule out; where the two differ, this file holds.

D233 asks every loss to carry its cause: the code that costs more, the row that chose it, a check that changes ONE thing and moves
the figure, and whether the same loss exists today on another route. This rule is that check for the U2 run of 12-29
(`u2time_evidence/x86/`, VERDICT HOLD). It decides nothing about U2's landing: U2's form does not change, and no exception is
taken from this run's losers.

**Seen before it was written.** The U2 run's own files (`u2time_evidence/x86/`: verdict, slower list, per-byte counters, census)
and machine code read on the Mac: clang 21 cross-compiled for x86-64 (`-target x86_64-linux-gnu -S`) and gcc-16 for arm64
(`-S`, `-fdump-tree-ch2`). The box's gcc 15.2 x86 code was NOT read: the census recorded only sizes and SIMD counts, and no x86 gcc
is on the Mac. The job records it (`dis.tgz`). A Mac plumbing run of the job (2 rounds, a loaded Mac) was VOID on its own null and
no number of it is used here.

## What the machine code shows (lane u2cause_report.md has the listings)

- **gcc: one loop becomes two.** In OLD the walk's test is the first block of the candidate loop, so the walk's step and the
  candidate's step jump to the same block, and gcc builds ONE loop. In NEW the inlined function's entry block sits in front of
  the walk's test, so the candidate loop has its own head and the walk is an INNER loop, which gcc then rotates (its head
  copied: a guard `C < N` at the candidate loop's head and a jump into the walk). gcc-16 arm64, `-fdump-tree-ch2`: 98 of the 99
  -O2 movers go from 1 loop in `rx__search` to 2 (one from 1 to 3). Each failed candidate then goes back to the candidate loop's
  head, tests the guard and jumps into the walk: on `([[:upper:]]{2})\b` the arm64 code takes 3 jumps a failed candidate where
  OLD takes 2. The x86 counters say the same: taken branches 1.00 -> 3.00 a byte on `near`, instructions equal.
- **clang: the same nest, and C held twice.** clang already keeps a tight walk loop in NEW, but each candidate re-enters it
  through the guard, with the caller's C and the function's C in two registers (`mov %rdx,%r8` in, `mov %r8,%rdx` out, and a
  `cmovae` at the end): `[a-z]*\b[0-9]` +3 instructions and +1 taken branch a candidate (x86 counters 22.01/2.00 -> 25.01/3.00
  on `near`). OLD's single loop pays 2 taken jumps a walked byte, NEW's tight loop 1: clang's wins on natural text are the same
  change seen from the long-walk side.
- **gcc, long walks: the hot loop itself.** Where walks are long (natural texts) the time is NEW's inner walk loop. On x86 it has
  about one instruction a byte FEWER than OLD's and the same taken branches, yet runs 4-11 % slower (`\d{16}` records 2.198 ->
  2.437 cycles a byte). On arm64 gcc-16 puts the loop-alignment directive (`.p2align 5,,15`) on the candidate loop's new head and
  gives the walk loop's top only the jump alignment (`.p2align 2,,3`). With the work equal or less, the candidate cause is where
  the loop sits (Zen 4's fetch and op-cache windows), not what it does.
- **The same loss on another route today:** yes. R-62's B-walk-table text in the statement (`{ size_t k = c; while (...) k++;
  c = k; }`, OLD's own text) is already the two-loop shape under gcc: `\w*\b\w` and `\W*(?<!\W)\w` have 2 loops in OLD and in NEW
  (gcc moves no `tab` row, U2 census). Any walk with its own cursor, inline or in a function, takes the nest.

## Classes (read from the U2 run's own counters, a byte, OLD -> NEW; `u2cause_pop.py`, committed as `u2cause_cells.tsv`)

The cells are EVERY (cell, pattern, text) of the U2 x86 run at gcc-15.2.0 -O2 and clang-21.1.8 -O2 over the 1.03 mark (ratio
texts). -O3 is not measured (U2: "about the same"; it is named below as not said).

| class | counters | cells | hypothesis |
|---|---|---|---|
| E entry/exit | taken branches +0.25 or more, or instructions +5 % or more | gcc 91, clang 22 | H1 |
| P placement | none of instructions (5 %), taken (0.25), misses (0.01) moved that far | gcc 119 | H2 |
| M misses | only mispredicts rose, by more than 0.01 | gcc 7 | none: a FINDING |
| W controls | the 3 gcc -O2 movers with the lowest geometric mean NEW/OLD on the natural texts, those 4 texts | 12 | H1's side condition |

**Class M has no hypothesis** (the brief's stop rule): the code difference is the same nest as E and P, and nothing read so far
says why the predictor misses more on `freq` for 7 cells. Its cells are timed in every arm and printed; the recommendation is to
read their walk in `dis.tgz` first.

## Arms (each a `CC -O2 -w -shared -fPIC` object loaded by u2time's driver)

- **OLD** (`--memfn=no-walk-vector`), **NEW** (the default), **OLD2** (OLD built again: the null's arm), as U2.
- **NG, H1's one change: the entry guard.** NEW's artifact with each call `C = <H>wv(S, N, C); ` written
  `if (COND) C = <H>wv(S, N, C); `, COND the walk's own loop test read from `<H>wv__body` (`u2cause_variant.py`, a test-side
  rewrite of the artifact: the kit's emitted bytes do not move, and the lane had no build go for `memfn/src`). A candidate whose
  byte is already a stop never enters the walk's loop; every other input enters it as before; the answers are the function's.
  Both compilers.
- **OLDA, NEWA, H2's one change: the walk's placement.** OLD and NEW each built with `-falign-loops=64 -falign-jumps=64`.
  The census (`u2cause_build.py`) checks that each differs from its unaligned object ONLY by nops (instructions compared with
  branch-target offsets cut); a row where either moved more is not judged. gcc rows with a P cell only.
- Every arm's x86 code is written to `dis/` (the gcc reading the Mac could not make), with its instruction and nop counts.

## Figure, null, VOID

- **The figure** is U2's: the median over ROUNDS rounds, each a new process and the median of 5 samples of at least 1 ms, of
  cycles a byte (perf counters), pinned by `taskset -c 6`; the first arm rotates with the round. **ROUNDS = 25** (open choice 1).
  A row is timed on the texts its cells name (all arms on the same texts).
- **The null**, per compiler and text: the 95th percentile over the timed rows of |log(OLD2 / OLD)|, read as a ratio, `null(t)`.
- **VOID:** a null over 5 % on any text, a missing round, a driver flag, or a (pattern, text) whose match count or hash differs
  between ANY two arms (a variant that changed an answer). VOID: run once more; VOID again goes to main.

## The test of each hypothesis, decided now

For a cell (pattern p, text t) of the hypothesis's class: `qN = NEW/OLD`; the variant's ratio `qV` = NG/OLD (H1) or NEWA/OLDA
(H2); the **recovery** `r = (qN - qV) / (qN - 1)`: 1 = the variant removes the whole loss, 0 = none of it.
- A cell is **judged** only if it REPRODUCES: `qN > 1 + null(t)` in this run. The others are counted and listed.
- **CONFIRMED:** the median r over the judged cells is at least **0.75**, AND at least **2/3** of them have `qV <= 1 + null(t)`.
- **REFUTED:** the median r is at most **0.25**.
- **PARTIAL:** between the two.
- **VOID (this hypothesis only):** fewer than 5 judged cells, or fewer than half of its eligible cells reproduce.

H1 is judged separately per compiler (`H1-gcc`, `H1-clang`), H2 on gcc. In cycles, the worst cell shows the scale: `([[:upper:]]
{2})\b` on `near` was OLD 3.538, NEW 6.006 cycles a byte; with a null of 2 % H1 is confirmed on that cell by NG at or under
3.61 cycles a byte (r about 0.97 or more), and refuted by NG at or over 5.39 (r 0.25 or less). Each cell's line prints its
instructions, taken branches and misses a byte for OLD, NEW and the variant, so a confirmed or refuted cause is also read as the
counters it moved (H1 predicts the taken branches fall back to OLD's).
- **Controls (W), H1's side condition:** a control cell KEEPS its win when `NG/OLD <= NEW/OLD + null(t)`. It does not change
  H1's state; a confirmed H1 with a lost control is reported `CONFIRMED, costs the win on N of 12`.

## What each outcome leads to

- **H1 CONFIRMED (a compiler):** the entry/exit cause is named for class E. It leads to a PROPOSED new form, the guarded call, as
  a kit text change with its own deny row (D147 add. 9) — built only after the owner's go — timed under a NEW frozen rule on
  UNSEEN patterns: a newly generated list drawn as u2time's `new` was (by sha256), none of U2's 606 rows nor these 80, U2's four
  marks unchanged, both compilers, -O2 and -O3. No pattern of this run is an exception in it. A lost control means that rule
  times the natural texts first.
- **H1 PARTIAL:** part of class E is the entry; the next hypothesis is gcc's copied head (on arm64 `-fno-tree-ch` on NEW alone
  gives one jump a failed candidate and leaves OLD's code unchanged in 86 of 99 rows), read first from `dis.tgz`, under its own
  frozen rule.
- **H1 REFUTED:** the guard is dropped; class E's cause stays the nest, unproven by one change; the next hypothesis is written
  from the box's x86 code (`dis.tgz`), not from the counters. No form is proposed.
- **H2 CONFIRMED:** class P is where the compiler puts the walk loop, not the walk's work. No kit text controls alignment (it is
  the caller's compile flag), so it goes to main and the owner as a QUESTION — how U2's marks read a placement-only loss — never
  as an exception picked from these losers. A new rule could measure placement directly (the same objects shifted by padding)
  on unseen patterns.
- **H2 PARTIAL / REFUTED:** placement is not (all of) the cause; STOP for class P: the next one-change hypothesis is written from
  the P cells' walk loop in `dis.tgz` (OLD against NEW), under its own frozen rule.
- **Class M** stays a finding in every outcome.

## Not said by this run

-O3 (U2: about the same as -O2); other CPUs; the guard's effect on patterns U2 did not lose (only the 12 controls); whether a
confirmed form wins anywhere it was not timed (the follow-on rule's question).

## Open choices (each with the lane's recommendation)

1. **Rounds.** U2 used 35 (null at most 3.3 %); 25 keeps the job near 25 minutes. *Recommend 25*; a null over 5 % is VOID
   anyway, and the E-class losses are 10-70 %.
2. **The 0.75 / 0.25 / 2/3 numbers.** *Recommend as written*: they leave a PARTIAL band rather than forcing a yes or no.
3. **-O3.** *Recommend out*: U2's -O3 movers and ratios follow -O2's (108 vs 110 gcc movers; near 1.081 vs 1.063).
4. **The alignment flags.** *Recommend* `-falign-loops=64 -falign-jumps=64` (Zen 4's fetch window and op-cache line are 64
   bytes); the census's nops-only check is the guard against a flag that moved code.

## Settled at the freeze (kit manager, 2026-12-29)

All four open choices are settled AS RECOMMENDED, with no change to any test or number:
1. 25 rounds; a null over 5 % is VOID.
2. CONFIRMED: median recovery at least 0.75 and 2/3 of the class's cells within 1 + null. REFUTED: median at most 0.25. PARTIAL between.
3. -O3 is out of this run (U2's -O3 movers and ratios follow -O2's).
4. H2's flags are `-falign-loops=64 -falign-jumps=64` on OLD and NEW alike, guarded by the census's nops-only check.
Class M (7 cells, mispredicts only) is a finding with no hypothesis, as the lane's stop rule says. A confirmed cause leads to a NEW form under a NEW frozen rule with UNSEEN patterns; no exception is picked from U2's losers (main, 12-29).
