# Lane predgraph1 — a spike of the predicate graph form

The owner asked for this spike on 2026-11-30 (record "2026-11-30 OWNER RULING — case-flag-by-spelling: "yes"
(option (a) in the graph form ...) — and a REQUEST: a spike of the graph form"). His words: "i want to make sure
it's possible and/or see its limits as those may become language design decisions. Fully a spike and the final
design may be different but i want to know it's possible because frankly I've been operating on faith that it is."

**Answer: the form is possible.** A Python prototype of it reproduces every printed ruled line it was given:
32 programs, all three modes. It agrees with libpcre2 and python3 `re` on 30,652 subject runs of 316 regex-only
patterns. It agrees with a libpcre2 callout oracle and with brute force over re-casings on every evaluated `&`
and `~` program it could build. Its limits are listed below as language decisions. Two of them are new and not
ruled: what case mark an edge made by `&` carries, and, following from it, that `&` stops being symmetric under
an explicit flag. PROTOTYPE, NOT PRODUCT. Nothing here rules.

## STATE AT HANDOFF

- STATE: done. The spike is built and tested, and its output is committed. `pgraph.py all` ends `RESULT: PASS`
  (docs/dev/lanes/predgraph1_evidence/pgraph_tests.out).
- OWED: none.
- Rulings file: `predgraph1_rulings.md` was empty at every re-read (before each commit, before the full run,
  before this report). No R-n applied.
- Nothing under docs/design/ was edited. Proposed edits are under OPEN.
- Time: about 45 minutes of work of the three-hour limit (the Python runs are fast: the full model, including
  14 sabotage subprocesses, takes about 35 s). Rule (b) of the product-edge mark was built after the first pass.
  Not built: nested lookarounds inside a lookaround body, tagged-DFA captures for B's labels, label tests
  inside the product, range-set alphabets.
- A process slip, reported: one stuck run of my own was found with `pgrep -f` (forbidden by the house rule)
  before it was killed with `scripts/safekill`. Later checks used `ps` and TaskStop.

## THE FORM

The form is a **syntax graph whose leaves are character edges**. An `&` or a `~` is evaluated where it is
written and replaced by an **automaton region**: a priority NFA made of the same character edges. One region can
hold syntax and automaton parts side by side. The six properties from the owner's list:

| owner's property | in the form |
|---|---|
| 1. what all literals are converted into | every `/../` literal is parsed into regions under its own file's options |
| 2. preserves holes and other syntactic values | a hole, a group (number and name), a lookaround, a backreference, a quantifier (greedy or lazy) and an unevaluated `&` are nodes; nothing is pasted as text |
| 3. notes i flag settings | every character edge carries its case mark (below) |
| 4. set up for intersections et al | `&`, `~`, lookarounds and anchors in an operand are ONE construction: A's priority NFA run in product with deterministic checkers (cond_family.md C3) |
| 5. back to text | the predicate spelling (exact), and PCRE text by ordered state elimination |
| 6. forward to dfa/nfa | Thompson priority NFA; a backtracking matcher (WHOLE, SEARCHED, FIND-ALL); subset construction to a DFA, then minimization |

**Leaf: the character edge.** It holds:

- the set as written (a class, a negated class, `.`);
- whether case is folded;
- a **case mark** saying how its case was decided:
  - `own`: an explicit flag decided it. The flag was written in the literal (`(?i)`, `(?-i)`, `(?i:..)`,
    `/../i`, an option hole), or applied at a place.
  - `file`: its file's weak program option `i` decided it.
  - `open`: no flag decided it.
- An edge made by a product also keeps the **left side's case-sensitive spelling** (used by `-i`, below).

**Syntax nodes.** Sequence; ordered alternation (order is preference); repeat (lo, hi, greedy or lazy); group
(its number and name, which become the label); assertion (`^ $ \A \z \Z \b \B`).

**Boxes** (not evaluated in the syntax graph):

- **lookaround**: unevaluated until it is placed;
- **backreference**: opaque, with no automaton;
- **hole**: its expression, plus the EXPLICIT case flag in force where it stands (`i`, `-i` or none);
- **unevaluated `&`**: a side has no automaton (a backreference), or the right side is a label test. The matcher
  judges it on the stretch (cond_family.md C4).

**Automaton region** (the result of `&` or `~`). A priority NFA with these edges only:

- character edges with marks;
- ordered epsilon edges;
- group-open and group-close tag edges (A's labels);
- loop entry and exit edges (they carry PCRE's empty-iteration rule).

**Operations:**

- **resolve**: fill each hole with its expression's ONE resolved pattern, as resolve-then-insert says. A binding
  is resolved in the file where it is written (one-scope-rule). A macro argument is resolved first;
  `any_case(rx)` is its body, `/(?i:${rx})/`.
- **evaluate `A & B`**: the product of A's NFA with B's DFA as a checker. The checker starts where the stretch
  starts and is read where it ends. The product's paths are A's paths, in A's order, whose stretch B admits.
  `A & ~B` is the same product with the checker's accept inverted. Inside an operand:
  - a lookahead starts an obligation (a DFA started at the point and read when it accepts or dies);
  - a lookbehind reads a checker started at the stretch start;
  - `^ $ \A \z \Z` are those same checkers, fixed to the stretch's ends;
  - `\b`, `\B` and written lookarounds may read outside the operand. That is decided by the automaton itself:
    the error is raised on a path where the answer would depend on text outside the stretch (core/filters/
    operand-context).
- **place**: an explicit flag at a place visits every `open` or `file` edge of the placed pattern. This includes
  edges inside unevaluated lookarounds, which is PCRE's rule for regex text, and the edges of automaton regions,
  which is widening. Each such edge becomes `own`, so a nearer explicit flag wins over a farther one.
  - Under `i`, a spelled edge folds case. A product edge's set is replaced by its case closure. That is exactly
    "a text holds iff some re-casing of it is a member". DIFFERENTIAL 3 checks it against brute force.
  - Under `-i`, see minus-i-over-result in the table.
- This one walk reproduces case-flag-by-spelling as he said yes to it: "Every literal becomes this graph. Each
  letter edge carries how its case was decided. `&` and `~` are evaluated where written. Lookarounds inside regex
  text stay unevaluated until placed. An explicit `i` at a place widens only the open edges." The split he
  accepted (`/(?i)${/x(?!ab)../}/` refuses `xab`; `/(?i)${/x(?!ab)../ & /x.*/}/` holds on it) falls out of WHEN
  the lookahead is evaluated. No rule names it.

## WHAT WAS BUILT

Everything is in `docs/dev/lanes/predgraph1_evidence/pgraph.py`, a standalone python3 file of about 2,300 lines.

- A **parser** for a PCRE subset:
  - literals, classes, `.`, `\d \w \s` and their negations;
  - alternation, capturing and named groups, `(?:..)`;
  - greedy and lazy `* + ? {n} {n,} {n,m}`;
  - scoped and unscoped flags `(?i) (?-i) (?i:..) (?s) (?m)`, with PCRE's carry of an option change into later
    branches;
  - `^ $ \A \z \Z \b \B`;
  - lookahead and lookbehind;
  - backreferences `\N` and `\k<name>`.
- The **predicate level**:
  - holes `${..}`, `&`, `~`, `!`;
  - bindings (resolved in their own file), files with weak options, string constants, arrays (several values
    become one alternation);
  - numeric tests `<n` (an automaton built directly);
  - label tests `(h: X)` and `(h ?: X)`;
  - the option hole `(?${o})`;
  - macros (`any_case` defined by its body).
- **Resolve, place, evaluate**: one product construction (`product`), which also checks operand context;
  determinization, complement and minimization.
- **Forward**: Thompson compile; a backtracking matcher with PCRE leftmost-first semantics. It handles captures,
  the empty-iteration rule, lookarounds, backreferences, and unevaluated `&` judged on the stretch. A DFA gives an
  independent WHOLE answer.
- **Back**: `expr_text`, the predicate spelling of the unevaluated form. `Printer`/`elim_text` give PCRE text,
  with case marks printed as `(?i:..)` or `(?-i:..)` only where they matter.
- **Alphabet**: ASCII, plus É, é, ſ (long s) and K (Kelvin sign), plus one OTHER symbol standing for every other
  code point. A complement is therefore correct over all of Unicode for membership. Case relations: `ascii` (the
  default tables of PCRE2's 8-bit library), `ucp`, and `restrict` (PCRE2's `r`).

## WHAT WAS TESTED

All counts are from `pgraph_tests.out` (seeds fixed: 1130, 2, 3, 4).

- **PREMISE**: libpcre2 10.46 (2025-08-27; the system `libpcre2-8.so.0`) loaded through
  `studies/andspike/p2cb.py`. `/(?i)${C}/` with C := `/[a-z]x/ & /[A-Z]x/` gives WHOLE `ax` FAILS and `AX` FAILS,
  as printed.
- **RULED: 32 of 32 programs** reproduce every printed answer in WHOLE, SEARCHED and FIND-ALL:
  - every printed line of core/holes/resolve (four, one of them the line-4 compile error);
  - core/holes/flags/in-filter (four, including "C as a program");
  - core/holes/and-in-hole;
  - core/filters/and;
  - core/filters/complement (five, including the three label lines and the `~` on a test error);
  - lib/modifiers/any-case (four);
  - the case-flag-by-spelling examples (`/(?i)${A & A}/` and `/(?i)${A}/` with A := `/(?-i)ab/` FAIL on `AB`;
    `/(?i)${/(?!ab)[abAB]{2}/}/` FAILS on `ab`);
  - for context, the five lines of core/holes/flags and the three of core/patterns/flags.
- **ROUND TRIP 1** (the unevaluated form printed in the predicate spelling, re-parsed): 30 programs, 0 differ.
- **DIFFERENTIAL 1** (regex only, 316 patterns: 300 random plus 16 hand-picked, including the empty-iteration
  cases):
  - 30,652 subject runs against libpcre2: WHOLE, SEARCHED with every group, FIND-ALL with PCRE2's empty-match
    retry. 0 mismatches;
  - 30,070 runs against python3 `re` (ASCII): 0 mismatches;
  - 28,906 runs of the DFA's WHOLE against the backtracker's: 0 mismatches.
- **DIFFERENTIAL 2** (`P & Q` and `P & ~Q`): 83 programs built and 7,553 subjects.
  - WHOLE against python `re` (both sides judged on the text alone): 0 mismatches.
  - SEARCHED against andspike's libpcre2 callout oracle (P's ends in P's preference order, Q checked on the
    stretch alone): 0 mismatches.
  - 2,548 runs whose left operand holds an anchor or a lookaround were excluded from the SEARCHED comparison. In
    an operand those read the stretch (core/filters/and), but the oracle runs P in the whole subject, so it
    cannot judge them.
  - Of the 157 generated programs, 74 were refused (68 operand-context, 6 nested lookaround). That is the
    random generator putting `\b` or a lookaround at an operand edge.
- **DIFFERENTIAL 3** (`/(?i)${P & Q}/` and the `~` form, against brute force over every re-casing with python
  `re`): 87 programs and 7,743 subjects, 0 mismatches.
- **ROUND TRIP 2** (the evaluated form as PCRE text, run by libpcre2 and re-parsed by the form): 91 programs and
  8,281 subjects.
  - Set (WHOLE) mismatches: 0. Preference (SEARCHED and FIND-ALL) mismatches: 0.
  - No loop needed the mixed order that has no star form.
  - Text was at most 38 characters for these small programs.
- **SABOTAGE**: 14 plants, each running the whole model except this section, in a subprocess. Every one of the
  16 check families in the clean run was turned red by at least one plant. The per-family list is at the end of
  `pgraph_tests.out`. Some families and the plants that reach them:
  - `premise` by `sidesfirst`, the reversed 2026-11-19 rule;
  - `RULED` by eight plants;
  - `ROUNDTRIP1` by `printflag`;
  - `DIFF1 pcre2` and `DIFF1 python` by `emptyiter` and `dotnl`;
  - `DIFF1 dfa` by `detnoeps` and `minterm`;
  - `DIFF2 searched` by `prodorder` and four others;
  - `ROUNDTRIP2 set` by `elimdrop`;
  - `ROUNDTRIP2 priority (hand)` by `elimlazy`;
  - `LIMIT left decides` by `prodorder`;
  - the mark-rule symmetry check by `marklhs` and four others.
- **Rule (b) of the mark** (`PGRAPH_MARK=either`, output `pgraph_tests_markeither.out`): RULED 32 of 32, and
  every differential and round trip identical to rule (a), with 0 mismatches.
- **Exit status**: the model exits non-zero iff its last line reports a failure.

## LIMITS AS LANGUAGE DECISIONS

Classes: **impossible** (in principle), **costly** (possible, with a price to name), **not built** (in the spike
only), **works** (looked for a limit and found none).

| limit | class | witness and measurement | the decision it forces | options |
|---|---|---|---|---|
| state blowup of `~` and `&` | costly | `~/[ab]*a[ab]{n}/` minimal DFA 2^(n+1)+1 states (n=10: 2,049); `/[ab]*/ & ~that` product 7,173 NFA states; `/[ab]*a[ab]{n}/ & /[ab]*b[ab]{n-1}/` 7,941 states at n=10; each built in under 0.2 s in Python | is a size cap part of the language (line 4's "compile error naming the limitation" extended to "over budget")? | (a) a cap, then a compile error; (b) past the cap, keep the `&` as a box judged on the stretch (C4), allowed only where no explicit flag must widen it; (c) a lazy DFA at run time |
| evaluated text size | costly | PCRE text of `/[ab]*/ & ~/[ab]*a[ab]{n}/`: 254 chars (n=1), 817 (n=2); P&Q: 80, 310; n=3 did not finish within minutes in Python. `/\d+/ & <100` prints hundreds of chars (the automaton was not minimized first). Small cases read well: `/\d+/ & ~/7\d*/` gives `[0-689]\d*` | is "back to text" (property 5) a contract, or a view for examination? | (a) a view only: may be large, printed on request; (b) print the unevaluated spelling plus "evaluated"; (c) minimize, then use better elimination heuristics |
| preference through text | costly (rare) | a state whose loop edge sits BETWEEN its exits has no star form that keeps the order; 0 such states in 91 random programs, 0 preference mismatches in 8,281 subjects | must evaluated text keep SEARCHED answers, or only the set? | (a) set-exact, preference-exact where measured; (b) refuse text for such states |
| left decides inside a product | works | SEARCHED `aaa`: `/a+?/ & /a*/` gives `a`@0, `/a*/ & /a+?/` gives `aaa`@0. The product keeps A's order exactly (DIFF2: 0 mismatches against the callout oracle); B needs only set semantics | none: "the left side decides" is directly buildable | — |
| B's labels through a product | costly | `/(?<x>a+)(?<z>b?)/ & /(?<y>a)a*b?/` on `aab` reports `x`, `z`; `y` is lost (B is a DFA checker) | does an evaluated `&` export the right side's labels (core/filters/and: "`&` also joins B's labels")? | (a) B as a tagged DFA (dfacap_spike F1: exact on its subset), cost in states; (b) `&` with B's labels stays a box judged by the VM (C4); (c) only A's labels, when evaluated |
| widened labels | not ruled; the form implies an answer | `/(?i)${/(?<c>a*)(?<e>A*)/ & /.{3}/}/` on `aAA`: the form reports `c` = `aAA`, `e` empty (the first path of the WIDENED graph on the text itself). The member `aAA` has `c` = `a`. So the form's labels can match no member's | widened-labels | (a) the widened graph's first path (built; simple); (b) the labels of the member reached by A's order (needs a search over re-casings: costly) |
| the mark of an edge made by `&` | NEW, not ruled; both rules built | under rule (a), the LEFT side's mark: `/(?i)${/[a-z]x/ & /(?-i)[a-z]x/}/` WHOLE `AX` HOLDS, and swapped, `/(?i)${/(?-i)[a-z]x/ & /[a-z]x/}/`, FAILS. That breaks core/filters/and's "`&` is symmetric for whether a program holds" under an explicit flag. Rule (b) (`own` if own on either side's path; B run as an NFA in the product) gives FAILS both ways. Both keep RULED 32 of 32 and every differential. Sizes for `/[ab]*a[ab]{n}/ & /[ab]*b[ab]{n-1}/` at n=2, 4, 6: rule (a) 28, 105, 437 product states (B determinized); rule (b) 13, 15, 17 (B kept nondeterministic, so ambiguity moves the cost to matching) | whose flag decides an intersected letter? | (a) the left side's (asymmetric); (b) own on either side's path (symmetric; a complement side still has no paths, so only A's marks count there); (c) a compile error or warning when the sides' marks differ |
| minus-i-over-result | not ruled; the form implies an answer, which follows the mark rule | an edge is narrowed to the spelling its mark rule keeps, so only an edge from a weakly insensitive file moves. C := `/[a-z]x/ & /ax/` in a file `@options(i)`: `/${C}/` holds on `AX`; `/(?-i)${C}/` holds on `ax` only. C := `/[a-z]x/ & /Ax/`: under rule (a), `-i` keeps `ax`, and swapped (`/Ax/ & /[a-z]x/`) it keeps `Ax`; under rule (b), with both spellings, nothing holds either way (symmetric) | minus-i-over-result | (a) narrow to the spelling the mark rule keeps (built); (b) a no-op (a result is a set); (c) a compile error |
| own flag on a lookahead inside an operand | follows from the ruling | `/(?i)${/x(?-i:(?!ab)).. / & /x.*/}/` holds on `xab ` (the lookahead was evaluated into edges, so its `(?-i)` is gone; widening brings `ab` back) | does "own flags survive" reach a flag on an evaluated lookaround? | (a) no (built); (b) mark the edges the obligation constrains as own (rule unclear when the lookahead spans several edges) |
| lookarounds, `\b` at an operand edge | works (as ruled) | `/\bab/ & /.*/` and `/ab\b/ & /.*/` give the operand-context error; `/a\b / & /.*/` builds (inside the stretch); `/a(?=bc)/` errors (reads past the end); `/a(?=b)./`, `/.(?<=a)b/`, `/(?=ab)a./` build. The error is exact per path, not syntactic | none (core/filters/operand-context stands); how precise the error must be | (a) per path (built); (b) syntactic (refuses more) |
| `^` `$` in an operand | works (as ruled), a surprise | `/^a$/ & /a/` SEARCHED `xab` gives `a`@1: in an operand the anchors mean the stretch's ends (core/filters/and), not the text's | none; reading only | a warning where an anchor stands at an operand edge (already ruled: "redundant (a warning)") |
| nested lookaround in a lookaround body | not built | `(?=$)`, `(?=\B)` inside an operand: refused (6 of 157 random programs). Regular in principle (the obligation DFA would itself need a product) | none | build it |
| backreference | impossible (no automaton) / works as a box | `([a-z]+)\1` is not regular. With no flag, `/<${/([a-z]+)\1/ & /[a-z]+/}>/` judged on the stretch holds on `<abab>` and fails on `<aba>`; under `(?i)` it is line 4's error. Widening without an automaton is computable by backtracking with a case choice per letter (exponential), so "cannot be formed into one pattern" is true but "cannot be matched" is not | no-flag-nonregular-and; is line 4 about forming a pattern or about matching? | (a) line 4's error (built); (b) allow it, matched by the VM with case choices (costly) |
| finite backreference | costly | `/(?i)${/([a-z])\1/ & /[a-z]{2}/}/` is refused by syntax, though `([a-z])\1` has 26 members and is regular | "regular" judged by syntax or by language? | (a) syntax (built: any backreference); (b) language: expand bounded groups (size grows with the group's set) |
| case beyond ASCII | costly, needs a ruling | widening is the closure under the case relation in force. `/(?i)${/k/ & /[a-z]/}/` on K (Kelvin sign): `ascii` no, `ucp` yes, `restrict` no; `/(?i)${/s/ & /s/}/` on ſ (long s): the same. libpcre2 UTF `(?i)k` on the Kelvin sign: true; with `(?r)`: false | which case relation an explicit `i` at a place uses for a result: the place's mode, or each literal's? | (a) the place's (one closure); (b) per edge, from its literal (the mark carries the mode: more data per edge) |
| several values in a hole | works | `/<${[/a/, /ab/]}/` SEARCHED `<ab` gives `<a`; `[/ab/, /a/]` gives `<ab`: one alternation, array order is preference | none | — |
| a mixed set under `i` | works | `/(?i)${[/x(?!ab)../, /y(?!ab)../ & /y.*/]}/`: `xab` fails (regex text), `yab` holds (a result). Each value keeps its own nature; the walk handles the mix | the mixed `\|` cell of r117 item 2: the form answers it per branch | — |
| weak `i` in PCRE text | costly | a `file` edge prints as `(?i:..)` in PCRE text; re-parsed elsewhere, it becomes own. The predicate spelling keeps it (printed in its own file) | is PCRE text of a pattern from an `@options(i)` file an exact export? | (a) no: PCRE has no weak flag; (b) annotate |
| alphabet | not built | the spike's alphabet is ASCII plus five symbols plus OTHER. A product needs real range sets over Unicode (minterms) | none | build it with ranges |

Impossible in principle: only an automaton for a non-regular side (a backreference to an unbounded group; a test
on a label's value that compares two captures). Everything else in the table is a price or a choice.

## OPEN

- **New, for the manager to ask (not ruled):**
  - the mark of an edge made by `&` (product-edge-mark), with the symmetry witness above. Both rules are built,
    and both keep every ruled line. The spike leans to rule (b): it keeps core/filters/and's symmetry and makes
    minus-i-over-result symmetric too. Its cost is a product with B as an NFA, smaller at compile time and
    possibly slower to match.
  - Proposed slug: `and-edge-mark`.
- **Not ruled, the form's implied answers above:**
  - minus-i-over-result: narrow to the left spelling;
  - widened-labels: the widened graph's first path;
  - no-flag-nonregular-and: legal, judged on the stretch;
  - the mixed `|` (r117 item 2 (c)): per branch;
  - an `&` inside regex text (r117 item 2 (a)): not built. In the form it would be a product region spliced at
    its place, the same machinery as a hole;
  - the `!^` operator (r117 item 2 (b)): not built; its meaning was not available to the spike.
- **Proposed edits to docs/design/ (for the fold lane; not made):**
  - cond_family.md C3 could cite this spike as RUN evidence for rows 1-3: one product carries `&`, `~`, contained
    and extending lookaheads, lookbehinds and operand anchors.
  - core/holes/resolve's line-4 reading ("regular" = has an automaton) could note that the form refuses by
    syntax (any backreference).
  - core/filters/and's symmetry sentence needs the product-edge-mark ruling.
- **Not built:**
  - B's labels (tagged DFA);
  - label tests inside the product (they run as a box; C3 row 1 says they are a checker started at the group's
    open);
  - nested lookarounds in bodies;
  - range-set alphabets;
  - minimization before printing.

## EVIDENCE AND COMMANDS

- `docs/dev/lanes/predgraph1_evidence/pgraph.py`: the prototype and its tests (see that directory's CLAUDE.md).
- `docs/dev/lanes/predgraph1_evidence/pgraph_tests.out`: the committed output of the full run, ending
  `RESULT: PASS`.
- `docs/dev/lanes/predgraph1_evidence/pgraph_tests_markeither.out`: the same tests (no sabotage) under rule (b),
  `PGRAPH_MARK=either ... pgraph.py nosab`, ending `RESULT: PASS`.
- Run, from the worktree root:
  `timeout 2400 python3 -I docs/dev/lanes/predgraph1_evidence/pgraph.py all`. It takes about 35 s, mostly the 14
  sabotage subprocesses. `quick` runs the tests without limits and sabotage.
- One plant: `PGRAPH_SABOTAGE=<name> python3 -I .../pgraph.py quick` (names: `SABOTAGES` in the file).
- Oracles: libpcre2 10.46 at `/usr/lib/x86_64-linux-gnu/libpcre2-8.so.0` (override with `ANDSPIKE_PCRE2`), via
  `studies/andspike/p2cb.py` and `spanoracle.py`, imported read-only; python3 `re`.
- PCRE2 source was not read (D181).
