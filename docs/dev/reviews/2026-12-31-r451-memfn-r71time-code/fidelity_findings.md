# fidelity

## Findings


### FID-1 (SUSPECTED, design/low) the census proves the lever text under prefix `ta`, not the timed `tn.c`
r71t.py program(): `back == ta` compares census/ta.c (lever, prefix ta) written back against ta.c; `n_rot == 1` is counted on tn.c; tn.c itself is never compared byte-wise to census/ta.c (prefix differs). Holds only by determinism of the compiler between two invocations. Confirm: none needed beyond a prefix-normalised cmp of tn.c vs census/ta.c in the census (I did it by hand on 4 rows via `run.sh force`: tn.c == force output modulo the `#include` line; no difference). Effort: one line. Blast radius: none found.

### Summary: no CONFIRMED defect. Everything in (a)/(b) held.


## PROBED-AND-HELD
- Diff r70t.py -> r71t.py (read whole): only the arms (ta/tb `[]`, tn `[LEVER]` = `--memfn=walk-rotated`), the ROT regex (exp1 line), the population (R-70 pop.tsv sha-pinned + fresh71/_i with STOP on repeats), R71T_STUB rename and RULE path. Driver, texts, placement, timed path untouched.
- Census: ROT needs a line-start `if (__builtin_expect(C, 1)) do landmark_position++; while (C);`, backref \2 ties guard==loop condition; a second/different site gives rot!=1 = FAIL (not silent); a drifted spelling gives 0 = FAIL. `back==ta` is a real independent comparison (default vs lever compiles), not by construction.
- Job files: differ only in header line 2 and LEG; T, O, LEG, CC are literals; no $0/env use (J only sets thread count; R71T_STUB refused by checks() and timeit()). Both use T/build/pcrec via ROOT from the script's own location = T. `--smoke` on the Mac (T is the Linux path) prints the expected "missing ..." list, rc=1; the Mac-side success is in copyrun.mac.txt (frozen=no, 684 rows, paths/tool as rule says).
- Ran `r71t.py build OUT gcc-16 2 F7ad110aa16,F4e2c14d503,F0184f57d49,Mfff6f3356f` (fresh71, fresh71_i, old taken-stop row, a corpus M row): 4 rows, 16 compiles, `not-ok 0`, census ok on all. Generated C: ta and tb identical modulo prefix on all 4; each holds `while (C) landmark_position++;` exactly once, no exp1; tn holds exp1 exactly once; ta vs tn differ only in that one line (plus prefix/include/.name). tn == `kit/run.sh force` output (F0184f57d49 pattern `(?:ab)+[0-3]x`, nocap -i).
- Driver: each arm's timed function is `P##_ts` etc., one direct call of `P_search` per arm (X-macro instantiation), arms in separate .o (no inlining across TUs, no shared static), same `-O2 -w` flags for all arms, random per-layout arm order and padding.
- Asm (gcc-16 aarch64 -O2 -S, Mac; x86 not checkable here): tn (hinted) vs `plant:V2` (hint dropped) vs default: three distinct walk layouts; hinted keeps a tight L13/L68 loop with the hit path falling through, the unhinted V2 has the hit path jumping (`mov x19,x10; b L5`) and a differently scheduled loop. The hint's effect at the walk is retained through the arm's compile. Population: 4 rows x 3 arms.

## End
CRITIC COMPLETE
