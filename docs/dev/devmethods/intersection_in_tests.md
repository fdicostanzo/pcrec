# Using `A&B` and `A&~B` in our own tests and analysis

Written 2026-12-31 (lane interuse) at the owner's request. A recommendation, not a rule. Each section can be named in a lane
brief; "For a brief" is text to paste. Everything shown was run on that day's main; scripts and counts: `docs/dev/lanes/interuse_evidence/`.

## In half a page

`A&B` matches the texts that both `A` and `B` match; `A&~B` those that `A` matches and `B` does not (module `bool-ops`,
`docs/spec/pattern_language.md` §7.13). When such a pattern can match nothing, the compiler says so without being given any text:
the fact `never_matches` reads `empty-machine`. That turns "is every match of A also a match of B?" into one compile of about
2 ms whose yes holds for ALL texts, of every length. We normally answer such questions by trying texts.

The three commands (`pcrec` = `build/pcrec`; add `--no-captures` when `A` has groups):

    pcrec --features all,bool-ops --emit-facts --pattern '^(?:(?:A)&~(?:B))' | grep never_matches    # empty-machine: proved
    python3 -I docs/dev/lanes/interuse_evidence/ask.py '(?:A)&~(?:B)'       # the same as one word: empty, some or refused
    python3 -I docs/dev/lanes/interuse_evidence/ask.py -w '(?:A)&~(?:B)'    # and a shortest text that shows the difference

Reach for it when you
- state something about every match of a pattern (a length, a byte that must be there, a place): section 1;
- write one pattern in two ways and need them equal: section 2;
- need a text that tells a right compiler from a wrong one: section 3;
- need a test text WITHOUT something, or groups of texts that do not overlap: section 4.

Do not reach for it to learn WHICH match a search reports, or anything about lookarounds, `\b`, backreferences or calls. And
do not let it be the only judge of the DFA builder, which is what gives the answer. "What it cannot do" is part of every use.

What the trial found: 11,587 stated facts over 2,462 corpus patterns proved, none wrong. Two bugs planted in the facts, both
missed by the three suites that check facts today, were both caught. The ordinary corpus caught them too, one of them by a
single text among 4,080.

## Rules for writing the question

| rule | why, with the case that taught it |
|---|---|
| Put `(?:…)` around each side | `&` binds tighter than `\|`: `a\|b^c&~a` is `a\|(b^c&~a)` and matches `a` |
| Write `(?s:.*)`, not `.*`, for "any text" | `.` stops at a newline: `(?s:.)&~.` finds `\n` |
| Under `-i` write a claim as `(?s-i:…)` | the option reaches filters too, so `~.*k.*` would accept `K` as well; the claim gets weaker without a word |
| Put `^(?:…)` around the whole question | same answer, but the machine need not start again at every position. A claim about a 32-letter word went from "more than 32000 DFA states" to an answer. `\A` does the same but needs module `assertions` |
| "b comes at most K in" is `[^b]{0,K}b(?s:.*)`, not `(?s:.{0,K}b.*)` | the same set, with a far smaller machine. With the row above: 161 refusals became 2 |
| `A` against several parts is one question a part | `~(B&C)` is refused ("'&' inside a filter"). Ask `A&~B`, then `A&~C` |
| Ask first whether `A` alone matches anything | an `A` that never matches satisfies every claim. 46 corpus patterns are like that |
| Read a refusal as "not answered", never as a yes or no | more than half of the corpus is refused (section 1) |
| Add a claim you know is false | it must read `no`; if it does not, the question is written wrongly |

The answer has two sides. `empty-machine` is a proof. `no` means "not shown empty" (`docs/spec/facts_listing.md` §4.1.2¶12), so back a
`no` with a text: `ask.py -w` finds one, and python's `re.fullmatch` can judge it on its own. All 156 such texts tried held.

## 1. Checking the facts we state about a pattern

`--emit-facts` states what every match must have; searches skip text on the strength of it, so a wrong fact loses matches.
Each statement is a claim about all texts, and most can be written as a filter:

| fact | for `\d{4}-\d\d` it says | the question |
|---|---|---|
| `req_set` | byte 45, `-` | `\d{4}-\d\d&~(?s:.*-.*)` |
| `req_set_maxoff` | `45:4` | `\d{4}-\d\d&~(?s:[^-]{0,4}-.*)` |
| `req_whole_run` | four digits, `-`, two digits | `\d{4}-\d\d&~(?s:.*[0-9]{4}-[0-9]{2}.*)` |
| `width` | `[7,7]` | `\d{4}-\d\d&~(?s:.{7,7})` |
| `start_set` | a digit | `\d{4}-\d\d&~(?:[0-9](?s:.*)\|)` |
| `group_offsets` | (section 5) | the group between two marks |

    $ ask.py '\d{4}-\d\d&~(?s:.*-.*)'         empty        every match holds a "-"
    $ ask.py '\d{4}-\d\d&(?s:.{0,6})'         empty        no match is shorter than 7
    $ ask.py -w 'foo+&~(?s:.*a.*)'            some  shortest: 'foo'        a false claim, and the text that shows it

**Over the corpus** (`sweep.py`; 8,698 patterns with their options, 31,773 questions, 77 s, two at a time):

| | needed byte | its distance | needed run | length | first bytes | group places |
|---|---|---|---|---|---|---|
| proved | 3,625 | 2,696 | 882 | 2,009 | 1,951 | 424 |
| WRONG | 0 | 0 | 0 | 0 | 0 | 0 |
| too large | 0 | 2 | 0 | 2 | 0 | 0 |
| cannot be said | 318 | 594 | 176 | 919 | 981 | 204 |

"Cannot be said" is mostly UTF-8: the facts count bytes, a filter counts characters. Beside each proved claim the sweep asked a false
twin (another byte, one length less): 11,527 of 11,587 read `no`, 57 were true as well, 3 were too large.
Patterns not asked: 2,931 hold a lookaround or `\b`, 822 something else only the VM runs, 444 a call, 335 a multiline anchor,
`\G` or an anchor on some paths only, 606 are refused anyway, 46 never match, 168 other (30 of them size).

**What it catches.** A compiler with a planted bug states the facts, the clean one proves them.

| planted bug | fact suites today | the sweep |
|---|---|---|
| S4822, S807, S4547, S4546 (rows of our own matrix) | each names a suite that detects it | caught: 172, 84, 19, 103 claims on one pattern in four |
| new: distance one short for `{m,6}` and `{m,7}` | `run_facts_checks`, `run_prechecks`, `run_startset_checks`: green | 4 patterns, `a{3,6}b` by `aaaaaab` |
| new: shortest length one too large when it is 9 | the same three: green | 13 patterns, `true=true\|false=false` by `true=true` |

Both new bugs make wrong matchers: the first reports 1-7 for `a{3,6}b` on `aaaaaab`, not 0-7. Eleven corpus files that hold most of these patterns show the
first by 1 failing case of 4,080 and the second by 17. The sweep names the fact and does not depend on a lucky text.

**What it cannot show.** A fact that is true but weaker than it could be. A bug in the parser: both sides are read by it. The length and
the `never_matches` facts are read off the NFA the proof starts from too, so an NFA bug can hide there; the needed bytes, first bytes and
group places come from the syntax tree and are judged by another road. Facts about bytes under UTF-8, or about lookarounds.

**For a brief.** "Your change touches a fact in `src/facts/`. Before delivery run `sweep.py` (docs/dev/lanes/interuse_evidence/) with
PCREC set to main's compiler and PCREC_FACTS to yours: about 80 s, and every line `WRONG` is a finding. `confirm.py` gives the text and has python
judge it. It skips lookarounds, `\b` and most of UTF-8: those still need libpcre2 rows."

## 2. Checking that two spellings are the same

Two patterns match the same set of texts when `A&~B` and `B&~A` are both empty.

    $ ask.py '(?:(?i:k))&~(?:[kK])'  ;  ask.py '(?:[kK])&~(?:(?i:k))'                empty, empty
    $ ask.py -w '(?:(?:ab|a)(?:c|bcd))&~(?:a(?:bc|bcd))'                               some  shortest: 'ac'

Tried (`pairs.py`, 4 s): the texts of `pcrec --list-definitions` against the escapes they define: 27 of 27 that can be asked are
equal, 8 hold lookarounds or unbuilt escapes. The patterns with counts in `tests/{possessify,counterk,altcls}/patterns.txt`
against the same pattern with the counts written out: 144 of 145 equal, one refused. With one copy left out, 139 of 144 differ and the other
5 are truly equal (`a{0,}c`). Python alone agreed with all 144 on every text of up to 7 letters.

**Equal sets are not equal matches.** `a|ab` and `ab|a` are equal here, yet on `ab` one reports 0-1 and the other 0-2. The design notes said
so when the comparison was first planned (D196 addendum 2; `docs/design/checkers/checkers.md` §7.4; plan row [EQUIV-REPORTED]).
There is a way round for many patterns. Ask whether a match can go on into a longer match:

    $ ask.py '(?:"[^"]*")&(?:"[^"]*")(?s:.+)'          empty      one end at each start
    $ ask.py -w '(?:cat|cats)&(?:cat|cats)(?s:.+)'     some  shortest: 'cats'

Where that is empty, each start has at most one end, nothing is left to prefer, and equal sets DO mean equal reported matches. It holds for
2,153 of the 2,958 corpus patterns that could be asked. (Groups can still differ.)

**What it cannot show: our own rewrites, directly.** Both sides pass through the same compiler, so a wrong merge of alternatives is made on
both sides and compares equal. The rewritten pattern has to be written down as text by something else: a design's model, a
hand derivation, a script. Suites that compile one pattern with a pass on and off (`run_altdiff.sh`, `run_possdiff.sh`) stay.

**For a brief.** "Each rewrite rule in the design comes with example pairs, before and after, as pattern text. Prove each pair both ways with
`ask.py`, and say whether each start has one end (section 2); where it has not, compare reported matches against
libpcre2. Add one wrong version of each rule and give the shortest text that shows it. This judges the rule, not the code that applies it."

## 3. Finding a text that tells two things apart

`ask.py -w` prints a shortest text of `A&~B`: 20 to 110 questions, 0.05 to 0.3 s. It needs nothing but the yes-or-no answer: it finds
the length by halving `&(?s:.{0,N})`, then each byte by halving the byte set.

    $ ask.py -w '(?:a|b)*a(?:a|b){3}&~(?:a|b)*a(?:a|b){2}a'      some  shortest: 'aaab'
    $ ask.py -w '(?s:.{12})&(?s:.*foo.*)&~(?s:.*foo\d.*)'        some  shortest: '000000000foo'

The second is a near miss made to order: twelve characters, holds `foo`, no digit after it. For a planted bug that can be written as a
pattern, the text is the witness. For many texts compile the same pattern as a matcher and run it over a file:

    $ pcrec -p rx --emit-main -o m.c --features all,bool-ops --pattern '^(?:(?s:.*)&(?s:.*foo.*)&~(?s:.*foo\d.*))$'
    foo1: nomatch     foo x: match 0 5     bar: nomatch     foo foo2: nomatch

**What it cannot show.** Only a text where one side matches and the other does not match AT ALL as a whole text; a bug that moves the reported end needs
the one-end question first. One shortest text is not a population. `-w` works in bytes, not UTF-8.

**For a brief.** "For each planted bug that changes which texts match, take the test text from `ask.py -w 'RIGHT&~WRONG'` (and the other way
round), and check it with python or libpcre2. If both ways are empty, the plant changes no match: say so, and look for its effect
elsewhere or drop it. Put the pattern and the text into the suite."

## 4. Choosing and splitting texts; saying what must not be there

Groups of texts can be shown not to overlap (`P&Q` empty) and to leave nothing out (`(?s:.*)&~P&~Q` empty). The split "holds `foo`",
"holds an `o` but no `foo`", "no `o`":

    $ ask.py '(?s:.*)&~(?s:.*foo.*)&~(?s:[^o]*)&~(?s:.*o.*)'     empty      nothing is left out
    $ ask.py '[ac]+&(?s:.*b.*)'                                   empty      texts made by [ac]+ hold no b

A negative reads as it is meant: `&~(?s:.*X.*)`, where plain regex needs `(?:(?!X).)*`. The catch: leave out `(?s:` and
`(?s:.*)&~.*x.*` matches all of `a`, newline, `x`.

**What it cannot show.** Whether the groups are the ones that matter, or how often each occurs.
**Cost.** "Ends with" and "the n-th from the end" double the machine with each character: `(?s:.*)&~(?s:.*a.{13})` takes 0.09 s, `{14}` is refused.

**For a brief.** "Describe each group of test texts by a pattern, prove that no two overlap and that together they are all the texts you mean,
and count the texts in each; a group with none is red. Write 'does not contain X' as `&~(?s:.*X.*)`."

## 5. The work in hand

**Groups at a fixed place: useful.** Put a mark before and after the group (two bytes the pattern cannot match, here 01 and 02) and ask for their
place. `x(\d\d)-\d+` says group 1 is at 1 to 3:

    $ ask.py '(?:x\x01\d\d\x02-\d+)&~(?s:.{1}\x01.{2}\x02.*)'          empty
    $ ask.py -w '(?:x?\x01\d\d\x02-\d+)&~(?s:.{1}\x01.{2}\x02.*)'      some  shortest: '\x0100\x02-0'

This speaks of every way to match, not only the reported one, so it proves the fact outright: 424 groups of the corpus. It does not work when a repeat stands
on the group (several pairs of marks) or an anchor stands inside it (the mark moves the edge); 9 such cases came out empty for
want of any text, which is why the sweep checks that the marked pattern still matches something.

**Moving groups: no.** Where a moving group ends is a matter of preference (`(a+)a*b`), which sets of texts do not hold. libpcre2 and the
capture tests stay the judges.

**Search tables: useful for the places they rest on.** "Place 4 is always `a`" for `x\d\d-[ab]` is `&~(?s:.{4}a.*)`, false by `x00-b`. The temporary
row `narrow-place` (`docs/spec/tuning.md` §2.63¶2a) asks whether a place admits at most two bytes; the same question decides it. The listing's `cover`
section gives only the size of each set (`[10],[10],45`), so today the set has to be worked out by hand.

**Finisher table, one writer for DFA code, size of the group step: nothing found.** The first asks which engine a pattern needs, the second
whether two emitted texts are the same, the third what gcc does with a function. None is a statement about sets of texts. What they can
use is section 6: patterns with `&` in their populations, since `&` has its own row in the finisher table.

**The predicate language: the best fit.** Its conditions are filters, and a definition can be checked against another way of saying it. "A month
is two digits, not 00, not 13 to 19, not 20 to 99":

    $ ask.py '\d\d&~00&~1[3-9]&~[2-9]\d&~(?:0[1-9]|1[0-2])'          empty
    $ ask.py -w '\d\d&~00&~1[4-9]&~[2-9]\d&~(?:0[1-9]|1[0-2])'       some  shortest: '13'

The other direction is one question a part. The same check on leap years shows that the usual pattern, "the last two
digits divide by 4", wrongly takes `0100`. It cannot check labels, comparisons between two parts of a text, or anything about search.

**For a brief.** "For each group your change calls fixed, prove its place with marks (section 5). For each range or date definition, write it a second way from
the words of the rule and prove both directions; give the shortest text for one deliberate mistake. Do not use this for moving groups,
labels or preference."

## 6. `&` patterns that belong in our test and timing sets

The owner, 2026-12-31: "I also want to make sure we include intersections et al in example patterns that we use to test optimizations or
other features." Today one corpus file holds `&` as an operator, and sweeps that pass `--features all` read `&` as a plain character:
**a population must name `all,bool-ops` for these rows.** These 23 compiled and ran; whole match and groups agree with libpcre2, which has each
filter judged by a callout (`mix.py`; texts, answers and sizes in `mix.tsv`). One filter written wrong in the reference turned its row red.

| what it mixes | pattern |
|---|---|
| list of exceptions, `\b` outside | `\b(?:[a-z_]\w*&~(?:if\|else\|for\|while\|return))\b` |
| three filters, `^` and `$` outside | `^(?:\S{8,64}&.*\d.*&.*[A-Z].*&.*[a-z].*)$` |
| line anchors outside | `(?m:^)(?:.*&.*ERROR.*&~.*(?:retry\|timeout).*)(?m:$)` |
| delimited, "does not contain" | `/\*(?:(?s:.*)&~(?s:.*\*/.*))\*/` |
| quoted text with a needed word | `"(?:[^"\n]*&.*token.*)"` |
| fixed groups inside, counts | `\b(?:(\d{4})-(\d\d)-(\d\d)&~0000.*&~.{5}00.*)\b` |
| fixed group before, lookahead after | `(GET\|PUT) (?:/\S*&~\S*\.(?:png\|css))(?= )` |
| lookbehind and lookahead around | `(?<!\d)(?:\d{1,3}&~0\d+&~(?:2[6-9]\d\|25[6-9]\|[3-9]\d\d))(?!\d)` |
| counted repeat of a chain | `(?:(?:[0-9a-f]{2}&~00):){5}[0-9a-f]{2}` |
| unlimited repeat of a chain | `(?:(?:\w+&~(?:password\|secret))=\w+;?)+` |
| `-i` | `\b(?:[a-z]+&~(?:select\|from\|where)&.*o.*)\b` |
| `(?i:…)` in one filter | `(?:[A-Za-z-]+&(?i:x-).*): \w+` |
| alternatives, each with a chain | `(?:\d+&~0.+)\|(?:0x[0-9a-f]+&.{3,10})` |
| the preferred alternative rejected | `(?:cat\|category\|cats\|dog)&~cat` |
| lazy left side | `<(?:.+?&.{3,})>` |
| length limit on a loose pattern | `(?<![\w.])(?:[\w.]+@[\w.]+&.{6,20})(?![\w.])` |
| needed byte known only to the filter | `(?:[a-z0-9]+:[a-z0-9:]+&.*z.*)#` |
| a literal after the chain | `(?:[a-z]+&~.*ing)\.` |
| a part that can be empty | `x(?:\d*&(?:\d\d)*)y` |
| `\G` | `\G(?:\d+&~13),?` |
| UTF-8, lookarounds | `(?<![а-я])(?:[а-я]+&~(?:и\|или))(?![а-я])` with `-e utf8` |
| UTF-8, `-i`, length in characters | `(?:[a-zé]{2,6}&.*é.*)` with `-e utf8 -i` |
| can never match | `(?:\d{4}&.{5})` |

What they do not cover: 19 take the plain two-pass search (`"unanchored"`), 3 the one-start search, 1 the empty matcher; none takes the window or landmark
search. A route test uses the `route` family of `tests/bool_ops/span_answers.py`. Size is a feature here too: the second row is 184,704 bytes of C, and
`\p{L}{2,6}&.*é.*` under `-e utf8 -i` is refused for size.

**For a brief.** "Your population holds patterns with `&` (section 6), compiled with `--features all,bool-ops`; count them, and red at 0. A pattern refused
because of its `&` is listed, not dropped. Expected answers come from libpcre2 with a callout for each filter (`tests/bool_ops/pages_gen.py`)."

## What it cannot do, in one place

- **Preference and groups.** It speaks of the set of texts. Which end is reported, and where a moving group stands, are outside it.
- **Judge itself.** The proof is made by pcrec's parser, NFA and DFA builder: a control that shares its source with what it controls
  (`docs/dev/learnings.md` §3). For work ON those parts use libpcre2, python `re`, or `tests/bool_ops/span_answers.py` (libpcre2 and a python
  definition that must agree: 1,065,233 cases, 0 wrong, in `bool7d_report.md`). That run is the reason to trust the answers for everything else.
- **What is refused inside `&`:** lookarounds, `\b`, backreferences, calls, `\K`, `\G`, `(?m)` anchors, most atomic groups and possessive
  repeats; a leading `(*UCP)` must stand before the whole question. Of 8,046 corpus patterns that compile and can match, 4,700 are refused.
- **Context.** An operand sees only its own stretch: `^` and `$` inside it are the ends of that stretch.
- **Bytes under UTF-8.** There a filter counts characters, and only valid text exists.
- **Size.** At most 32,000 states and no other engine to fall back on; filters multiply.

## Special needs: proposals, nothing built

| need | size | what would trigger it |
|---|---|---|
| **An exit status**, for instance `--must-match`: an error when the pattern is proved empty. The owner asked for it on 2026-11-09 (allow, warn, error; `docs/design/plan_row_bodies/NEVER-MATCH.md`) | small, one option | the first `make` target that asks these questions |
| **A comparison**: `--compare X Y`, ruled as an idea in D196 addendum 2, designed in checkers.md §7.4. Now it can be two compiles of `X&~Y` and `Y&~X` | small on top of the first | [IFACE-PUSH], or a second script that writes the pair by hand |
| **A shortest text** printed beside `no`. A walk over the finished machine; `ask.py -w` does it from outside | small to middle | witnesses asked for by the hundred, or under UTF-8 |
| **A corpus line** such as `same PATTERN` or `never` in `.rxt` | middle: format, harness, page | ten or more proved pairs that a suite should keep |
| **The sweep of section 1 as a suite** | small: `sweep.py` exists; needs pinned counts and a plant | the next change to `src/facts/`; recommended |
| **The rewritten pattern as text**, so a rewrite pass can be proved over the corpus | middle to large | the next rewrite pass; the one gap that blocks a whole use |
| **The sets in the `cover` listing**, not only their sizes | small | the next change to the window search |
| **Lookarounds and `\b` inside operands** | large, a design of its own | not for tests alone: 2,931 corpus patterns, a third |
| **`never_matches` on the VM route** | none needed: a pattern with `&` always has a DFA or is refused | |

## What was written already

`docs/guide/matching-two-conditions.md` (the user's chapter); D196, D214, D217 to D219, D222 (rulings); `docs/design/checkers/span_row.md` and reviews r266, r270, r272
(design); `tests/bool_ops/`, `tests/bool_ops_d27/` (its own tests, by enumeration against two judges). They test the operator. None uses it to test something else.
