# CRITIC census: u7span (r266)

## Findings

### CENSUS-1  The quarter limb cannot fire if labels stay in the denominator, and is decided by a counting choice if they do not
CONFIRMED.  Severity: design.  Effort: S.  Blast radius: the census's stop rule, hence the go.
Where: span_row.md "The fail-fast census", Population and Stop rule.
Evidence: `census/extract.py`, `classify.py`, `trial.py` (output `trial.out`; hand verdicts are in trial.py). Population tried: every worked line WITH ANSWERS whose program has a language-level `&` or `~`; a program is a distinct (text, definitions) pair. core.md: 340 lines, 318 programs.

| core.md, 318 programs | count |
|---|---|
| label or capture (a test on a label, group question, count, capture) | 298 (94%) |
| label-free, resolves | 12 |
| label-free, needs the `&` result widened by case (CENSUS-2) | 7 |
| label-free, no host node (line 2069, `$0` prefix test in a loop) | 1 |

"More than a quarter of core.md's `&` / `~` programs are refused for reasons other than captures or labels" does not say whether label programs are in the "quarter of". If they are, the numerator is at most 20/318 = 6%: no outcome can fire the rule. If they are not, the same data gives different verdicts by three more unstated choices:

| label-free programs counted | refused | verdict |
|---|---|---|
| worked lines only, refusals on the design's own list | 0 / 20 | go |
| worked lines only, CENSUS-2's 7 and line 2069 counted as refused | 8 / 20 = 40% | stop |
| plus the 13 concrete programs in prose and tables (`prose_core.txt`: 2 with `::`, 2 `\b`, 2 backreference, 1 host lookaround refused) | 7 / 33 = 21% | go |
| the same, with CENSUS-2's 7 and line 2069 | 15 / 33 = 45% | stop |

core.md also has 143 worked compile-error lines with `&` / `~`; whether a refused example counts is unstated too.
Fix: freeze, before the run: denominator = label-free programs; unit = distinct (text, definitions) pair; which of worked lines, tables, prose and compile-error lines count; who counts; list published.

### CENSUS-2  A class of core.md programs is neither refused nor handled: an `&` under an explicit `(?i)`
CONFIRMED (that the design is silent); SUSPECTED (that the span row cannot host them all).  Severity: answer.  Effort: S to say, M to build.  Blast radius: 7 of core.md's 20 label-free worked programs, 2 of library.md's 4.
Where: span_row.md "Engines and refusals" and the census's reason list; core.md 2548-2571 (core/holes/resolve), 2787-2814; library.md 427-428.
Evidence: the ruled meaning is "a text holds iff some re-casing of it is a member of the resolved result". `/(?i)${/[abAB]{2}/ & ~/ab/}/` HOLDS on `ab` (core.md 2567); START/TEST over the text as read rejects `ab`. Folding each side instead is wrong too: `/(?i)${/[a-z]x/ & /[A-Z]x/}/` must match nothing (2809), and its two sides folded separately both hold on `ax`. By grep, span_row.md never mentions case. Some of the 7 come out right without widening (2568, 2570); I did not prove which need it beyond 2567 and 2809.
What would confirm the suspected half: a front-end rule that rewrites every such program into host and operand bodies with the same answers.
Fix: add "the result of `&` or `~` under an explicit `i`" to the refusals and to the census's reasons, or state who resolves it before the tree is built.

### CENSUS-3  The rule has no floor: "almost everything needs labels" reads as a go
CONFIRMED.  Severity: design.  Effort: S.  Blast radius: the question D191 addendum 1 asks.
Where: Stop rule. D191 item 5 (addendum 1): the census asks whether the change is "going to be worth it in any direction"; none means stop.
Evidence: the exclusion is reasonable as a statement about U7's scope, but 94% of the client's programs fall under it and the rule reports nothing about them. Constructed outcomes:

| outcome | what the rule says |
|---|---|
| the design's own expectation (few refused, small machines) | go, with 12 programs that resolve |
| 5 of 20 refused | go (not "more than") |
| 6 of 20 refused | stop; one program is 5 points |
| every program refused for a capture or label | go, or 0/0: no verdict |
| near-copies: `[a-z]+ & b.*` is on 4 worked lines (2808, 2810-2812) | 3 distinct programs of 20 |
| a program with a label AND a lookaround (1879) | no precedence given |
| library.md's programs, or a stack of 2, 4, 5 or 6 over budget | measured, no verdict attached |

Of core.md's label programs, 181 are one plain read tested against a constant set (a regex count, not hand-checked), the shape "What the neighbours reuse" says is this row with the host at the label. That is where the value would be, and the census does not count it.
Fix: add a floor (at least N distinct label-free programs resolve, N chosen now) and a reported count of single-label tests the START/TEST pair could host; name the verdict for an empty denominator.

### CENSUS-4  "Ordinary value and word filters are tiny" fails at a stack of 3
CONFIRMED in the model, not in pcrec (no `&` exists there).  Severity: size.  Effort: S (text), and it is evidence for the owner's `span-size-limit`.  Blast radius: Size points 1 and 2; the stop rule's second limb.
Where: span_row.md "Size" points 1 and 2. No row of its table stacks more than two operands except the `/a+/` divisibility counts.
Evidence: `census/cells.py` runs the design's own model with the real 256-byte partition; cells = (search + reverse + checker states) x classes. `stacks.out`, `big.out`. Budget 16,384:

| host and stacked filters (SEARCHED) | search states | cells | whole-match machine, cells |
|---|---|---|---|
| `\d+`: 1..999, not 7.., even | 30 | 280 | 100 |
| `\w+`: starts `a`, not ending `ing`, not containing `foo` | 11 | 368 | 168 |
| `[!-~]+`: length 8..20, a digit, an upper | 566 | 2,784 | 420 |
| the same plus a lower | 9,064 | **46,370** | 915 |
| `.+`: contains `error`, contains `timeout`, not `debug` | 192 | 3,564 | 1,020 |
| the same plus starts `2026`, ends `ms` | 875 | **16,464** | 1,792 |
| `.+`: length <= 20, contains `error`, not `debug` | 1,425 | 16,299 (85 under) | 3,177 |
| the same with length <= 40 | 8,375 | **82,809** | 6,957 |
| the same with length <= 80 | 40,275 | **377,829** | 14,517 |

Growth has two sources. (1) The whole-match machine multiplies: a length bound times each "contains" flag (81 -> 471 -> 1,520 states). (2) The search machine also carries a thread per live start, each with its own checker states: 1,520 becomes 40,275. Much of (2) is construction only: 1,425 built is 195 minimized. The last row also passes the 32,000-state cap, so raising the cells limit would not help it.
predblow1_report.md already ranks this: trouble form 3, "k-fold `&` of contains filters ... 2^k". The Size section cites that report and says multiplication is "absent from the ordinary ones here".
Fix: replace point 1 with a table like this one; say the search machine, not the operands, is what grows; carry it into `span-size-limit`.

### CENSUS-5  The second limb is not decidable: "ordinary", the mode, and how a numeral set is written are all open
CONFIRMED.  Severity: design.  Effort: S.  Blast radius: the stop rule's second limb.
Where: Stop rule, "any ordinary value-filter stack of 3 passes the budget"; Population, "library.md's value filters".
Evidence:
- "Value filter" is not a term of library.md. If a length bound is one, the limb fires (CENSUS-4, length <= 40 or 80). But library.md defines `length` through a label count (line 439), so by the design's exclusion it is refused as a label, and then the limb may not fire.
- Every stack above fits as a whole-match machine and several do not as a search. The mode is unstated.
- The same set can be cheap or over budget by its spelling. pcrec, run on `(?=(?:SET);)\d+;` with the build trace: 1..2099 written as numerals is refused at 16,392 cells (reverse checker 1,113 states interned, 9 minimized); 0..2099 written as `\d|[1-9]\d{1,2}|1\d\d\d|20\d\d` takes 426. That is one filter, not three. The lookaround adds priming, so this is not `&`'s exact number.
- "Passes the budget" can be read as fits.
Fix: freeze the family as a list of concrete programs (host, operands, bounds, spelling), the mode (SEARCHED), and "exceeds".

### CENSUS-6  16,384 cells makes `&` refuse machines pcrec ships today, and the Size table does not measure that unit
CONFIRMED.  Severity: size.  Effort: S.  Blast radius: `span-size-limit`; the Size table.
Where: Size, first paragraph and point 3.
Evidence: plain `a.{13}` compiles to a DFA in pcrec at 24,624 cells and `a.{14}` at 49,203; `a.{15}` overflows. `/.*/ & /a.{12}/` is 12,417 cells in the model and `{13}` is 24,714, so under the leaning `&` refuses two sizes that the plain pattern builds. Point 3's "under `&` the same shape is refused" hides this: the comparison it makes is with the 32,000-state cap, not the cells budget. Also, the table lists search-machine states only, while the budget sums every mandatory machine and checker times its classes, before minimization (dfa.c `look_cells_charge`).
Fix: give the table a cells column, and state the `{13}`/`{14}` gap in the owner's question. My reading: it argues against "keep the one number", whose ground was a fallback `&` does not have.

### CENSUS-7  The size half needs a model change the design does not mention
CONFIRMED.  Severity: doc.  Effort: S.  Blast radius: the census's "about an hour".
Where: "built cells against 16,384 with pcrec's own byte classes"; count_span.py, spanmodel.py `explore(cap=4000)`.
Evidence: pcrec has no machine for `&`, so it can report neither states nor classes for one. The committed model uses a few letters and stops at 4,000 states; at 3 classes that is 12,000 cells, under the budget, so "past 4000" cannot answer the question. It is fixable without touching pcrec: `cells.py` (about 100 lines) adds a regex parser and the real byte partition.
Calibration against pcrec's trace: `a.{8}` 257/10 states, 3 classes, 801 cells in both; `(?:a|b)*a(?:a|b){6}` 192/8, 600 in both. For the pair with one and two bounded operands before a `;`, pcrec's lookaround search machine has 27 and 59 states, the model's span machine 26 and 58.
What the lookaround proxy does not show: priming and a two-phase reverse add states `&` would not have, and the bound it needs can explode by itself (`(?=[a-z]{0,12}ab[a-z]{0,12};)[a-z]+;` is refused, while unbounded "contains ab" is 85 cells in the model).
Fix: say the census runs on the model with real classes and no 4,000 cap, and name the calibration patterns.

### CENSUS-8  "Stop before U7b" lets U7a land first, against D191 addendum 2
CONFIRMED.  Severity: doc.  Effort: S.  Blast radius: one line.
Where: Stop rule, "stop and reassess before U7b"; decisions.md D191 item 6: census, then the remodel commits, then the feature; "a unit stopped at its census lands none".
Evidence: U7a is the refactor unit. The section's title says the census is before the go, but the stop point named is after U7a.
Fix: "before U7a".


## PROBED-AND-HELD

- Size table: every state count matches out/runs.txt. `0..221` and `[a-z]+ & b.* & ~.*ab` keep 6 and 4 search states with real byte classes, so "a small alphabet" did not distort those two.
- Point 3's pcrec claim: `a.{16}` prints "dfa overflowed: >32000 states" and RX_ENGINE "vm".
- The model as a size instrument: 2 plain patterns equal pcrec's interned states, classes and cells exactly; 2 lookaround pairs within 1 search state.
- "No pcrec change" is true for the census (with CENSUS-7's model change).
- Numeric and word stacks of 3 are small: 6 of the 6 I tried are at most 2,048 cells.
- Counts: 387 worked lines, 363 distinct programs (core 318, library 45), 13 filter families at each depth (3 to 6 operands), 6 larger stacks, 3 `a.{n}` runs. The seed-266 sample of 40 programs is 40 of 40 label programs.
- Prediction of the trial: limb 1 does not fire on the design's own refusal list (0 of 20, or 0 of 318); limb 2 fires in SEARCHED mode if a length bound counts as an ordinary filter and is 30 or more (20 gives 16,299 cells, 30 gives 42,804, beside two contains filters), and otherwise did not fire on the stacks I tried.
- Limits: label rows were tagged by a regex, the other 60 lines by hand and by one reader; no `&` cell count comes from pcrec. My cells use minimized checker states, where the budget counts them before minimization, and one joint class count for every machine, so a figure near 16,384 is not a verdict.

## End

CRITIC COMPLETE
