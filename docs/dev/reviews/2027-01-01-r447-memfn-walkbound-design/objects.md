# CRITIC objects: r447 memfn-walkbound-design

## Findings

### OBJECTS-1 (CONFIRMED on gcc-16 arm64 -O2; x86 gcc 15.2 SUSPECTED): §2.2's "At w = d ... gcc drops the test" does not hold; gcc keeps it on every sampled row
- Subject: §2.2 bullet "At w = d", §4.3 ("counts only rows with w > d"), §2.2 price line ("about three instructions a stop").
- Population: of the 365 `_WL(` rows of the 606, 283 are w = d (280 at d = w = 0, 2 at d = w = 2, 1 at d = w = 1) and 82 are w > d. The
  text writes the stop-path test on all 365. I compiled `mend` default and `r67` default (= the S6075 text, no stop-path test) on
  35 w = d rows (every 9th of the 283, plus c0084, n0535, n0553 = the d > 0 ones) with gcc-16 arm64 -O2: 0 of 35 objects are equal
  (the assembler differs too). Read: c0000 (`[ab]|[cd]`, d = w = 0): mend stop path is `sub x2,x2,x5; cmp x3,x2; csel; bls L15`
  (the `c < n` test kept), r67's is `beq L15`. Read: c0084 (d = w = 2): mend keeps `add x2,x6,x4; cmp x1,x2; bls L31`; r67 has
  none. gcc cannot fold it: `p < s+n` does not imply `(p-s) < n` for a pointer that started at `s + c0` with an unbounded c0.
  (The R-67 `d2_rev2.c` cited as READ evidence is the `#else` arm merging today's repeated bound, a different loop.)
- Consequence: the design's text writes a redundant compare on 77.5 % of the covered population, and gcc pays it at every stop
  (design, answer: none; speed: the "about three instructions a stop" price now applies to these rows, and r69why's MEASURED
  N.bnd figures must be shown to include w = d = 0 rows, i.e. 280 of the 365). §4.3 excludes w = d rows, so the census never
  sees that cost. Fix shape: either omit the stop-path test when w == d (the bound is then `c + d < n`, exactly the walk's own
  bound `P < L` at d = 0; at d > 0, P < S+N-d gives `c + d < n` likewise), a general fact of the two bounds being one, not a
  special case, and tell §2.2 so; or keep the text and delete the "gcc drops it" sentence and price the rows in §7.
  Effort: small (design paragraph + one condition in wf_loop_define + the shape check's w = d witness). Blast: §2.2, §2.3, §4.3,
  §6.2 (the w = d witness), §7 timing (the w = d = 0 class is "reported apart" but is 77 % of rows).

### OBJECTS-2 (CONFIRMED, answers the one question leg (a)): clang equality holds; no row differs
- Over u2time_pop.tsv (606 rows): every pcrec compile succeeded (606 default + 606 `--memfn=no-walk-loop` with `proto/mend/build/pcrec`).
  241 rows carry no `_WL(`; their default text equals the deny's after normalising the `#include "def.h"` name, so object equality
  is by text (not compiled). The 365 rows that differ in text (exactly the `_WL(` rows) were compiled default and deny:
  clang arm64 -O2: 0 of 365 objects differ; clang arm64 -O3: 0 of 365; clang -target x86_64-apple-macos -O2: 0 of 365
  (2,190 compiles). Control: `clang -U__clang__` (clang made to read the gcc arm) on 40 rows: 40 of 40 objects differ from the
  deny's, so `cmp` on the objects does detect the arm. So "differing function" list is empty.
- Not checkable: main c51bc6c0a is NOT the prototype's base (R-67 base is a8c7020f0; R-70..R-72 absent), so "== BASE default .o"
  (§4.2 bullet 1's third term) is checked here only as default == deny, which is a weaker claim: deny is the same kit with the
  row off, and the deny text is not today's main text on this base. Note the third term needs a BASE binary at the lane's merge base.
- Text leg: on 50 rows (every 7th WL row) `clang -E -P` of default == of deny after name normalisation: 50 of 50 equal. gcc-16
  `-E -P` of default differs from the deny's on 50 of 50 (it resolves the gcc arm). gcc-16 `-E -P -D__clang__` of default == gcc-16
  `-E -P` of deny on 25 of 25 (the second half of the leg costs 25 more compiles). Is `-D__clang__` under gcc-16 a faithful stand-in
  for what clang sees? For the KIT's text, yes: clang's own `-E -P` of the default vs gcc-16's `-D__clang__` of the default differ
  on 50 of 50 rows but only in system-header (`max_align_t`, `nullptr_t`, pragma lines) and blank/space differences: 0 differing
  lines contain `rx_mf`. It is not a stand-in for anything else: gcc still defines __GNUC__ = 16 (not clang's 4), and any
  `__has_builtin`-style test in the file would differ. Only one `__clang__` test exists in c0000's def.c/def.h (the WL `#if`). The leg
  as written ("compare the two preprocessed texts") cannot use clang's `-E` against gcc's; it should compare gcc-with-D against
  gcc of the deny, or clang against clang.

### OBJECTS-3 (CONFIRMED directional; the check as written is near-vacuous): §4.3's fold census cannot go red on any input a sound gcc sees; it also cannot tell a fold from a coincidence
- Over the 82 w > d rows (gcc-16 arm64 -O2, `mend` default vs `r67` default): 0 equal, 82 of 82 differ, so PASS on all. Read c0083
  (`[\xc3\xa9\xc3\xa8\xc3\xaa]{3}`, d = 0, w = 2): mend has the stop path `sub x4,x4,x0; add x4,x4,x5; cmp x1,x4; bls L13` before the
  TEST's first `ldrb`, r67 has none, and the LIM line differs (`subs x6,x1,2; csel` vs `add x6,x0,x1`). 
- Why it cannot go red: the two texts also differ in the LIM (S+N vs S+N-w), so the objects differ whenever the limit is written
  differently, whether or not the stop-path compare survived. Equal objects would need gcc to make `c + w < n` disappear AND to
  rewrite `S+N` into `S+N-w`: i.e. to prove the test redundant, which it cannot (OBJECTS-1). The check is therefore "true unless gcc miscompiles
  or the two texts coincide", and "equal" in the design's sentence ("gcc folded the bound back into the limit") does not occur
  even for the case where the test is semantically redundant (OBJECTS-1: 35 of 35 w = d rows differ, and there the test is
  kept). It also goes green for a NEW that is broken in the way that matters to the timing: the test kept but laid out badly (r69why's
  cause is layout, "not readable from the code"). Fold (test removed) and coincidence are not separable by object difference.
- What would make it red: a row where NEW's stop-path test is absent from the object (e.g. an `if (!(c+w<n))` the compiler hoists
  into the loop limit with a peeled prologue: none seen), or a row where both texts fold to one object, e.g. a stop set the
  compiler proves unreachable (empty/never-true WT, then the loop is dead in both). Fix shape: count it as the presence of the bound's
  compare in NEW's stop path (a `cmp` against the n register in the block between the stop byte test and the TEST's first load,
  as r69d's own probe read for g0034), not object difference; or drop §4.3's "Equal objects" wording.
  Severity: design (a check that cannot fail); effort small; blast §4.3, §7's "before the timing" gate.

### OBJECTS-4 (CONFIRMED gap in the text): §4.3's "owed x86 scan" is not defined well enough to implement
- "a forward `j<cc>` inside the smallest byte-loading loop, target inside it" leaves open: (1) how a loop is recovered from an
  object (back-edge of the objdump listing? which function: `rx__search` holds the WL loop inlined into one body with several
  other loops in the same function, and at d = 0 the tail of the same function contains the same byte loads elsewhere); (2) what
  "byte-loading" means (`movzbl`/`movzx` with a memory operand; a `movzbl` from the WT's test also loads a byte, so the smallest
  byte-loading loop can be the NEXT candidate's or a prefilter, not the WL walk); (3) whether "inside it" is by address range (the
  compiler places cold blocks out of line so a forward jump to an out-of-line block exits the range, exactly what the arm64 bit-test fold's
  "forward jump" is: a tbz into the body); (4) "reported by stratum": it has no pass mark, so it is a listing, not a check, and
  the text does not say what count means red; (5) the scan is owed at x86 gcc 15.2, which is on the Linux box only, so it cannot
  be tested here; on this Mac the only analogue is arm64 (`b.cc` forward targets), where the loop recovery has the same gaps.
  SUSPECTED as to outcome (no x86 gcc here); CONFIRMED as to the missing definition. Fix shape: name the function (`rx__search`
  plus the inlined site), the loop = the block set of the back-edge whose header contains the first stop-set load, the test =
  any `j<cc>` with target in [start,end) and address greater than the jump; a sabotage control (a hand-made object with the
  fold) so the scan is shown able to go red. Effort medium; blast §4.3, the lane's evidence script.

## PROBED-AND-HELD

- (a) clang object equality: 365 WL rows x {default, deny} x {arm64 -O2, arm64 -O3, x86_64 -O2} = 2,190 object compiles, 0 differ.
  Min witness: a single-row population (c0000, 1 gcc arm token line) already reaches the `#else` arm, so the smallest witness is
  one emitted file. The 241 non-WL rows are text-identical to the deny (0 compiled).
- Control for the object comparison: `clang -U__clang__` 40 of 40 rows differ.
- `clang -E -P` default == deny 50 of 50; gcc-16 `-D__clang__` default == gcc-16 deny 25 of 25; gcc plain default != deny 50 of 50 (the arm is live).
- gcc-16 arm64 -O2 compile of the kit's text is name independent (same object from def.c and a copy named zz.c; 1 case).
- pcrec compiles: 606 + 606 + 117 (mend/r67, r67 is the S6075 plant form) = 1,329 of 1,500. C compiles ~2,930 of 3,000 (2,418 + 32 + 12 + ~234 -S + 6 + 200 -E + 25 + 40 control).
- The gcc arm/`#else` split: every WL row of 365 has the test text in the gcc arm (coordinator's statement re-read: 356 d = 0, 7 at d = 1, 2 at d = 2).

## End
CRITIC COMPLETE objects
