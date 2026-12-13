# G2-N report: a blinded answer-and-read-bound test for `-fmemfn-simd=armv8-a`

Lane g2n (opus), a D27-blinded author, 2026-12-12. I wrote this from
`docs/design/memfn/neon_v_d27_extract.md` and the four spec files in the cell
only.

## Summary

G2-N is green on the build I was handed. Over 700 generated patterns (seed
20261212), 152 artifacts carry a `span-vector@q16` token. Those artifacts
answered 143,828 runs: subject × placement (LOW/HIGH) × compiler (gcc-16/clang),
on the SIMD-on arm. Every run agreed with python `re`, and with my scalar byte
loop where it applies.

Across all 700 patterns I found:
- 0 differences against python `re`;
- 0 guard-page faults and 0 hangs;
- 0 mismatches between the driven count and the generated count;
- 0 compile-surface IFF violations. I saw 608 refusals, which is 152 × 4, and
  every one was where `MEMFN_FORMS` names an arm64 level.

So I have **no FINDING** to report against python `re`.

A full parallel run takes 3 min 45 s on the M1 Max. The serial and parallel
outputs are byte-identical (see Results). Each sabotage class I planted turns
the run red, and the clean control stays green (`g2n_sabotage_evidence.txt`).

Premise test, as the brief asked:
- `build/pcrec --list-targets` is **refused** ("unknown option"). The flag that
  cli.md §2.16 documents, and that the extract's own "(§2.16)" points to, is
  `--list-cpu-targets`. It lists `target armv8-a arm64 … neon`.
- `build/pcrec -fmemfn-simd=armv8-a -o p1.c --pattern '[a-z]+'` writes
  `#define RX_MEMFN_FORMS "none"` and `#define RX_TARGETS "arm64:armv8-a"`.
  These stamps are in the **`.c`**, not the `.h`: match_api.md §6.3.10¶1 puts
  them "beside the `rx_info` definition".
- `--pattern '[0-9a-f]{20}'` reads `"span-vector@q16"`.

I read both differences from the brief as naming slips, not contradictions of
substance, and continued. They are recorded under Disclosure.

## Generated space

`gen_g2n.py` is seeded and reproducible. Each pattern gets its own
`random.Random("g2n:SEED:I")`, so any single pattern can be regenerated alone
(`--first I --count 1`), and every job generates its own pattern.

Byte sets. Every set is an explicit `frozenset` of byte values, and the regex
text is rendered from that set. The palette:
- `[0-9a-f]`, `[a-z]`, `\w`, `\d`, `\s` and `.`;
- negated single bytes, including NUL, 0x80, 0xFF and newline;
- contiguous ranges anywhere in 0..255;
- scattered sets of 2 to 250 bytes;
- two-byte sets one bit apart (the caseless-letter shape);
- two-byte sets several bits apart;
- three-byte sets;
- mixed sets;
- big complements.

Pattern families (weights): `run [S]{k}` 34, `two-runs` 12, `lit-run` /
`run-lit` / `lit-run-lit` 8 each, `alt-fixed` 8, `three-runs` 6, `grp-run`
(capturing groups) 6, `var-run [S]{lo,hi}` / `{lo,}` 6 and `caseless` (`(?i)`)
4.

- Run lengths `k` are concentrated near 16 and its multiples: 14-18, 20,
  23-25, 31-33. The rest are 1-40, then 40-129, then 200-1501.
- Window width: the default in 25 % of patterns; `W-1` in 10 % (forces the
  decline); exactly `W` in 25 %; `W+1..200` in 35 %; and 4095 in 5 %.

Subjects: up to 240 per pattern. Lengths are 0-3, 7-8, 15-17, 31-33, 47-49,
63-65, 95-97, 127-129 and 255-257, plus the width-relative lengths
`W-1..W+33`, `2W`, `2W+1` and `3W+5`. I also add six random lengths up to 400,
and in 30 % of patterns one length of 1000-3000. Each length gets five kinds of
subject:
- dense: back-to-back matches;
- uniform random bytes;
- a background that cannot begin a match;
- one planted match;
- two or three sparse planted matches.

On top of that each pattern has two sweeps:
- a match planted at **every offset** of one sweep length (`W+17..48`);
- a near miss (one byte made wrong) at **every in-match position**, both
  padded and flush against both subject ends.

The sweeps are kept whole up to half the budget, and the rest is sampled. Every
subject also carries a random start position for a second `_search`.

Reach by family in the 700-pattern run (reaching/total):
- run 98/247
- two-runs 26/77
- caseless 10/36
- three-runs 9/56
- alt-fixed 5/52
- var-run 2/41
- lit-run-lit 1/50
- run-lit 1/40
- lit-run 0/64
- grp-run 0/37

The non-reaching artifacts are kept. They are the IFF's "compile otherwise"
population, and they also prove the answers of the other SIMD-on artifacts.

## Oracles

1. **python `re`** (bytes; `re.IGNORECASE` for the `(?i)` family, ASCII only).
   It gives three answers per subject:
   - `search(s)`;
   - `search(s, startpos)`;
   - the `finditer` spans.

   Each answer includes every capture group's span (unset = `-1,-1`).
2. **A plain scalar byte loop** (`scalar_answers`). It applies to every pattern
   that is a fixed list of per-position byte sets: no alternation, no variable
   repeat, and groups at fixed offsets. That covers the brief's "single class
   run" and more. It finds the leftmost `i` with every `s[i+j]` in `pos[j]`,
   and the find-all restarts at the match end.
3. The generator cross-checks oracles 1 and 2 on every subject and stops
   (exit 3) if they disagree. That never happened.
4. **Control arm.** Every pattern is also compiled `-fno-memfn-simd` (prefix
   `voff`) and linked into the same driver, run at both placements and with
   both compilers. Both arms are compared against `re` (and the scalar loop)
   independently, and the gcc-16 and clang drivers must print identical
   result rows. The `-fno-memfn-simd` artifact's `MEMFN_FORMS` must read
   `"none"`.

The entries I call:
- `<p>_search` from 0;
- `<p>_search` from `startpos`;
- the find-all iterator `<p>_next` to its end.

Under match_api.md §3.8¶2, `<p>_next` gives PCRE2's global iteration, which is
`re.finditer` on these byte subjects. No generated pattern can match empty, so
§3.1.3¶9's empty-match divergence cannot arise.

## Driver and guard pages

`g2n_driver.c` implements extract §4 exactly.

- **Placements.** Two arenas are made with `mmap`, then `mprotect`ed:
  - LOW = `[PROT_NONE page][data]`, with the subject's first byte at the data's
    first byte;
  - HIGH = `[data][PROT_NONE page]`, with the subject's last byte at the last
    byte before the guard. A 0-length subject sits at `s == guard`.

  Every subject runs at both placements, for both arms, through all three
  entries.
- **Failure.** A SIGSEGV or SIGBUS inside a call is caught via `sigsetjmp` /
  `siglongjmp`. It is named as `FAULT dir subject placement arm entry sig
  addr=<guard>±off` and makes the run fail.
- **Alarm.** `alarm(20)` is set around every call. On expiry the driver prints
  `HANG …` with the same context and exits 3. The job also wraps each driver in
  GNU `timeout`.
- **Self-witness.** At start-up the driver reads `low_data[-1]` and
  `high_guard[0]` under `sigsetjmp`. It prints `WITNESS LOW faulted` /
  `WITNESS HIGH faulted` only when the fault address lies inside that guard
  page. The checker fails any driver output that lacks either line.
- **Counting by address.** Every call increments `driven_<placement>`, and
  increments `flush_<placement>` only when `s == low_data` (LOW) or
  `s + n == high_guard` (HIGH). The checker requires `subjects` to equal the
  number of generated cases, and `driven == flush == 6 × subjects` per
  placement (2 arms × 3 entries). It also requires every expected
  `(subject, placement, arm)` result row to be present.
- **Answer.** The answer is printed per call and compared against `re` and the
  scalar loop by `g2n_job.py`. A FINDING line carries everything needed to
  reproduce it: the pattern, the flags, the arm, the compiler, the placement,
  the subject hex, the startpos, the answer received and the oracle's answer.

## Compile surface

For each pattern, `g2n_job.py` does the following:
- links the driver with both artifacts at `-O2` under `gcc-16` and under
  `gcc` (Apple clang). Both must build, and both are run.
- compiles each artifact `-c -O2` under `-march=armv8-a+nosimd` and under
  `-mgeneral-regs-only`, with each compiler. That is 8 compiles per pattern.
- applies the expectation:
  - `voff` must compile;
  - `von` must **refuse iff** its `MEMFN_FORMS` names an arm64 level, and
    compile otherwise.

The result: 152 reaching artifacts × 4 = 608 refusals, and no refusal
anywhere else. Every other artifact compiled under every flag: the 548
non-reaching `von` and all 700 `voff`.

My reading of "names an arm64 level": any comma-separated token carrying
`@LEVEL`. The extract says ids and levels are opaque, and at `armv8-a` every
rendered level is an arm64 one. In this space the only such token observed is
`span-vector@q16`, so this reading coincides with the reach predicate here.

## Reach and floors

REACH = the artifact's `VON_MEMFN_FORMS` carries a token beginning
`span-vector@`. The two counts are:
- reaching artifacts;
- answered runs of reaching artifacts: a (subject, placement, compiler) of the
  SIMD-on arm whose three answers all equal `re`'s.

Measured at the default (seed 20261212, 700 patterns, ≤240 subjects/pattern) on
the M1 Max with the cell's `build/pcrec`: reach = **152**, answered runs =
**143,828**.

The floors are literals in `run_g2n.sh`, each the measured count less about
10 % (K35):
- `REACH_FLOOR=137`
- `RUNS_FLOOR=129400`

A further check fails at any size when reach is 0. The floors apply only at the
default seed and size. Another seed or size prints the counts with
`floors=off`, and the trailer says so.

Floor-raise sabotage makes the run red: `g2n: FAIL reach 5 < floor 1000000`.

## Results

**Runner.** `g2n/run_g2n.sh [--serial] [--seed S] [--patterns N] [--work DIR]
[--keep]`.
- It SKIPS loudly on a non-arm64 host with `g2n: SKIP …` and
  `g2n: DONE rc=0 skipped=1 …`.
- It FAILS if gcc-16, gcc, python3, GNU timeout or `build/pcrec` is missing.
- Its pool size is `sysctl -n hw.ncpu` (10), via `xargs -P`.
- Per-pattern results are files, aggregated in pattern order, so the printed
  output does not depend on scheduling.

Full parallel run:

```
g2n: seed=20261212 patterns=700 pcrec=build/pcrec target=-fmemfn-simd=armv8-a control=-fno-memfn-simd
g2n: families (reaching/total): alt-fixed=5/52 caseless=10/36 grp-run=0/37 lit-run-lit=1/50 lit-run=0/64 run-lit=1/40 run=98/247 three-runs=9/56 two-runs=26/77 var-run=2/41
g2n: compile surface: 608 refusals under -march=armv8-a+nosimd / -mgeneral-regs-only (gcc-16, clang), all where MEMFN_FORMS names an arm64 level
g2n: DONE rc=0 patterns=700 refused=0 reach=152 reach_floor=137 answered_reach=143828/143828 runs_floor=129400 failing_patterns=0 floors=on
exit=0
(real 224.87 s, user 1159 s: 3 min 45 s wall, 10-way pool)
```

Full serial run (`--serial`):

```
g2n: seed=20261212 patterns=700 pcrec=build/pcrec target=-fmemfn-simd=armv8-a control=-fno-memfn-simd
g2n: families (reaching/total): alt-fixed=5/52 caseless=10/36 grp-run=0/37 lit-run-lit=1/50 lit-run=0/64 run-lit=1/40 run=98/247 three-runs=9/56 two-runs=26/77 var-run=2/41
g2n: compile surface: 608 refusals under -march=armv8-a+nosimd / -mgeneral-regs-only (gcc-16, clang), all where MEMFN_FORMS names an arm64 level
g2n: DONE rc=0 patterns=700 refused=0 reach=152 reach_floor=137 answered_reach=143828/143828 runs_floor=129400 failing_patterns=0 floors=on
exit=0
(real 1512.30 s: 25 min 12 s wall, one job at a time)
```

`diff` of the two outputs: `diff ser.txt par.txt` prints nothing: the two outputs are **identical** (the `exit=` line is the runner's exit status, appended by the wrapper).

**Sabotage** (`g2n/g2n_sabotage.sh`, 12 patterns per class; full output in
`g2n_sabotage_evidence.txt`). Final line: `g2n-sabotage: DONE rc=0 classes=6
red=6`.

| class | what is planted | how it went red |
|---|---|---|
| clean | nothing | `DONE rc=0` (the control is green) |
| expect | pattern 0's first expected answer set to `999,999` | `FINDING vs re: pattern='[\xf5\xfd]{34}' … got=s0=- … re=s0=999,999`, rc=1 |
| fault | the driver reads `s[n]` at HIGH on pattern 0's subject 0, inside the guarded call | `FAULT dir=00000 subject=0 placement=HIGH arm=on entry=search@0 sig=SIGBUS addr=HIGH-guard+0`, rc=1 |
| noguard | the guard pages are not `mprotect`ed | `self-witness missing` on every pattern, rc=1 |
| hang | the driver spins on pattern 0's subject 0 at LOW | `HANG dir=00000 subject=0 placement=LOW arm=on entry=search@0 (no return in 20s)`, rc=1 |
| iff | the IFF expectation is inverted | `compile surface IFF: von.c (MEMFN_FORMS 'none') under gcc-16 -march=armv8-a+nosimd COMPILED, expected refuse`, rc=1 |
| floor | both floors raised to 10^6 / 10^9 | `g2n: FAIL reach 5 < floor 1000000`, rc=1 |

**FINDINGS against python `re`:** none.

**Files** (all in `g2n/`):
- `gen_g2n.py`: the generator and both oracles;
- `g2n_driver.c`: the guard-page driver;
- `g2n_job.py`: one pattern end to end;
- `run_g2n.sh`: the runner, carrying the floors;
- `g2n_sabotage.sh`: the self-test;
- `g2n_sabotage_evidence.txt`: the self-test's output;
- `g2n_report.md`: this report.

Scratch lives only under `$PCREC_TMPDIR/scratch/g2n/`.

## Disclosure

What reached me beyond the extract and could have shaped the space:
- **Injected at spawn:** the session-root CLAUDE.md. It mentions the memfn kit,
  "search/scan emission", "kit kernel" and D146/D147, and the git-status
  snapshot names a commit "R-48 V leaves candidate; NEON V on the Mac". It says
  nothing about which patterns reach the vector code. I saw no memory index
  contents.
- **tuning.md §2.43¶3a/¶3d and §2.56, and limits.md §3.12** (allowed spec
  files). These state, for callers, that the vector span lives in the window
  search (`DFA_SCAN "cover"`). They also state that it serves a stretch of
  consecutive positions with one byte set "the run compare cannot take (three
  or more bytes, or two that differ in more than one bit)", of 16-1000
  positions (or 24-64 on a walking search), and that the default window width
  is 32. **This shaped the space.** It is why I chose fixed-width class
  stretches, run lengths around 16 and its multiples, and explicit
  `--window-search-width` values, and why I included one-bit pairs and literal
  prefixes as contrast families.
- **Probing:** before writing the generator, I compiled about 36 hand-picked
  patterns and read only their `MEMFN_FORMS` / `MEMFN_LIBC` / `DFA_SCAN` stamps
  (caller-observable).
- **Compiler diagnostics:** while checking the compile surface by hand,
  gcc/clang error text quoted artifact source. It showed the helper name
  `<p>_mf1_vs0__q16`, the line `const uint8x16x2_t t = { { vld1q_u8(m),
  vld1q_u8(m + 16) } };` and `arm_neon.h` errors. I did not read artifact
  source otherwise, and this did not change the space. The job now discards
  compiler stderr for surface compiles.
- I opened nothing under `memfn/src/`, `tests/`, `src/` or `neon_v.md`, and
  nothing outside the cell except my scratch directory and the lanecheck
  script (run, not read).

Extract-vs-binary/spec notes, not treated as stop conditions:
1. Extract §3 says `--list-targets`; the binary and cli.md §2.16 say
   `--list-cpu-targets`.
2. The brief says the stamp is in "a header"; it is in the `.c`
   (§6.3.10¶1).

## STATE AT HANDOFF

STATE: done. G2-N is written, green at the default, the serial and parallel
outputs are identical, all six sabotage classes are red, and there are no
FINDINGS.
Rulings file: `g2n/g2n_rulings.md` was empty on every re-read, so no entry has
been applied (last applied entry: none).
Not done (the manager's, per the rulings already made): placement in the tree,
the `test-memfn-g2n` make section and the shard row. Wiring will need
`G2N_TIMEOUT_BIN` / `PCREC_TMPDIR` from the Makefile, and `--work` under the
make temp root.
OWED: none
