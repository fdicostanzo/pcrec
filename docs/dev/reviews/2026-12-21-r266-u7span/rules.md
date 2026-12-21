# CRITIC rules: u7span (r266)

## Findings

All commands below: `cd` to `R/rules` in a subshell and run `python3 -B`. `my.py` = my own definition arm, resolver, machine and
libpcre2 callout arm, written from span_row.md's text before spanmodel.py was opened. `fuzz.py FAMILY SEED SECS`.

### RULES-1  The model's definition arm and its machine share one wrong loop rule, so "0 differences" missed a wrong answer in SEARCHED
CONFIRMED.  Severity: design (evidence; an answer bug if the build's expectations come from the model).  Effort: S.  Blast radius: spanmodel.py's `ends` and `build`/`close`, the two evidence claims, any D27 or U7c expectation taken from DEF.
Where: span_row.md "The model" table, "Standing questions" 2; spanmodel.py `ends` ("an empty optional pass leaves the loop", applied at every `n >= mn`) and node `X` in `build` / `close`.
Evidence: `R/kit/try.py ab "AND(R(alt(R(('c','a')),('c','b')),0,2),OUT(('e',)))" ba`, that is `${(?:a*|b){0,2} & ~//}` on `ba`:
DEF (0,2), MACH (0,2), libpcre2 **(0,1)**. PCRE leaves a loop on an empty pass only for an UNBOUNDED loop; in a counted one an empty first copy goes on to the second copy. Without `&` the same pattern differs only in the find-all retry; `&` rejecting the empty stretch brings it into SEARCHED.
My own first version made the same mistake, and libpcre2 found it in random programs. With the rule corrected (empty pass leaves only when the maximum is unbounded) my three arms agree everywhere, 27,104 loop programs included (`emp.py`).
pcrec itself is right today: 9 shapes such as `(?:a*|b){0,2}(?<=[ab])`, both engines, 31 subjects each, 0 differences from libpcre2 (`base.py`). So the span rows stand; the model is wrong.
Fix: correct both places in spanmodel.py; add nullable bodies under `{0,2}`, `{1,2}`, `{2,3}` to `ctx`; say in Standing question 2 that DEF and MACH share the loop rule and only libpcre2 is independent of it.

### RULES-2  An `&` inside an operand is outside the model, which then answers wrongly with all three arms agreeing
CONFIRMED.  Severity: design (evidence).  Effort: S/M.  Blast radius: the model; U7c's oracle families; the text on operands.
Where: "The model" ("chains, nested"), "The mechanism" (Tree, NFA); spanmodel.py `prep` (operands get `resolve(c)`, never `prep(c)`), `txt` for `and`, `re.fullmatch(txt(c))` in `ends`, `P2`'s operand compile.
Evidence: `R/kit/try.py ab "AND(R(('c','ab'),1), IN(AND(R(('c','a'),1), OUT(('c','a')))))" aa`, that is `[ab]+ & (a+ & ~a)` on `aa`: DEF, MACH and P2 all print (False, None, []). The answer is (0,2): the operand's `&` is printed as the literal text `${...}` and compiled as a regex, in the P2 arm too. With an anchor in that inner `&` the model raises `ValueError: ^`. No committed family has the shape, and the design's gap list does not mention it. "Nested" there means nested on the HOST side.
The rows do carry it: my checker is the same machine run as a set, spans inside it, and agrees with the definition and libpcre2 in every family (operands hold an `&` on purpose in at least 20% of the operands drawn in the later runs).
Fix: model it (operand judged recursively) and add it to `ctx`; state in "The mechanism" that an operand's body may hold span pairs, so its checker is itself a product, or refuse it by name in the first build.

### RULES-3  A lookaround or `\b` in the HOST has no rule here, and the client document makes one at the edge a compile error
CONFIRMED (gap in the text).  Severity: answer/design.  Effort: S.  Blast radius: the refusal list, U7b's refusal tests, the first writer's spec.
Where: "Lookarounds and `\b` inside an operand"; the intro defines an operand as "anything to its right", so hosts are not covered.
Evidence: core.md:3449 gives `/ab\b/ & /a.*/` as a definition that "cannot be formed"; core.md:267 says "an `&` operand (either side)" sees the stretch's own text; core/filters/kinds: "an `&` chain can match when every operand can filter", and an rx with an outward-looking edge assertion "can match and not filter". The design refuses this only on the right, so `/ab\b/ & /a.*/` would be accepted, with the host reading the real text.
If accepted, that reading is consistent: family `host` (`^ $ \Z \b \B` and lookarounds beside the `&`, `\b`, `\B` and lookarounds inside hosts) shows 0 differences under the corrected loop rule. So it is a contract choice, not a mechanism problem.
Fix: one line in "Lookarounds and `\b`": the host too is refused in the first build (matches core.md, can be relaxed later), or it reads the real text and `filter-reads-outside` says so.

### RULES-4  `\G` is an ordinary piece that reads outside the stretch, and nothing refuses it
CONFIRMED for the text and the code's kinds; the resulting message is SUSPECTED (nothing is built).  Severity: answer/design.  Effort: S.  Blast radius: the anchor rule, the `~B` conditions, one refusal test.
Where: "Anchors in an operand or a host" (list `^ \A $ \z \Z`), "Complement" (conditions), "the checker builder never meets an anchor".
Evidence: `\Ga` and `a\Gb` compile today as `RX_ENGINE "dfa"` (`R/kit/pc.sh`), so "needs the VM" does not catch them. `\G` is not in the resolver's list, nor among the refused pieces. It meets every `~B` condition as written (regular, nothing erased, complete, fits). It would reach `checker_build`, where `checker_kind_ok` (src/opt/dfamemo.c) returns false for `N_GSTART` and the message is "internal error: a checker body outside the product's admission".
So the conditions for `~B` are not sufficient as stated: they never say that B reads nothing outside the stretch.
Other candidates checked: `\K` is VM-only and falls to the VM refusal; `\R` and `\X` are not implemented (module misc), but `\R` holds a cut and `\X` looks ahead, so both need a decision when they land.
Fix: add the condition "B reads only the stretch" to the list for `&` and `& ~`; refuse `\G` in host and operand by name.

### RULES-5  `$` as the exact end contradicts U7c's oracle as soon as subjects hold a newline, and `\Z` contradicts it under every option
CONFIRMED.  Severity: answer (test design now, contract at the first writer).  Effort: S.  Blast radius: U7c's oracle, the resolver's "no path" row.
Where: "Anchors ..." ("no path: it can never hold"; "it reads `$` as the exact end"), U7c's gate ("plus newline ... subjects").
Evidence: `nl.py`, libpcre2, whole match on `a\n`: `a$\n` holds by default and fails with DOLLAR_ENDONLY; `a\Z\n` holds with BOTH. The rule turns both into never. So under the exact reading `X & /a$\n/` never holds and `X & ~/a$\n/` always does, and the plain callout oracle disagrees with each. The same edge matters for PCRE's reading: a `$` followed by exactly one newline is not on "no path"; it holds on some.
The text raises only `$`, only for a first writer that is a pattern syntax. The gate meets it in U7c, and `\Z` is not mentioned.
Fix: say in U7c that the oracle's operands are compiled with `\z` written for `$` and `\Z`; extend the first-writer sentence to `\Z`; say that PCRE's reading changes the "no path" row, not only the spec.

### RULES-6  Host-only is not a superset when the `&` sits under a negative lookaround
CONFIRMED as a rule; no reachable build today.  Severity: doc (answer if relied on).  Effort: S.  Blast radius: one sentence in "Facts about an `A_BOOL`".
Evidence: `(?!${[ab] & /b/})[ab]` on `a`: definition and libpcre2 (0,1); host-only `(?![ab])[ab]` finds nothing (`nl.py`). Outside a negation the claim held: `facts.py`, 12,713 random programs, 405,738 start positions, both polarities, chains and nesting, 0 violations. An ERASE build that drops the whole lookaround is still a superset; one that lowers the lookaround as a product and the span as host-only is not.
Fix: "a superset for both polarities, except inside a negated lookaround body, where the span must be exact or the lookaround erased whole".

### RULES-7  Anchors "on some paths" need no PEEK member: they are span members under the same rows
CONFIRMED in my model.  Severity: design (an unlock, not a defect).  Effort: S/M.  Blast radius: the resolver, one refusal class (1,176 of 5,120 `anch` programs), the later PEEK unit.
Where: "Anchors in an operand or a host", "Not scheduled".
Evidence: `my2.py` has no resolver. `^` is a member added at START, dropped by the first letter consumed, and tested where `^` stands. `$` is a member added where `$` stands, killing the thread on the next letter consumed, dropped at TEST. Reverse builds swap the two. An operand is wrapped in its own pair, so its checker stays an ordinary DFA with no view. `fuzz2.py anch 31 50` and `deep 31 50`: 17,504 programs, of which 2,458 are the refused "some paths" kind; 2,449,366 answers, 0 differences from the definition. (libpcre2 cannot judge these hosts: it has no "end of the host" assertion.)
What I did not measure: state counts, and how this fits `clo_walk`.
Fix: name this as the shape of the later unit in place of PEEK, or take it in U7c and drop the resolver, if the census shows wanted programs of this kind.

### RULES-8  Small differences between the text and the model's code
CONFIRMED.  Severity: doc.  Effort: S.  Blast radius: wording and model only.
- "TEST, member absent, `&`: cannot occur": the model passes silently (`if c in have`), so it could not show a violation. Mine asserts it, and asserts that START never finds its own member pending: neither fired.
- The model gives every COPY of a bounded repeat its own checker entry (`m.chk.append` per build), while the design keys an entry by body, so copies share one. The model does not test sharing. Mine shares: held.
- The model's START replaces an existing member of the same checker; the text has no such rule, and none is needed.
- The anchor walk is one pass. `/(?:a^|)^b/` is refused although its first `^` becomes never, which puts the second on every path. Safe, but the text should say one pass.
- "First and last sets ... an `&` operand's may be added": as sets of possible letters that means intersect, not union.

## PROBED-AND-HELD

Method: random programs, 7 to 10 random subjects of length 0 to 6 each, compared in WHOLE, SEARCHED from every start offset, match-here at every offset, not-empty retry at every offset, and FIND-ALL; reverse start-finding runs inside each search. "Answers" counts one per mode and offset.
Corrected loop rule (seeds 21 and 41 to 46), definition = machine = libpcre2 callout, **0 differences**:
| family | what it adds | programs | answers |
|---|---|---|---|
| ascii | side pieces `^ $ \A \Z \z \b \B`, lookahead, lookbehind around the `&`; loops with 9 count shapes, greedy and lazy | 20,108 | 2,813,941 |
| utf | same over `a b \n é` | 14,528 | 2,030,107 |
| host | `\b`, `\B`, `^`, `$`, lookarounds inside the host | 13,893 | 1,944,702 |
| anch | scoped anchors in hosts and operands, newline letters, loops, alternations, inner `&` | 6,488 (1,343 more refused) | 909,738 |
| deep | `&` in `&` in loops, chains of `&` and `& ~` | 5,070 (388 more refused) | 708,980 |
Earlier runs with the uncorrected rule (over 100,000 programs) differed from libpcre2 only in the counted-loop case of RULES-1.
- START, KEEP, DEAD, TEST and ACCEPT rows, both polarities: held, second iteration and counts of 2 or more included (`{2}`, `{2,}`, `{2,3}`, `{3,}`).
- The resolver's three outcomes: "every path" and "no path" were never wrong, under nested loops and inner `&`.
- Sensitivity of the pool: accept resolving early 475 wrong in 1,926 programs; member kept after TEST 503; closure ignoring members 17; TEST ignored 3,043; anchors resolved as if a loop ran once 8 in 2,219. A sixth change (an empty pass looping back) gave 0 and is equivalent in my closure, so it proves nothing.
- Width (host range cut by each `&` operand, `~` ignored, empty = never) and required letters with `&` operands' added: 0 violations in 405,738 starts. "Nullable = host alone": the readers I found (the start gate, prefilter declines, find-all's retry) all fail to the slow side.
- `~B` conditions: "exact" is necessary (a superset breaks both polarities), "no bound" is right, and U2's `checker_build` already builds with pruning off, so priority cannot truncate B's language.
- A cut beside the `&`: `(?>a+)` before `a* & a` on `aa` gives no match, without the cut (0,2). Today's discharge keeps the cut in `(?>a+)a*`, so I found no wrong discharge beyond the rule the design already states.
Limits: longest match 6 letters; my generator and all three arms are mine, and only libpcre2 is independent of my reading. A dozen programs timed out and were skipped. One reading of the clock: for a few minutes three of my processes ran at once, over the limit of two. I read no denylisted file.

## End

CRITIC COMPLETE
