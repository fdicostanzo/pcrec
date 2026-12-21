# COMPLEX: lmspine

## Findings

### COMPLEX-1 CONFIRMED: SUBJECT reaches a signed overflow in lm_maxw on accepted patterns that BASE did not
- src/gen/lmwalk.c:99-101 (`l * a->u.rep.rmax`), called from `lm_prefix_facts` :134. A `{0}` body adds no NFA state, so the
  NFA-state cap does not bound the product of the nested counts inside it: 65535^4 > LLONG_MAX.
- Input: `z(?:(?:(?:(?:a{65535}){65535}){65535}){65535}){0}qqx`.
- Command: `COMPLEX/ubgd_{base,subj} one 0 0 0 all 0 PATFILE` (the growth driver with lmwalk.c alone built -fsanitize=undefined, the rest from build/libpcrec.a).
- Observed SUBJECT: `lmwalk.c:101:27: runtime error: signed integer overflow: 65535 * 281462092005375`. BASE: silent. Expected: silent.
- BASE computed the width only at the last PRE row (`rarity`); SUBJECT computes it for every folded element at row `g1`. 6 patterns:
  4 overflow on SUBJECT, 1 on BASE (`[a-y]+(...){0}zq`, so the defect itself is pre-existing; the change widens its reach).
- Effect: undefined behaviour. All 6 compile rc=0 on both; no wrong answer was seen. Where the product wraps negative, a zero-width
  element reads -1 (no bound) instead of 0 (from the code, not observed in a decision).
- Severity: maintenance (UB; `make ubsan` would report it if a corpus pattern had the shape). Effort: one line. Blast radius: lm_maxw only.
- Fix tried: `if (a->u.rep.rmax == 0) return 0;` ahead of the recursion. The 6 patterns then run clean (COMPLEX/lmwalk_fix.c).

### COMPLEX-2 CONFIRMED: "at most x2.96 per doubling, no REPORT line" does not reproduce
- docs/testing.md:5885-5886 and the K162 addendum in docs/dev/known_issues.md.
- Command: `python3 -B -I R/subj/tests/growth/run_growth.py --doubling --doubling-only spine/uni` (serial), 3 runs.
- Observed: `REPORT: superlinear step on spine/uni at size 8000: x3.07 of size 4000 (0.45 s vs 0.15 s CPU)` in run 2, x3.05 in run 3, none in run 1.
  Box load was about 20, but the driver by hand gives the same step: min of 7 = 0.152 -> 0.474 s (x3.1) and 0.178 -> 0.486 s (x2.7).
- The step is one-off (x1.3 to x1.9 per doubling from 8000 to 128,000) and is NOT the landmark walk's: 0.38 s with and without
  `-fno-landmark-walk` at 8000. "Linear overall" holds; the maximum and "no REPORT line" do not.
- Severity: doc. Effort: one sentence in two places (say spine/uni 4000 -> 8000 sits at the x3.0 threshold and another pass owns it).

### COMPLEX-3 CONFIRMED, PRE-EXISTING, not the landmark walk: `[0-9]*[a-z]` x n is still quadratic in CPU
- SUBJECT 0.24 / 0.88 / 3.44 s at n = 1000 / 2000 / 4000 (x3.6, x3.9); BASE 0.47 / 1.96 s, then over 4 GB at 4000.
- `-fno-landmark-walk` at 2000: 0.89 s against 0.89 s. 3 of 3 gdb stops of the compile thread were in `kn_step` < `pcrec_cover` <
  `locate_cover_applies` (a small sample). No known_issues entry names either function.
- What binds: at shipped caps n=5000 takes another path (0.94 s) and n=5500 is refused by the emitted-code limit, so the worst seen is about 3.5 s.
- Severity: speed. Not this change's to fix; a candidate for its own K entry.

### COMPLEX-4 CONFIRMED: K150's "one of two quadratic terms" counts the memory terms only
- docs/dev/known_issues.md K150 "Fixed". BASE lmwalk.c had two more terms per candidate, in time: `lm_has_kind` over the whole root twice
  (BASE :184-185) and, for a candidate reaching `rarity`, `lm_maxw(P)` (BASE :248). SUBJECT removes both (`lm_start_mover` :192, `st->maxw`).
- Severity: doc (optional). The two memory terms are real: at `(?:a|b)` x 4000, S4756 (copied spine) peaks at 2,222 MB, S4757 (refold) at 589 MB, SUBJECT at 90 MB.

## PROBED-AND-HELD

**(a) Bounds from the code (SUBJECT src/gen/lmwalk.c; n = top-level elements, |R| = AST size, S = NFA states of R)**
- `lm_flatten` :68: O(n) time per call, two calls (:378, :380); one n-pointer arena array (:379); recursion only into an element that is a CAT.
- `lm_maxw` :80: O(|element|), both spines iterated; each element visited once, by the fold.
- `lm_prefix_facts` :121: `folded` only rises, so each element is lowered once per decision: O(S) time over the decision.
- `pcrec_build_nfa` (src/ir/nfa.c:1292) per call: resets n, reuses `lmnfa.st` (realloc, doubling, nfa.c:173; freed in compile.c:352).
  Its Frag, patch and trie arrays come from the compile arena and are not freed per call; their sum over the fold is that of one lowering of the prefix.
- `lm_start_mover` :192: at most two whole-tree visits per decision (memo). `pcrec_cls_bits` (src/core/cpset.c:285): at most 256 bits plus the interval count per candidate.
- `lc_rarity` :264: a constant number of 256-entry passes per candidate. `lc_finisher`: a field read. `lc_next`: one counterfactual selection per decision (`cf_done`).
- Chosen cut: one `pcrec_spine_build` (:408) of at most n nodes, after the loop.
- Memo key `lm_key_holds` :343: O(1). `lmwalk_build` (compile.c:591) runs once per attempt; its attempts are bounded by COMPILE_MAX_ATTEMPTS (compile.c:762).
  Decision records counted on trace_subj: never more than 1 per compile (22 patterns with a record). No pattern that made more than one was found, so the per-retry multiple is from the code only.
- Island (character-stepped) machines never reach the walk (compile.c, the `if (island)` arm), so its byte lowering cannot blow up there.
- Total: linear in |R| + S. No superlinear term found in the walk.

**(b) Growth, driver at raise 1, n = 1000 / 2000 / 4000 (18 shapes x 2 binaries; COMPLEX/gen.py, sweep.py)**
- BASE memory about x3.8-4.0 per doubling on alt, cls, alt2, lit, hugethen, erase, r146, lookm, opt, plus, dig. BASE passed 4 GB at 4000 on alt2, atom, cntmany, lookm, opt, plus, dig.
- SUBJECT at 4000: alt 87 MB, cls 80, alt2 164, lit 27, hugethen (one 1000-way element, then 4000 candidates) 20, erase 15, nestcat 16.
- `\G` + `[ab]` x n and one huge element (`onehuge`): same on both, about linear.
- SUBJECT further out: `(?:a|b)`, `[ab]`, `a`, `[\p{L}\p{N}]` to 128,000 (9.8-12.0 s for the first three, 3.5 s for the last; 239-960 MB); r146 to 32,000; gstart, erase, nestcat2, onehuge to 16,000. CPU x1.3-x2.5 per doubling except COMPLEX-2's step.
- Memory steps of x2.9 at 2000 -> 4000 are not the walk's: with and without `-fno-landmark-walk`, `(?:a|b)` x 4000 is 89,708 / 89,368 KB and x 7743 is 285,432 / 285,436 KB.
- cntmany (`[ab]{3}c` x n) steps x4.1 CPU and x4.4 memory at 4000 on SUBJECT; at 2000 the walk is not the owner (0.54 / 0.53 s, 85,480 / 85,180 KB with / without it).
- 11 more shapes at shipped caps with `-e utf8` (big counted elements, 250-deep groups, `\p{L}` runs): SUBJECT equal within noise or smaller.
- No shape was found slower or larger on SUBJECT beyond noise.

**(c) Published numbers re-run**
- K150: 1000/2000/4000/5000 = 15.4 / 32.0 / 89.9 / 129.3 MB; BASE 168 / 644 / 2,540 / 3,462 MB. Holds.
- Emitted-code limit: `(?:a|b)` and `[ab]` compile at 7743, refused at 7744; `(?:a|b)(?:c|d)` 5474 / 5475. Holds.
- K148: 4000 alternatives (run_compile_stack.sh w10) stack 144,696 B on BASE, 39,760 B on SUBJECT. Holds. `\b` and `(?=a)` at 131,067: 38,048 and 38,800 B. Holds for those two; the other three families were not run.
- K162 addendum: r146 9.1 / 11.1 / 14.8 / 22.8 / 38.6 MB at 1000 to 16000. Holds. The x2.96 maximum does not: COMPLEX-2.
- Not measured: a compile that makes the decision on several attempts; perf (not permitted on this box).

## End

CRITIC COMPLETE
