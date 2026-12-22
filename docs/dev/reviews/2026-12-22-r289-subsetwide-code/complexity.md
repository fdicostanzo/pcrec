# complexity

R = /var/tmp/pcrec-pcrec/scratch/crit-subsetwide-code. Patterns: R/complexity/KIND.N.pat (written by R/complexity/gen.py KIND N); every run is R/kit/run.sh.

## Findings

### COMPLEXITY-1 — CONFIRMED — the work unit does not cover the open-loop chain walk, so the budget does not bound the time
Severity: speed + doc. Effort: S (one function). File: src/ir/dfa.c:1133 `lctx_find`, called per loop state from `clo_walk` (:2541 area, `st->loop && ctx != 0 && lcyc[s]`); counted as ONE unit by `steps++`. The code is old; the claim that the charge bounds time (docs/spec/limits.md 3.3.1p3, src/core/limits.h K200 block, `work_charge`'s comment) is new.
Input: `nest200.200.pat`, 2,801 bytes: 200 nullable loops `(?:X?)*` in a row inside 200 nested nullable loops, then `X`. Subject:

| pattern | args | rc | instructions | CPU | units (stepped+walked) | charged |
|---|---|---|---|---|---|---|
| nest200.200 | --engine=dfa | 0 | 134.8 G | 52.4 s | 792 M | 24.8 M |
| nest200.200 | default | 0 | 134.8 G | 53.3 s | 792 M | 24.8 M |
| nest200.260 | default | 0 | 197.8 G | 74.5 s | 901 M | 31.0 M over 3 machines, the third optional |
| a0b.8250 `a{0,8250}b` (usual) | --engine=dfa | 0 | 6.4 G | 0.55 s | 204 M | 34.1 M |

So about 170-220 instructions per unit against about 31, and 52-74 s inside both budgets, where limits.h's table gives 1.0-1.4 s of CPU to the REFUSAL at the 48 M cap ("the widest shapes found").
Cause: `perf annotate` on nestd.100: 88% of `make_state_plain` (83% of the compile) is `lctx_find`'s loop (:1137 and the inlined `idtab_at` :988). It scans the whole open-loop chain (length = nesting depth, 200 here) at every loop state, mostly to answer "not open".
Growth (nestd D = 50 loops inside D nested ones, --engine=dfa, subject): D = 25/50/100/200: 0.31/0.94/4.41/31.8 G; the reverse machine's walked count is 0.83/4.1/33/376 M (x5, x8, x11 per doubling).
OLD against NEW: BASE is far worse on the same shape (D = 25/50/100: 12.3/43.9/220.4 G; D = 200 killed at 120 s). The subject improves it; it does not bound it.
Fix, tried by relinking (R/complexity/dfa_top.c): ask only the chain's TOP. The DFA_INVARIANT beside the call already states a hit is always the top. nestd.100 4.41 -> 2.26 G, nest200.200 134.8 -> 43.4 G (52 -> 12.7 s), same machines, same charges, same emitted hash on both. That drops the full scan the invariant relies on to notice improper nesting, so keep the scan in a checking build, or count the links walked as units (dfa_cnt.c: nest200.200 is then refused by the DFA budget). Neither alone reaches 1.4 s: the rest is about 55 instructions per unit, with `memo_add` hash probes prominent in the nestd.100 profile.
General form: a unit must be charged per element touched, not per outer step. limits.h's table needs this shape as a row, and the spec sentence should say "in proportion to", with the worst measured seconds.

### COMPLEXITY-2 — CONFIRMED — "the memory figures above grow by up to 16%" is false: 22% on the sentence's own family, 38% on a checker product
Severity: doc + size. Effort: S. File: src/core/limits.h K193/K200 block ("may hold a sixteenth ... so the memory figures above grow by up to 16%"); src/ir/dfa.c `STEP_MEMO_SHARE` comment ("it can never be what a compile's memory goes to").
`--engine=dfa`, peak MB, base -> subject, all rc 0:

| pattern | base | subject | growth |
|---|---|---|---|
| `a{0,9700}b` | 212 | 246 | 16% |
| `a{0,8250}b` | 155 | 189 | 22% |
| `(?:[ab](?=[ab]{3})){0,2000}c` | 25 | 33 | 32% |
| `(?:[ab](?=[ab]{3})){0,3640}c` | 66 | 83 | 26% |
| `(?:[ab](?=[ab]{3})){0,4300}c` | 87 | 120 | 38% |

Mechanism, from the code: (a) `step_target` tests `keys.pooln`, the LIVE ints, but `idtab_intern` doubles `pool` in the arena and leaves every old copy, so capacity plus dead copies is up to 4x the live ints. The worst point is just past a power of two, which is why 8,250 is worse than 9,700. (b) The denominator is `cx->subset_elems`, which is not stored elements: a checker product also charges each step (`step_charged`), and `work_charge` now adds charge for work, so 1/16 of the CHARGE can be much more than 1/16 of the memory. `off`, `tab`, `tgt` and the doubled `key` buffer are not in the test either.
Fix: test the capacity the insert would need (`poolcap` after growth) against the share, and take the share of stored elements only; or correct the sentence to the measured worst and name the shape.

### COMPLEXITY-3 — CONFIRMED — under the default engine the "lower" budget is spent twice, and the fallback is not bounded by it
Severity: speed (low) + doc. Effort: S to state, M to fix. Pre-existing; relevant because 3.3.1p3 now reads the element total as a time bound.
(a) `fan 2000`, default engine, subject: the trace shows attempt 0 and attempt 1 each building `site=search` to the refusal (acells=685312 both), so up to 60 M elements of work, more than the 48 M of `--engine=dfa`: 22.0 G against 15.5 G instructions. `fan 6000` shows the same two builds. The machine memo stores nothing for an overflowed build (src/opt/dfamemo.c returns before the store), so the retry repeats it. BASE does the same (1,094 G against 546 G).
(b) `nest200.340` (3,781 bytes), default: the reverse machine is refused at 30 M, then the VM attempt runs: 410 G, 92.7 s, rc 1 (emitted code over the 500,000-byte limit). `nest200.200 --engine=vm` alone is 209 G, 14.2 s. Not this change's cost, but the total time after a budget refusal is unbounded by any budget named in 3.3.1.
Fix: remember a refusal under the same memo key, or skip the DFA on a retry whose DFA inputs did not change; scope 3.3.1p3 to "each attempt's construction".

## PROBED-AND-HELD

Sub-part 1. No shape found where SUBJECT loses instructions by more than 0.03%.
- 60 patterns drawn at random from tests/*/*.rxt (default engine): sum 3,556 -> 3,468 M instructions, 60 of 60 byte-identical, 10 worse, the worst 1.0003.
- Keys that rarely recur, base -> subject G: `a{0,n}b` n = 2,000/4,000/8,000: 0.75/2.68/9.60 -> 0.51/1.73/5.83. `a?b?..` n = 200/400/800: 0.51/1.91/7.42 -> 0.14/0.32/0.90. `(?:(?:ab?){1,n}c){1,n}` n = 12/24/48: 0.096/0.281/1.640 -> 0.095/0.280/1.632. The dropped `$` closure pays for the hash, the miss and the copy. I did not isolate the memo's own cost with the `$` saving removed.
- Checker products: `(?:[ab](?=[ab]{3})){0,n}c` 500/1,000/2,000: 0.36/1.34/5.20 -> 0.25/0.90/3.48; also lookbehind repeats, up to 16 optional lookaheads (5.70 -> 1.09) and 13 lookbehind alternatives (0.159 -> 0.126). Larger ones stop at the 16,384-cell limit on both trees.
- `-e utf8` (rc 1 on both trees, compared to the refusal): `\p{L}`/`\p{N}` repeats, optional chains, `\b` over Greek|Lu, three sizes each: 1.3 to 19 times fewer instructions, peak +0 to +10 MB.
- `\b` counted repeat n = 1,000/2,000/4,000: 2.83/10.7/39.5 -> 1.69/6.20/21.9 G. Class alternation with `\B`: 1.7 to 2.0 times fewer.
- The shared `cx->subset_elems` share was attacked only through COMPLEXITY-2; I built no pattern whose LATER machine is the one that loses.

Sub-part 2, bounds read from the code (S = states, C = classes plus character atoms; S x C is capped at 2,000,000 cells):
- Counted: `step_plain`/`step_prod` over the source view (nlist per class) and `island_cells` (nsrc per atom) in `stepped`; every state a closure visits, starts and priming included, in `walked` (`clo_walk`'s three exits).
- Not counted, but proportional to counted work: `step_target`'s hash, compare and copy (key length = npre + payloads, npre <= nlist); `dhash` and `view_same` in `intern` (views the closures just wrote).
- Not counted, bounded by cells: transitions from an empty source view (0 units, O(1) each); the `accepts_nowhere` and `dist_accept` walks, O(3 S C).
- Not counted, bounded elsewhere: start states are charged at the first transition after them; the priming column is charged per row; `twin_of` once per ADMIT state over views already charged. Payload and `gchk` tables are charged when a tuple is new, but `gchk_step` (one pass over all checkers per transition) and `gchk_project` (`near` list per entry) are not counted: a factor of the checker count, under the 16,384-cell limit. Not driven to a bad case.
- Not counted, the one bad factor found: `lctx_find`, COMPLEXITY-1.
- `owner[]` in `intern` is O(atoms^2) compares per new state: read, not attacked. Minimization states O(n C + m log m) in its header: read, not measured.
- The refusal is prompt on the shapes the charge was derived from: `fan 2000`/`fan 6000 --engine=dfa` 546/1,104 G -> 15.5/18.7 G (1.5 and 1.8 s, against the table's 1.0-1.4 s).

## End
CRITIC COMPLETE
