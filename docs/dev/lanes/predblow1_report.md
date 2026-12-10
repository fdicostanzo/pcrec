# predblow1 — where the automaton's state count explodes, and how the language can steer away

Lane predblow1 (opus), 2026-11-30, branch `lane/predblow1` cut from `lane/pred-rev28`.
A measurement lane: nothing under src/ cli/ lib/ memfn/ tests/ scripts/ was touched,
docs/design/ was not edited. Owner's question (verbatim, from the brief): "how far we
can get before the combinatorial trap hits. Does even the most basic set of
instructions get too many states too fast? What are the forms that cause the most
trouble and how can the language be used to steer away from them? Eg Someone might
type a+ when a bound of 3 is acceptable".

Every size and match claim below is RUN (the line in `growth.out` or
`realcensus.out` is named) unless it is marked "hand-worked" or "inference".

## STATE AT HANDOFF

- STATE: done. Rulings file `predblow1_rulings.md` was empty at every re-read
  (launch, before each commit, before this report): last R-n applied: none.
- `growth.py` full run: `RESULT: PASS`, exit 0, 188 s; 9 checks ok (PREMISE,
  MIN-LANG, MIN-INDEP, LANG, CLASS, THEORY, LAZY, STEER, SABOTAGE); the sabotage
  matrix's 7 plants each turned their own check red.
- `realcensus.py`: 6,099 distinct (pattern, encoding, -i) blocks from tests/**/*.rxt,
  5,654 compiled; summary in `realcensus.out`.
- PREMISE: the manager's twelve numbers re-run identically, BUT they are the
  subset-construction (built) counts, not the minimal ones: the manager's script
  `scratch/pred/growth/g.py` calls `d.minimize()` and discards the DFA it returns
  (pgraph's `minimize` returns a new DFA; it does not minimize in place). So "a+ 4"
  is built; minimal is 3 (start, accept, dead). Every conclusion the manager drew
  survives (the exponential rows stay exponential; minimal is built minus one there).
- One defect found in the prototype (pgraph.py, read-only, not fixed): `DFA.minimize`
  raises IndexError when every state has the same accept bit (Moore's loop stops on
  round one with labels {1} or {0} and writes past a one-row table). growth.py
  wraps it (the minimal DFA there is one state) and says so in its docstring.
- Owed: none. Nothing queued.

## THE CENSUS

Conventions (all RUN by growth.py unless marked). "whole" = the region judged whole
(anchored both ends); "search" = the match-end detector, the whole DFA of
`(?s:.)*(?:X)`, which is what an unanchored DFA scan runs. DFAs are COMPLETE (a dead
state counts when the language has one) over the prototype's alphabet. "NFA" = the
Thompson NFA's state count. Sizes at n, 2n, 4n...; "per doubling" is the state ratio.

### Answer to "does even the most basic set get too many states too fast?"

No. Every construct on its own is cheap; only COMBINATIONS explode, and only one
combination shape among the plain regex forms. Measured (growth.out, SHAPES and
FAMILY rows):

| shape | NFA | minimal states | growth |
|---|---|---|---|
| `a+`, `[a-z]+`, `(?:a\|b)*`, `a+b+c+`, `\w+@\w+\.com` (no size) | 5-16 | whole 2-9, search 1-8 | none |
| class count `[a-z]{n}`, `a{n}`, `a{0,n}`, `a{n,}` (whole) | n+2 | n+2: 6, 10, 18, 34, 66 | linear (x1.9 per doubling) |
| `a{1,n}` SEARCH | n+2 | 2 at every n | constant |
| alternation of n literals (search) | ~5n | 20, 40, 75, 141, 187 | linear (a trie) |
| nested counts `(a{n}){n}`, `(a{0,n}b){n}` | n^2 | 66 -> 258 at n=8 -> 16 | quadratic (counts multiply) |
| DISJOINT tail after a loop: `a[^a]{n}`, `a[b-z]{n}` (search) | n+3 | 6, 10, 18, 34, 66 | linear |
| window `a.{0,n}`, gap `a[^a]{0,n}a`, `a.{0,n}b` (search) | ~2n | 6..66, 7..67, 11..131 | linear |
| `a.{n,}` (search) MINIMAL | n+6 | 4, 6, 10, 18 | linear |
| `a.{n,}` (search) as BUILT by subset construction | | 17, 65, 1025, 262145 | exponential (x4 per +1) |
| OVERLAP tail after a loop: `a.{n}`, `a[a-z]{n}`, `x\w{n}`, `(?i)a.{n}` (search) | n+4 | 8, 32, 512, 32768 at n=2,4,8,14 | exponential, 2^(n+1) |
| textbook `(a\|b)*a(a\|b){n}` (whole) | | 9, 33, 513, 32769 | exponential, 2^(n+1)+1 (= hand-worked; check THEORY) |
| `ab.{n}`, `\ba.{n}` (search) | | 8, 21, 144, 2584 | exponential, base ~1.62 (Fibonacci numbers; inference: heads cannot start at adjacent positions) |
| anchored `\Aa.{n}`, `(?m)^a.{n}$` (search) | | 7..67 | linear |
| `\b(?:n literals)\b`, `(?:\w+\b\W){n}` | | 20..107, 10..66 | linear |

The owner's example runs the other way, and the reason is worth saying in his
terms: a bound costs a state per unit of the bound only where the count is
checked against something (an anchored end, or what follows it); in a search,
`a{1,3}` and `a+` cost the same 2 states, because "the last character was an a"
is all a match-end detector needs. Anchored (`whole`), `a{1,100}` costs 102 states
and `a+` 3. Neither is the trap.

### Predicate operations (growth.out, the second block of FAMILY rows)

| operation | witness | minimal states (whole) | growth |
|---|---|---|---|
| `A & B`, linear operands | a-count mod n & b-count mod n+1 | 7, 21, 73, 273 at n=2..16 | quadratic (the product, irreducible) |
| `A & B`, exponential x linear | n-th-from-end & b-count mod n | 12, 60, 1020 at n=2,4,8 | exponential, times n |
| k-fold `&` | `.*a.* & .*b.* & ...` (k letters) | 4, 16, 256 at k=2,4,8 | exponential in the NUMBER of operands, 2^k |
| `A & ~B`, B ambiguous | `[ab]* & ~[ab]*a[ab]{n}` | 9, 33, 513, 32769 | exponential: the cost is determinizing B, not complementing |
| `A & ~B`, B unambiguous | `[ab]* & ~[ab]*ab{n}` | 7, 11, ..., 67 | linear |
| nested `~(A & ~B)` (filter-only) | B ambiguous | 9, 33, 513 | same as one `~`: no extra level |
| `A & B`, B a count | `[ab]* & a{n}` | n+2 | linear |
| a hole with n values | `x${["w1",...]}y` | 22, 37, 62, 109 | linear (an alternation) |
| numeric hole `<N` | N=10..10000 | NFA N+4 and built N+2; minimal 4, 5, 6, 7 | minimal logarithmic in N; the BUILT path is linear in N's value |
| lookahead as checker | `.*(?=a.{n}b).*` | 9, 33, 513, 32769 | exponential (same as the overlap tail) |
| lookbehind as checker | `.*(?<=a.{n})b` | 12, 48, 768, 49152 | exponential, 3 x 2^n |
| k lookaheads | `(?=.*a)(?=.*b)...` | 4, 16, 256 | exponential in k, 2^k (same as k-fold `&`) |

Nested `~` with no tower: in today's documents `~` is filter-only (a complement
cannot be placed), so a nest of `~` at the stretch level is a Boolean combination of
whole-stretch languages and costs at most the product of its operands' DFAs (RUN for
one nest; the bound is hand-worked). The non-elementary tower of the literature needs
a complement under concatenation; in this language that arises only through an `&`
result placed in a hole and then complemented again — NOT measured (OPEN).

### Captures (studies/dfacap_spike/tdfa.py, growth.out CAPTURES)

| pattern | untagged states | tagged states | registers | copies |
|---|---|---|---|---|
| `(a\|b)*(a)(a\|b){n}`, n=2,4,8 | 12, 48, 768 | 28, 112, 1792 | 6, 8, 12 | 68, 437, 11684 |
| `(a{0,n})(a{0,n})`, n=2..16 | 5..33 | 5..33 | 3 | 0 |
| `((\w+)\s){n}`, n=1..8 | 3..17 | 3..17 | 3..9 | 0 |
| `(a\|ab)(c\|bcd)(d*)` | 7 | 8 | 4 | 5 |

Captures leave linear forms alone (no copies, registers ~ groups) and multiply an
already-exponential form (x2.3 states, copies growing faster than states).

### pcrec's own machines and caps (growth.out PCREC; main tree build/pcrec, read-only)

Caps (src/core/limits.def, read-only): table DFA 32,000 states (not raisable);
computed-goto DFA 10,000 (raisable); subset elements 48,000,000; the auto route's
attempt budget 30,000,000 elements; context atoms 16 per machine. Over a cap,
`--engine=auto` falls back to the VM with an `engine_why` stamp; `--engine=dfa`
refuses (APPROACH.md "Determinization safety valve").

- `a.{n}`: DFA through n=14, VM from n=15 ("dfa overflowed: >32000 states").
- `x\w{n}`: DFA through 14, VM at 16. `(?:a|b)*a(?:a|b){n}`: forward machine
  12,288 states at n=12 (3 x 2^12), VM at 14.
- `a.{n,}`: DFA at n=8 with a 10-state forward machine; VM from n=16 "dfa overflowed:
  >32000 states", although the minimal match-end DFA has 18 states (pgraph). Inference
  (consistent with every number, not read in the code): pcrec's cap binds on the
  construction before minimization, which pgraph's built count shows is 262,145
  subsets at n=16. A linear language is refused by the exponential construction path.
- linear forms: `a[^a]{n}` forward 258 at n=256; `a.{0,n}` 258 at 256; `a{n}` 2 table
  states to n=5000 and `a{1,n}` 3 to n=1000 (pcrec turns the count into something small).
- Unicode: `\w{n}` utf8 is as small as byte. `\p{L}{n}` utf8 is refused at n=4 and 16
  for EMITTED SIZE (1.37 MB and 5.7 MB of C over the 1 MB limit), not states; at n=64
  it reaches the VM ("dfa overflowed: >21052 states"). `\b\w{n}\b` utf8: 18 states at
  n=16. The prototype has no UTF-8 byte level; its Unicode rows are pcrec's.

### Real patterns (realcensus.out)

6,099 distinct blocks of the repository's .rxt corpora; 5,654 compiled with
`--features all --no-captures` (445 refused: mostly the corpus's deliberate error
cases: syntax errors, unimplemented properties, unbounded lookbehinds, callout code). Largest TABLE machine per artifact (a lower
bound: computed-goto machines have no table):

| largest machine | patterns |
|---|---|
| no table machine | 1,341 |
| 1-9 | 3,646 |
| 10-99 | 543 |
| 100-999 | 116 |
| 1,000-9,999 | 8 |
| 10,000-31,999 | 0 |
| over the cap (VM fallback, "dfa overflowed") | 4 |

So 12 of 5,654 (0.2%) have a machine of 1,000 states or more or overflowed, in a
corpus that is built to be adversarial; none sits between 10,000 and the cap. Their shapes: an alternation whose branches overlap under
a large count (`((a)|ab){0,4000}c`, 8,002 states: linear in the count); an overlapping
counted class after an alternation (`(a|bc|de)[a-z]{8}.q`, 2,049: the overlap tail);
nested counts (`(a{10,20}){10,50}`, 782); and over the cap: `(?:ab){0,16000}` and
`a.{1,50000}z` (linear but huge counts), `(1{0,30}?[^]abc][^abc]){28,30}0+|a` (nested
counts), and 17 negative one-character lookaheads in a row (the context-atom cap, 16).
The VM-routed patterns are routed by construct (lookarounds 737, backreferences ~340,
atomic/possessive 252, `\K`, recursion, callouts), not by size.

## THE TROUBLE FORMS

Ranked by growth, each with its measured witness (growth.out) and why.

1. EXPONENTIAL — a counted stretch after an overlapping unbounded loop (the
   "n-th from the end" family). `a.{n}`, `x\w{n}`, `a[a-z]{n}`, `(a|b)*a(a|b){n}`:
   2^(n+1); pcrec's cap is hit at n=14-15. WHY: the scanner cannot know which of the
   last n characters started the match, so it remembers the set of positions where a
   head was seen; with the head inside the tail's class, every subset is reachable.
   The base shrinks when heads cannot overlap densely (`ab.{n}`, `\ba.{n}`: ~1.62^n).
   Literature: [RAdfa] documents `[01]*1[01]{N}` at about 2^(N+2) states — agrees with
   2^(n+1)+1 here (their count includes their own start/dead conventions).
2. EXPONENTIAL — complement of an ambiguous pattern: `~[ab]*a[ab]{n}` costs 2^(n+1),
   the cost of determinizing B; complementing a DFA is free. Of an unambiguous B:
   linear. Literature: [Ber21+]/[GN12] (complement is the expensive operator) agree for
   the DFA; their double-exponential and non-elementary bounds are for REGEX TEXT size
   and for complement under concatenation, neither measured here.
3. EXPONENTIAL IN THE NUMBER OF OPERANDS — k-fold `&` of "contains" filters and k
   stacked lookaheads: 2^k (each operand is a bit the DFA must remember). Literature:
   [GN12] (`&` of many operands is the expensive case) agrees in kind.
4. EXPONENTIAL — lookarounds whose bodies carry an overlap tail: `.*(?=a.{n}b).*`
   2^(n+1)+1, `(?<=a.{n})b` 3 x 2^n. These are the overlap tail again, moved inside a
   checker; [MM19]/[Ber21+] bound lookahead DFAs double-exponentially, and no witness
   here reached past single-exponential (the double-exponential case is OPEN).
5. EXPONENTIAL ON THE CONSTRUCTION PATH ONLY — `a.{n,}`: minimal linear (18 at n=16),
   built 262,145; pcrec refuses it at n=16. Also the numeric hole `<N`: built linear in
   N's value, minimal logarithmic. The trap here is the algorithm, not the language.
6. POLYNOMIAL — products of independent linear operands (a-count mod n & b-count mod
   n+1: n(n+1)), nested counts `(a{n}){n}` (n^2), exponential x linear (times n).
7. LINEAR — every count on its own, disjoint tails, windows `{0,n}`, anchored
   tails, literal alternations and holes with n values, `\b` around literals.
8. CONSTANT — loops (`+`, `*`), and any count in a search whose end nothing checks.

Where measurement and literature agree: the n-th-from-end exponential ([RAdfa]);
determinization as the cost of complement ([Ber21+], [GN12] for the DFA side); the
lazy DFA as the standard escape (visited states bounded by subject length:
`a.{12}` visited 4,524 of 8,193 states on a 20,000-character subject; `a.{4}` all 33).
Where the measurement adds: the language's filter-only `~` removes the tower for
stretch-level nests; Unicode classes in pcrec bind on emitted bytes before states.

## STEERING

Proposals, not rulings. "Answers" were RUN on 3,004 subjects over {a, b, x, \n}
with python `re` and libpcre2 FIND-ALL; they agreed with each other on every row
(growth.out STEERING).

| trouble | rewrite | states (search, min) | answers |
|---|---|---|---|
| `a.{4}` | `a.{4,}` (unbound the tail) | 32 -> 6 | same yes/no on every subject; spans differ (the tail runs to the line end) |
| `x\w{4}` | `x\w{4,}` | 32 -> 6 | same yes/no; spans differ |
| `a.{4}` | `(?=a.{4})` (a checker) | not a region (reads past the stretch) | same yes/no; empty match |
| `a.{4}` | `a[^a]{4}` (disjoint tail) | 32 -> 6 | DIFFERENT question (first difference `xaaxaxaaabbaa`) |
| `a.{4}` | `\Aa.{4}` (anchor) | 32 -> 7 | different question |
| `.*a.{4}` | `.*+a.{4}` (possessive) | 32 -> 32 | different: never matches |
| `(a\|b)*a(a\|b){4}` | `(?>(a\|b)*)a(a\|b){4}` (atomic) | prototype has no atomic group | different: never matches |
| `a{1,3}` | `a+` (owner's example) | 2 -> 2 | same yes/no; spans differ (first difference: a run of 4+ a's) |

So for the exponential family, the only answer-preserving rewrites in plain regex
are the ones that change what is reported but not WHETHER it matches (unbound the
tail; move it into a checker). Possessive and atomic forms do not help: they change
the answers, and the DFA has no backtracking for them to prune. Disjoint classes and
anchors help only when they are what the user meant.

What the language could do (for the owner's goal "all dfa unless specified by user",
core/principles/all-dfa):

1. A compile-time SIZE ESTIMATE per piece, from the shape alone (no construction):
   an overlap test between an unbounded loop's class (or the search prefix) and a
   counted tail's head gives the exponent; counts multiply; `&` of k overlapping
   operands adds k bits; complement of an ambiguous operand inherits its estimate.
   Every row of THE TROUBLE FORMS is such a shape. (Proposal; the estimator is not
   built or measured.)
2. A WARNING naming the piece and its cost: "piece `x\w{50}` after the search's
   start: about 2^51 states; the DFA cap is 32,000". The line-4 style of the documents
   (a refusal names every way in) fits: the message names the piece, the cap, and the
   ways out (unbound the tail, a checker, a declared budget, allow the VM).
3. A DECLARED BUDGET (per file or per piece) the estimate is checked against, with a
   compile error naming the piece when it is exceeded.
4. A LAZY DFA as the declared alternative to the VM: it keeps "all DFA" semantics and
   bounds states by the subject (RUN above); its cost is a run-time cache, not states.
   (Proposal; pcrec has no lazy DFA today.)
5. Automatic fallback to the VM only when the user allows it (as `--engine=auto` does
   today; the all-dfa goal makes it opt-in).
6. Fix the construction path before warning on it: `a.{n,}` and numeric holes are
   small languages with exponential or value-linear construction; minimizing as the
   construction goes (or building counts as counters, APPROACH.md's bounded-repeat
   item) would remove them from the warning list. (Proposal; measured need: pcrec
   refuses `a.{16,}` today.)

Pieces cheap enough never to need any of this (RUN): loops, literals and literal
alternations, any single count, disjoint tails, windows `{0,n}`, anchored tails, `\b`
around literals, holes with any number of literal values, `&` of a count with a loop,
`~` of an unambiguous pattern, captures on any of these. The estimate only has to
find the overlap shape, the many-operand `&`/lookahead stack, and ambiguous
complements.

## WHAT WAS TESTED

`growth.py` (full run, growth.out, `RESULT: PASS`):

| check | what it controls | result | its plant |
|---|---|---|---|
| PREMISE | the manager's 12 numbers re-run identically (as built counts) | ok | — (a re-run) |
| MIN-LANG | three spellings of one language get one minimal count (3, 3, 3) | ok | `nomin` caught |
| MIN-INDEP | pgraph's minimal count == an independent Brzozowski count | ok, 265 DFAs, 0 differ | `badmin` caught |
| LANG | every family's smallest minimal whole DFA == python `re.fullmatch`, exhaustive over {a,b,x,\n} to length 6 | ok, 26 patterns | `flipacc` caught |
| CLASS | each of 37 families' measured growth == its declared class | ok | `linexp` (a linear family declared exponential) caught |
| THEORY | `(a\|b)*a(a\|b){n}` == hand-worked 2^(n+1)+1 | ok: 9, 33, 513, 32769 | `theory` caught |
| LAZY | on-the-fly subsets visited == built-DFA states visited | ok, 4 patterns | `lazyskip` caught |
| STEER | every rewrite claim held on python `re` AND libpcre2 | ok, 9 rows | `keepsame` caught |
| SABOTAGE | each plant turns its own check red | ok, 7 of 7 | — |

The two minimizer plants also move counts other checks read (MIN-INDEP, CLASS,
THEORY go red with them); that is stated in the script.

Not checked against an oracle: pcrec's machine counts (parsed from the artifact's
table sizes; computed-goto machines are invisible to the parse), and the
realcensus classification by shape (by reading the 25 largest rows).

## OPEN

- The double-exponential lookahead witness ([MM19]/[Ber21+]) and the tower for a
  complement placed through an `&` hole and complemented again: not constructed.
- Whether pcrec's state cap binds before minimization (inference from `a.{n,}`
  overflowing at n=16 with a minimal 18-state language): read src/ to confirm.
- The proposed size estimator: not built; its accuracy against the measured families
  is the obvious first test.
- Unicode at the byte level in the prototype: not supported; Unicode rows are pcrec's.
- The realcensus counts table machines only; 1,341 artifacts have none. A pcrec stamp
  of each machine's state count would make the census exact (filed here, not proposed
  as a build).
- The capspike census class was not used separately: the whole corpus was compiled
  instead (it contains that population).
- Proposed doc edit (not made, docs/design/ is not this lane's): core/principles/
  all-dfa could name the overlap shape, the k-operand stack and the ambiguous
  complement as the "maybe" category with this report's measured costs.
- pgraph.py's `minimize` IndexError on a one-accept-class DFA (prototype defect, for
  predgraph's owner).

## EVIDENCE AND COMMANDS

Evidence dir: docs/dev/lanes/predblow1_evidence/ (its CLAUDE.md lists the files).

    python3 -I -B docs/dev/lanes/predblow1_evidence/growth.py > docs/dev/lanes/predblow1_evidence/growth.out
        # 188 s; last line RESULT: PASS; exit 0. `quick` = smaller sizes (~30 s);
        # GROWTH_SABOTAGE=nomin|badmin|flipacc|linexp|theory|keepsame|lazyskip plants one defect
    python3 -I -B docs/dev/lanes/predblow1_evidence/realcensus.py docs/dev/lanes/predblow1_evidence/realcensus.tsv 8 > docs/dev/lanes/predblow1_evidence/realcensus.out
        # ~3 min on 8 threads, niced; each compile under scripts/watchdog -s 60 -m 3g

Inputs, read-only: docs/dev/lanes/predgraph1_evidence/pgraph.py,
studies/dfacap_spike/tdfa.py, studies/andspike/p2cb.py (libpcre2 at
/usr/lib/x86_64-linux-gnu/libpcre2-8.so.0), /home/pcrec/projects/pcrec/build/pcrec,
src/core/limits.def, APPROACH.md, docs/dev/pred/literature.md. The manager's premise
script: $PCREC_TMPDIR/scratch/pred/growth/g.py.
