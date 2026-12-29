# u2cause — why R-64 U2 loses on x86 (near, freq, natural texts): classes, hypotheses, the cause rule (DRAFT) and job (lane u2cause, opus, 2026-12-29)

## Summary

- **Cause, read from the machine code:** the wrapper turns ONE loop into TWO. In OLD the walk's test is the candidate loop's first
  block, so the walk step and the failed-candidate step both jump to it and gcc builds a single loop. In NEW the inlined function's
  entry block sits in front of that test, so the walk becomes an inner loop of its own. gcc then copies its head: a `C < N` guard
  at the candidate loop's head plus a jump into the walk. clang does the same nest and also holds C in two registers. gcc-16 on
  arm64: 98 of the 99 -O2 movers go from 1 loop to 2 in `rx__search` (`u2cause_evidence/loops_O2.txt`). Main's reading (short
  walks pay to enter and leave the walk) holds at the code level for the near/dense/freq class. The long-walk losses on natural
  text are a different class: the work is equal or lower and the time is not.
- **The same loss on another route today: yes.** R-62's B-walk-table text, written in the statement with its own cursor, is the
  two-loop shape under gcc already in OLD (`\w*\b\w`, `\W*(?<!\W)\w`: 2 loops in OLD and in NEW). That is why gcc moves no `tab`
  row.
- **Classes** (U2's own x86 counters; all U2 cells over 1.03 at gcc-15.2 -O2 and clang-21.1.8 -O2; `u2cause_cells.tsv`):
  - E, entry/exit: gcc 91 cells on 50 rows, clang 22 cells on 7 rows;
  - P, placement: gcc 119 cells on 43 rows;
  - M, mispredicts only: gcc 7 cells. This class has no hypothesis and is reported as a FINDING.
  - W, controls: 12 cells.
- **H1 (class E):** the variant is the entry guard `if (COND) C = <H>wv(S,N,C);`, a test-side rewrite of NEW's artifact.
- **H2 (class P):** the variant builds OLD and NEW both with `-falign-loops=64 -falign-jumps=64`, and the census checks that the
  aligned objects differ from the plain ones only by nops.
- **Rule:** `docs/dev/lanes/u2cause_rule.md`, `STATUS: DRAFT`.
- **Job:** `tests/memfn/timing/u2cause_job.sh`, key **`300-kit-u2cause`**, est 1500 s (about 25 min), cap 3600 s.
- **Checks:**
  - `make strict` (gcc-16): clean.
  - `bash -n`: clean.
  - Dry run: rc 1 plain (the DRAFT refusal) and rc 0 with `--draft-ok`.
  - Selftests: ana 5 of 5, variant 6 of 6.
  - emit_sweep, default and deny against 6ca3c31b9: 0 movers in both arms.
  - No kit source changed.

## What the machine code shows

**What could be read on the Mac.** The box's gcc 15.2 x86 code was NOT read. U2's census recorded only sizes and SIMD counts,
and no x86 gcc is on this Mac. I read three things instead:
- clang 21 cross-compiled for x86-64 (`clang -target x86_64-linux-gnu -O2 -S`, with a prototype-only `string.h`);
- gcc-16 for arm64, which has the same middle end;
- the box's per-byte counters (`slower.tsv`).

The job writes every arm's x86 objdump (`dis.tgz`), so gcc's x86 code is read from the box's run. Listings are in
`u2cause_evidence/asm/`.

**The worst near cell, `([[:upper:]]{2})\b` (n0530), gcc-16 arm64, and its x86 counters.**
- **OLD:** one loop at `L3` (aligned `.p2align 5,,15`). A non-stop byte goes `bhi L5; L5: mov; b L3`, and a failed candidate goes
  `bhi L5`/`tbz` to the same `L5`.
- **NEW:** the candidate loop's head is `L10` (`cmp; bcc L3; b L4`), and that block now holds the alignment. The walk is its own
  rotated loop `L5`/`L3`. A failed candidate takes 3 taken jumps: `bhi L6`, `b L10`, `bcc L3`. OLD takes 2.
- **x86 counters:** 24.01 instructions in both, taken 1.00 to 3.00 a byte, 3.538 to 6.006 cycles a byte. The instructions are
  equal and only the jumps differ. That is the class.
- **What -fno-tree-ch does:** on NEW alone, no head copy, a failed candidate takes ONE jump back to the shared step `L4`
  (`asm/n0530.n.g2ch.s`). OLD's code is unchanged by the flag on 86 of 99 rows. gcc's x86 code may differ.

**The clang class, `[a-z]*\b[0-9]` (c0069), clang x86.**
- **OLD:** one loop (`LBB0_3`) that takes 2 jumps a walked byte.
- **NEW:** a tight walk loop (`LBB0_4`, 6 instructions, 1 jump), but every candidate re-enters it. It copies C in and out
  (`movq %rdx,%r8` and `movq %r8,%rdx`), re-tests `cmp; jb .LBB0_3`, and ends with a `cmovae`.
- **x86 counters on `near`:** 22.01/2.00 to 25.01/3.00. Long walks win (clang's natural means 0.65 to 0.89), and short walks pay
  3 instructions and 1 jump a candidate.
- **The guard (NG) in clang:** the double cursor goes and the tight loop stays (`asm/c0069.g.cx2.s`).

**The gcc long-walk class, `\d{16}` (c0082) on natural texts.**
- **x86 counters:** OLD 9.11, NEW 8.32 instructions a byte on records, taken branches equal (1.22), 2.198 to 2.437 cycles a byte
  (+11 %). Prose is +5.5 % and source +6 %. `[0-9]{17}`, `{24}`, `{25}` and `{32}` give the same figures.
- **gcc-16 arm64:** the walk loop has the same 8 instructions in OLD and NEW, in a different order (NEW tests the bound before
  the load). The loop-alignment directive moves from the walk to the candidate loop's new head (`L9 .p2align 5,,15`). The walk
  loop's top gets only `.p2align 2,,3`.
- **Reading:** the work is equal or lower and the time is higher, so this is a placement or front-end effect. It is the only
  candidate I can name, and the x86 gcc code is unread.

**Classes, the one difference each.**
- **E:** the walk is entered and left once a candidate. gcc adds 2 taken jumps a candidate, and clang adds 3 instructions and
  1 jump.
- **P:** NEW's hot walk loop loses its loop alignment and its order.
- **M:** the same nest. I can name nothing in the code that would raise the mispredicts. This is the STOP RULE, a finding:
  read those 7 walks in `dis.tgz` before writing a hypothesis.

## Hypotheses

| | mechanism | one-change variant | confirms | refutes |
|---|---|---|---|---|
| H1 (E; gcc and clang, judged apart) | the separate walk loop is entered once a candidate: guard + jump in (gcc), + C copied in and out (clang) | NG: NEW's artifact with each call guarded by the walk's own first test (`u2cause_variant.py guard`); a stop byte skips the loop | median recovery r = (NEW/OLD - NG/OLD)/(NEW/OLD - 1) >= 0.75 AND >= 2/3 of judged cells NG/OLD <= 1 + null | median r <= 0.25 |
| H2 (P; gcc) | where the hot walk loop sits (alignment moved to the candidate loop's head) | OLDA, NEWA: both built `-falign-loops=64 -falign-jumps=64`, judged only where each differs from its plain object by nops alone | median r_A = (NEW/OLD - NEWA/OLDA)/(NEW/OLD - 1) >= 0.75 AND >= 2/3 NEWA/OLDA <= 1 + null | median r_A <= 0.25 |

**Rules that apply to both hypotheses:**
- **Reproduced cells only:** a cell is judged only where this run's NEW/OLD is over 1 + null.
- **Partial result:** between the confirm and refute marks the state is PARTIAL.
- **Too few cells:** under 5 judged cells, or under half of the eligible cells reproduced, makes that hypothesis VOID.
- **A worked example, in cycles:** n0530 on near was OLD 3.538 and NEW 6.006 cycles a byte. At a 2 % null, NG at or under 3.61
  confirms that cell, and NG at or over 5.39 refutes it.
- **Controls (W):** they must keep their win, NG/OLD at most NEW/OLD + null. They do not change H1's state.
- **Why the guard is a test-side rewrite:** making it kit text would need a build go, which this brief did not quote (BOILERPLATE
  STOP RULE). So the default and deny bytes cannot move.

**The Mac census of the arms** (`u2cause_evidence/mac_census.tsv`):
- NG built on every row, and its code differs from NEW's on every row (so the variant is not a no-op).
- The aligned arms differ only by nops on 27 of 42 rows (arm64); the box decides its own.

## The cause rule (draft for freeze)

The rule is `docs/dev/lanes/u2cause_rule.md`. It states:
- what was seen before it was written;
- the machine-code reading;
- the classes, with their counter thresholds;
- the arms;
- U2's figure at ROUNDS 25;
- the null: OLD2 against OLD, the 95th percentile per compiler and text, VOID over 5 %;
- VOID on a flag, a missing round, or any answer that differs between arms;
- the tests above, decided now;
- what each outcome leads to;
- what is not said (-O3, other CPUs);
- 4 open choices with recommendations: 25 rounds, the 0.75/0.25/2/3 numbers, -O3 out, the 64-byte flags.

What each outcome leads to:
- **H1 confirmed:** a proposed guarded-call form, with its own deny row, built only after the owner's go. It is timed under a NEW
  frozen rule on UNSEEN, sha256-drawn patterns, none of U2's 606 rows or these 80, with U2's marks unchanged. No exception is
  picked from this run.
- **H1 partial:** gcc's copied head is next, read from `dis.tgz` first.
- **H1 refuted:** the guard is dropped and no form is proposed.
- **H2 confirmed:** a QUESTION to main and the owner on how the marks read a placement-only loss. Alignment is the caller's flag,
  so no kit text can fix it.
- **H2 partial or refuted:** STOP for class P until a hypothesis is written from `dis.tgz`.

## The cause job

`tests/memfn/timing/u2cause_job.sh`, key **`300-kit-u2cause`**. Its header follows `u2time_job.sh`'s form:
- wall est 1500 s, cap 3600 s, idle-ok, patience none;
- expect `^VERDICT (VOID|H1-gcc) `;
- `U2C_REPO` overrides the repository;
- its own detached worktree `worktrees/u2cause-job` at `SHA` (c19d8e7a7; the FREEZE commit re-pins it);
- `--ready` is U2's quiet gate.

Steps:
1. `make -j16 all`.
2. The trace build.
3. `u2time_bundle.py` over `u2cause_pop.tsv`, run with `--no-bench`, since its 2 bench rows are in the population.
4. `u2cause_build.py gcc clang`: the arms, `dis/` (tarred to `dis.tgz`) and `census.tsv`.
5. `u2cause_run.sh` at ROUNDS=25, PERF=1, CPU=6.
6. `u2cause_ana.py` writes `verdict.txt`.

All output goes to `$PCREC_TMPDIR/scratch/u2cause/run-c19d8e7a7/`. Every VERDICT ends 0, and a broken step ends 1.

What it reuses:
- loopmend's figure and driver (`u2time_drv.c`);
- u2time's bundle, label and objdump readers;
- u2time's result-line format.

**Wall:** the Mac plumbing run made 412 programs a round, at about 0.09 s each with the 1 ms × 5 figure. That gives about
15.5 min for 25 rounds, plus about 8 min of builds.

**Pass pattern sources:**
- `VERDICT VOID null 41.7% over 5% on clang dense; ...` is the real last line of the Mac plumbing run
  (`u2cause_evidence/mac_plumbing_verdict.txt`).
- `VERDICT H1-gcc CONFIRMED (r ...); H1-clang REFUTED ...; H2-gcc PARTIAL ... | null max ... | judged N` is the selftest's line,
  printed by the same function.

## Dry run

These were run on this Mac with `U2C_REPO=/Users/claude/pcrec` and `PCREC_TMPDIR=/var/tmp/pcrec-claude`:
- `bash tests/memfn/timing/u2cause_job.sh --dry-run` gave rc 1: `the rule at c19d8e7a7... is DRAFT, not FROZEN: re-pin SHA to the
  freeze commit`.
- `--dry-run --draft-ok` gave rc 0:
  - `bundle: 80 population rows (no pcrec-bench read); 251 cells; arms OLD NEW OLD2 NG (+ OLDA NEWA on gcc rows with a P cell);`
  - `objdump every arm; time ROUNDS=25 PERF=1 CPU=6; ... u2cause_ana selftest 5 of 5; u2cause_variant selftest 6 of 6`
  - then `boxqueue: cap 3600`, `patience none`, `est 1500`, `idle-ok`, `expect verdict=1 lines=^VERDICT (VOID|H1-gcc) `.
- On Linux it also checks that gcc is 15.2.0 and clang is 21.1.8 (the cells' labels), that taskset is present, that no verdict
  exists yet, and the worktree's commit.

The pieces were also run end to end on the Mac, each step by hand:
- the bundle: 78 rows;
- `u2cause_build.py gcc-16 clang`: 84 lines, 0 build failures;
- `u2cause_run.sh` at ROUNDS=2: 824 programs, bad 0;
- `u2cause_ana.py`: VOID on the loaded Mac's null, as expected.

## STATE AT HANDOFF

- Branch lane/memfn-r64u2; the tools and the rule are at c19d8e7a7 (the job's SHA), and the report and evidence are in the tip.
- Rulings file `u2cause_rulings.md`: empty at every re-read. Last entry applied: none.
- No kit, src, cli or lib file changed. emit_sweep (c-default, c-vm; ref 6ca3c31b9 built by emit_sweep, bin the lane's gcc-16
  build), default and `--memfn=no-walk-vector`: movers=0 asymmetric=0 in both arms (8,924 argv, 8,245 at reach, 679 both refuse; the deny arm prints the expected in-binary `differ=407/407` floor), `u2cause_evidence/emit_sweep/`. (borrowtree refused the Mac temp root, `/var` is a link, so emit_sweep built the reference itself with `--ref`.)
- Owed, not this lane's:
  - the kit manager's freeze (STATUS, open choices, the `SHA=` re-pin);
  - main's queueing of `300-kit-u2cause` (`not-before` main's window).
- Mac suite lock removed. Scratch is `/var/tmp/pcrec-claude/scratch/u2cause/`.

OWED: none
