# fliploss1 report: [FLIP-LOSSES] step 1, the fail-fast census (D191 add. 1)

Lane fliploss1 (sonnet), census only, no code. Evidence scripts:
`docs/dev/lanes/fliploss1_evidence/` (census.py, measure.py, driver.c). Raw outputs under
`$PCREC_TMPDIR/scratch/fliploss1/` (not committed).

## Census

Method. Every `pattern` block of every `tests/**/*.rxt` (8,088 blocks, `--list-source`) whose text has
a lookaround opener (`(?<=`, `(?<!`, `(?<*`, `(?=`, `(?!`): 1,718 distinct (pattern, flags, encoding) keys,
each compiled with `--features all` by the default and by `-fno-long-lookaround-dfa`; the engine read
from the emitted `RX_ENGINE` stamp.

| default / deny engine | patterns |
|---|---|
| dfa / vm (DFA-hosted by the flip, VM under the deny) = THE POPULATION | 555 |
| dfa / dfa (unchanged) | 364 |
| vm / vm (not hosted) | 649 |
| compile refused in both | 150 |

Population 555 (answers identical on every one but one: see below). Search method, read from the emitted C
and the `RX_DFA_PREFILTER` stamp:
- Default `RX_DFA_PREFILTER` stamp: none 242, handoff 202, memchr 37 (+18 bounded), byte-class 24 (+18
  bounded), the rest run-pinned/offset-set. The stamp understates the search: 414 of 555 (75%) have a libc
  `memchr(` in the default's search region (the kit search under a `none` or `handoff` stamp); only ~8 of the 62
  movers below have none.
- Deny (VM) prefilter stamp: memchr 228, offset-set 82, byte-class 60, run-pinned 59, handoff 55, none/`-` 44+.

So the brief's loss (1), "single-byte memchr replaced by a table loop", is NOT the dominant mechanism:
the default mostly still memchrs. The cost is per candidate (below).

One answer difference (not a loss, noted for the manager): `.+(?<=a|bc)\\b` (possessify/composition_d27.rxt:2603)
on a 200 KB dense subject answers no match by default and gives up (-2, step budget) under the deny; that
is the documented limits.md 3.1 case (the VM's budget, not the DFA's). 0 other differences in 4 regimes x 555.

Early-reject shape (loss 2). A positive lookbehind of minimum width W at the pattern start rejects
positions below W in O(1) in the VM program. Present in the population: 321 patterns carry a positive
lookbehind (`(?<=`, `(?<*`) (grep of census.tsv col 7); it only helps on a short subject, so it was
measured on 512-byte chunk subjects (driver.c `chunk` mode), see Movers.

## Movers

Measurement: `perf stat -e instructions:u`, `taskset -c 7`, one 200 KB subject per pattern in two
variants, DENSE (random draws from the pattern's literal bytes plus space) and RARE (the same bytes at
1 in 256 among filler), whole-subject find-all and 512-byte-chunk find-all (separate searches; the
short-subject regime); all 555 patterns, default vs deny. Mover = default/deny instructions > 1.05 in any
of the four cells. Instruction counts repeat to 0.0%.

| regime | n slower >1.05 | >1.2 | >2 | faster <0.95 |
|---|---|---|---|---|
| whole, dense | 44 | 37 | 17 | 416 |
| whole, rare | 21 | 16 | 11 | 338 |
| 512 B chunks, dense | 44 | 35 | 17 | 447 |
| 512 B chunks, rare | 20 | 19 | 8 | 445 |

Union: 62 patterns slower in some regime (11% of 555); the default is faster by >5% on 416-447 per cell.
The 62 split into two mechanisms:

CLASS K1, slower on the RARE subject (25 patterns; 24 above x1.2, 12 above x2). Representatives (5 repeats,
instructions / cycles, default over deny; cycle spread 0.4-3.6%):

| pattern | instr | cycles |
|---|---|---|
| `(?<!(?i)[a-z])x` | x25.6 | x14.4 |
| `(?<![\x{0}-\x{10FFFF}])x` | x13.5 | x10.2 |
| `(?<!.)x` | x12.4 | x9.6 |
| `(?<![^a])x` | x11.4 | x7.5 |
| `.m(?<=jm)k` | x10.9 | x6.4 |
| `(?<=(?:a{1,300}){0}x\|b{1,2})y` | x6.8 | x2.8 |
| `a*(?<!aa)b` | x6.4 | x3.1 |
| `(?<![\s\S]{2})c+` | x4.4 | x2.0 |
| `(?<=ab)(?<=b)c` | x2.4 | x1.55 |
| `(?<=ab)c\b`, `(?<=a)(?<!ba)b` | x1.1-1.4 | x1.03-1.08 (near noise) |

Shape: a lookaround after or around a rare first byte, where the VM program tests the lookaround inline at each
memchr hit and the hosted DFA re-enters (prime, seed state, table walk, landmark memchr) at every hit.
Of the 25, 11 have a deny memchr prefilter and the default also memchrs (per-candidate entry cost); 3 deny
offset-set; 7 have no memchr in the default search at all (a true lost skip: e.g. `(?<=ab)z|\bw`,
`c|\z\w+(?<=[^a]b)`); the rest run-pinned/byte-class/handoff. The bench's class 1 (lost memchr skip) is the
7-pattern subset; the other 18 are the per-candidate cost.

CLASS K3, slower only on the DENSE subject (37 patterns; 30 above x1.2, 16 above x2): a short fixed
lookbehind or assertion before a short tail where candidates are everywhere.

| pattern | instr | cycles |
|---|---|---|
| `(?<=abc)z`, `(?<*abc)z`, `(?<=abc)x`, `(?<=aaa)b`, `(?<=aaaa)x` | x2.4-2.6 | x3.7-4.8 |
| `(?<=ab)x` | x2.3 | x3.6 |
| `(?<=a[bc])x` | x1.4 | x3.2 |
| `x(?<=ax)` | x2.8 | x1.1 |
| `(?<!xc)x(?!ab)a[bc](?:xcx(?!ab)a[bc])*w` | x1.4 | x1.4 |
| `(?<=foo)(?i)bar` | x1.0 | x1.0 (control) |

This is the bench's class 3 (`run-lb-ab-c`, `(?<=ab)c+`): reproduced on the bench pattern itself, x2.2-2.3
instructions on a dense subject. The cycle ratio exceeds the instruction ratio (x4.7 vs x2.4) on 12 of the 12
sampled: the cost is branchy re-entry, not instruction count. 31 of the 37 have a positive lookbehind; 19 have a
deny memchr prefilter and 8 an offset-set.

CLASS 2, early reject (the bench's `reach-dense`, x1.093 short). Measured on its own pattern
`(?<=(?s).{64})x` (and the other 19 lookflip patterns): instructions default/deny = x0.20 dense, x0.29 rare
whole; x0.20 / x0.59 on 512 B chunks. The default is far FASTER. Across the corpus only 5 patterns are slower
on 512 B chunks and not on whole subjects: three `(?<=ab)z|\bw`-style alternations (default faster on the dense
cell, x1.2 on the rare one), `c|\z\w+(?<=[^a]b)` and `(?<=foo)(?i)bar`, none an early-reject shape. The bench's own
ledger says its x1.093 cell flips sign with the subject mix (x0.929 on the 0.1 subjects).

## Verdict

D191 add. 1, per class:

- CLASS K3 (dense short fixed lookbehind, the bench's class 3 and r232's): REAL MOVERS. 37 patterns above
  x1.05, 30 above x1.2, 16 above x2, instructions and cycles both, reproduced on the bench's own pattern.
  PROCEED to a design (the architecture note step).
- CLASS K1 (rare byte, per-candidate DFA entry or lost skip): REAL MOVERS. 25 patterns, 24 above x1.2, up to
  x25 instructions / x14 cycles on a rare subject. Larger magnitude than the brief's loss (1) assumed, and mostly
  a different mechanism (per-candidate re-entry, 18 of 25) than a missing memchr (7 of 25). PROCEED.
  K1 and K3 look like one mechanism (what the hosted DFA pays per candidate hit) at two densities; treat as one
  design unless the architect finds otherwise.
- CLASS 2 (early reject): STOP. No movers: the instruction census finds the default faster on the bench's
  pattern and on the corpus's early-reject shapes (x0.2-0.6); the bench's x1.093 is a subject-mix effect on
  one short cell, per its own ledger. No row to build; leave `reach-dense` as a watch cell.

Population honesty: 62 of 555 movers is 11%; the default is faster by more than 5% on 74-80% of the
population in every cell, so this is recovery of a minority, not a revert case.

## Candidate shapes

Names only, no design.
- Cheaper per-candidate hand-off: the hosted DFA's prime/seed/landmark re-entry (the `rx__find` handoff
  scaffolding that `emit_dfa.c` writes around `handoff_position`/`landmark_position`, ~1163-1232) done once per run
  of candidates, or a reject test before entering the table walk (K1 + K3). Touches [OPT-3-RUNEND] (DFA run-end
  skip), the jitloss evidence on [OPT-A] (docs/dev/lanes/jitloss_report.md S-dfa: one memchr per candidate then
  re-enter; `rx_ofsskip`/`rx_reqrun` run the prefilter twice).
- A candidate pre-verify fact: a fixed-width lookbehind check (a byte compare against the lookbehind's
  required bytes, as the VM does inline) run before the forward walk begins; an early-exit fact for hosted
  lookbehinds (K3, and the 7 K1 patterns whose default has no skip).
- A begin-set skip for 2-3 byte sets (memchr2/3 as [OPT-A] names) for the 7 K1 patterns with no default memchr.
- A resumable memchr that keeps its position across candidates: memfn/docs/ideas.md (owner observation 2026-12-15,
  commit d912cdd98); a kit request (D146/D147: search sites are the kit's), not pcrec code.
Not recommended: any change that special-cases lookaround (memory: general mechanisms, not special cases);
the per-candidate cost is the general fact, lookaround is where it showed first.

## Checks run

- `make -j16` in the worktree (build/pcrec at d912cdd98). No src/cli/lib/memfn edits.
- census.py: 1,718 keys x 2 compiles, 1.3 s; results table above (555/364/649/150).
- measure.py: 555 patterns x {default, deny} x {dense, rare} x {whole, chunk 512}, perf stat instructions:u on
  CPU 7 (3 internal reps per run); then rep.py (scratch) 24 representatives x 5 perf repeats with
  instructions:u and cycles:u: spread 0.0% instructions, 0.0-3.6% cycles. Answer equality checked per cell:
  1 difference (the budget case above).
- bench lookflip patterns (read-only, 20 files under pcrec-bench/bench/lookflip/patterns) measured on my
  generic subjects, NOT the bench's own subjects; reach-dense and run-lb-ab-c reproduce direction as above.
- Limits: instruction/cycle counts on synthetic subjects, 200 KB, one core; not a bench timing run; class 3's
  per-subject ranges in the bench (x1.5-x1.9) are not reproduced exactly; `zw-lb-foo` and `zw-la-abc` read
  x1.00 on my subject (it has few 'foo'/'abc' hits), so the census undercounts shapes that need a specific
  dense literal. Timing run not needed for the verdict; a bench slot is not requested.
- No box lock used: the work was short, one box job (~1 min of 6 threads). Stopped well before 19:45.

## STATE AT HANDOFF

Census done; verdict: K1 and K3 proceed (real movers), class 2 STOP. Branch lane/fliploss1, report and
evidence scripts committed. Next step is the architecture note for the per-candidate hand-off cost (K1+K3) by
the pcrec-architect skill, which this census does not start. Rulings file `fliploss1_rulings.md`: read at start,
empty; no entry applied. OWED runs: none. Scratch under `$PCREC_TMPDIR/scratch/fliploss1/` (safe to delete).
