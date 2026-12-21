# The exact-span row: `A & B` and `A & ~B` ([CHECKERS] unit U7): design

Rev 1, 2026-12-21, lane u7rev, from rev 0 (lane u7design) and review r266 (`docs/dev/reviews/2026-12-21-r266-u7span.md`; its
findings are cited as [F1]..[F39]). PROPOSED; design and model only, no build go. The base design is checkers.md §1.3, §2.1,
§3.1-3.4 and its U7 row; where they differ, this file wins. Code facts were read at d07f31e88, whose `src`, `cli`, `lib`,
`memfn` and `tests` equal rev 0's tree 2c26df114.

`A_BOOL`, `CHK_SPAN` and `&` are placeholder names. Words used here: the **left operand** consumes the text; a **filter** is
anything to its right, which only judges; the **stretch** is the text the left operand matched; the **checker** is a filter's DFA.

**What rev 1 changed.** The mechanism did not change. Changed: `$` before a newline is refused, not "never" [F1]; every refusal
is in one first-match table with its message; `&` uses the general limits (D213); the list of code to change is corrected
[F3, F4, F5, F12]; the model had a loop bug and is fixed [F16]; the tests, units and census are rewritten.

## Goals

In priority order:

1. **Exact answers**, for whoever writes `&`. Measure: 0 differences from libpcre2 over the families below, in the emitted code.
2. **Nothing moves for users of today's patterns.** Measure: the default corpus is byte-identical through every unit up to U7e.
3. **Representative programs can be built**, for the predicate manager and the bench. D212 add. 1: "lets proceed to intersection
   and perhaps conditions before we continue more optimizations so that we can build some representative patterns". Measure: from
   U7d on, a program written as text compiles to C and runs, for at least the 10 programs the census's floor asks for.
4. **A clean no**, for the program's author. Anything the first build cannot host is refused at compile time with the reason and a
   way out that works. Measure: one test per row of the refusal table, comparing the message.
5. **One mechanism**, for maintainers. The span row is rows and one node role added to the built checker product. Measure: no new
   emitted table or loop.

Non-goals: speed work on the row (D212 add. 1 holds optimizations), the VM route, captures or labels in filters, the surface
spelling, equivalence tools.

## Semantics

**The match order is ruled.** D196 item 1, the record's text: "**Asymmetric.** The left operand keeps PCRE's priority order (first
alternative wins, greedy prefers longer, lazy shorter); the right operand only FILTERS which of its ends are admitted. The match
reported is the leftmost start, then the left operand's first-preferred end the right operand accepts exactly." And join-order
(2026-11-17): "join-order: left side decides."

So the left operand's paths are tried in PCRE's order, and the first whose stretch passes every filter wins. If none passes at a
start, the search moves to the next start. A filter sees the stretch as if it were the whole text (operand-context, 2026-11-17), so
its own preference order never matters: only its language does. Results from the model (`checkers_model/span/out/rev1/named.txt`):

| program | subject | WHOLE | SEARCHED | FIND-ALL |
|---|---|---|---|---|
| `/a+/ & /(?:aa)*/` greedy | `aaaaa` | fails | (0,4) | (0,4) |
| `/a+?/ & /(?:aa)*/` lazy | `aaaaa` | fails | (0,2) | (0,2) (2,4) |
| `/a\|ab\|abb/ & ~/a/` first alternative rejected | `abb` | holds | (0,2) | (0,2) |
| `/.*/ & /b.*/` the start moves on | `ab` | fails | (1,2) | (1,2) |
| `/a*/ & ~/a/` empty stretches | `ab` | fails | (0,0) | (0,0) (1,1) (2,2) |
| `/(?:a*\|b){0,2}/ & ~//` a counted loop, one pass empty | `ba` | holds | (0,1) | (0,1) (1,2) |
| `/^a\|b/ & /./` | `b` | holds | (0,1) | (0,1) |
| `/(?:${/^a/ & /./})+/` | `aa` | holds | (0,2) | (0,2) |
| `/(?:${/^a\|b/ & /./}b)+/ & /.+/` a span inside a left operand | `abab` | holds | (0,4) | (0,4) |
| `/x${/a$/ & /a/}y/` | `xay` | holds | (0,3) | (0,3) |
| `/\d+/ & /^\d$/` | `a12 1` | fails | (1,2) | (1,2) (2,3) (4,5) |
| `/\d+/ & ~/7\d*/` | `7 12 77 37` | fails | (2,4) | (2,4) (8,10) |

In `/a*/ & ~/a/` on `ab` the first choice at 0 is `a`, which the filter rejects, so the empty stretch at 0 is the match.

## What the first build refuses

Decided by the first row that matches, top to bottom. Every refusal names the offset of the piece. Messages are drafts; `&` stands
for whatever spelling the writer has. "Later" says who can lift the row; relaxing a refusal later breaks nobody.

| # | the program has | decided in | message | later |
|---|---|---|---|---|
| 1 | a chain with no left operand (`~B` alone, `~B & ~C`) | the writer | `'&' needs a pattern that matches text; every part here is a complement` | none: core's rule |
| 2 | an `&` inside a filter | the tree check | `'&' inside a filter of another '&' is not supported yet` | a nested checker build |
| 3 | a case-insensitive flag in force around the `&` (`(?i)${A & B}`, or the whole-pattern option) | the tree check | `a case-insensitive flag around '&' is not supported yet; put (?i) inside each operand if that is what you mean` | U8/U9, once M-23 settles the meaning |
| 4 | `\G` in either operand | the tree check | `\G cannot be used inside '&': it reads the search start, not the matched text` | none |
| 5 | `(?m)^` or `(?m)$` in either operand | the tree check | `a multiline anchor inside '&' is not supported yet` | the partial-anchor unit |
| 6 | a lookaround, `\b` or `\B` in either operand | the tree check | `a lookaround or word boundary inside '&' is not supported yet` | after M-23 |
| 7 | `$` or `\Z` where what follows can match a newline | the resolver | `'$' before something that can match a newline is not supported inside '&'; use \z for the exact end` | the partial-anchor unit |
| 8 | an anchor at the edge on only some paths | the resolver | `this anchor is at the edge of the matched text on only some paths, which is not supported inside '&'` | the partial-anchor unit |
| 9 | a cut (`(?>..)`, `a++`) the discharge could not remove, in or beside the `&` | engine selection | `this atomic group needs the VM engine, which cannot run '&'` | the VM route |
| 10 | a live capture | engine selection | `captures need the VM engine, which cannot run '&'; pass --no-captures` | tags, or the VM route |
| 11 | anything else that needs the VM: backreference, call, callout, `\K`, a lookaround beside the `&` the DFA cannot host | engine selection | `X needs the VM engine, which cannot run '&'` | the VM route |
| 12 | `--engine=vm` | engine selection | `--engine=vm cannot run '&' (pattern offset N)` | the VM route |
| 13 | a general size limit crossed | the build or the emitter | see "Size and limits" | [DFA-WIDE-STATES] |

- **Complement first.** `~B & A` means `A & ~B`. The writer reorders, so the tree always has a real left operand [F8].
- **Row 6 is one refusal for two situations** [F6, F33]. A piece that might read text outside the stretch is a compile error by
  operand-context (2026-11-17: "ANY piece that MIGHT look outside the matched text is a COMPILE ERROR"), and operand-world says why:
  "There is no outside subject ... That's its whole world". A piece that provably stays inside (`/x(?!ab)../`) is allowed by the
  language but not built. Telling them apart needs a reach computation, so the first build refuses both and says "not supported yet".
  For the LEFT operand, core.md disagrees with itself (`/ab\b/ & /a.*/` a compile error, `/x(?!ab)../ & /x.*/` a program). **Open**:
  the predicate manager settles it (M-23).
- **Row 3** [F9]. core.md widens the RESULT by case: `/(?i)${/[abAB]{2}/ & ~/ab/}/` holds on `ab`, and testing both operands over the
  text rejects it. **Open** (M-23). `(?i)` written inside one operand is ordinary and admitted.
- **Lookarounds BESIDE an `&`** (`a+(?=b)` before one, `(?<=x)` ahead of one) are admitted when the product row hosts them. r266 ran
  such mixes against libpcre2 with 0 differences.

## The mechanism

**Tree.** `A_BOOL`: `l` is the left operand; `u.bool` is a list of (polarity, body). `A & B & ~C` is one node with two filters.
Kind row: `KIND_ROW(A_BOOL, OWN, TRANSPARENT, NONE, NFA_ERASED_LOOK, BODY)` in `src/core/kindrow.def`.

**NFA.** The left operand's fragment between one START node and one TEST node per `A_BOOL`, each handling the whole filter list in one
payload edit [F14]. A pair per filter would intern up to k payloads at each crossing, about k² cells for k filters. A reverse build
swaps the two: START sits at the right edge, and each checker is the DFA of the reversed body.

**Checker identity.** An entry is keyed by (owning node, operand index) [F2]. Today's lookaround is index 0 of its `A_LOOK`, so its
answers do not move. Keyed on the body alone, one body used under both `&` and `& ~` loses a polarity (3,540 of 82,560 cells wrong in
the model); keyed on body and polarity, a nested span still shares its member with the outer one (292 wrong).

**State.** A filter is a per-thread member (checker, checker state) in the payload U2 built for upcoming obligations. Threads with
different members stay distinct, in priority order. That is what lets a rejected first path fall through to the next.

**The rows** (the span line of `chk_resolve`):

| event | `&` (holds if in) | `& ~` (holds if out) |
|---|---|---|
| START | add each checker's start state, then apply the rows below | same |
| checker state accepting, not at TEST | keep | keep |
| checker state dead (no accept reachable) | the thread dies | drop the member: it can no longer fail |
| TEST, member present | pass and drop if accepting, else die | pass and drop if not accepting, else die |
| TEST, member absent | cannot occur: assert | pass (dropped earlier) |
| end of subject, member pending | if not accepting the thread dies, else keep for TEST | if accepting keep, and TEST kills the thread; else drop |
| ACCEPT with a span member pending | cannot occur: assert | same |

- The accepting row is the one difference from a lookahead, which discharges there. Sharing it is the likely mistake: 30,503 of
  82,560 cells wrong.
- The end-of-subject row [F13] follows today's `pay_end`, which reads a live non-accepting state as dead because no more text comes.
  Leaving the member alone gives the same answers. On r266's C prototype, re-run here, `(?:[ab]+ & ~/.*ab/)\z` is 15 states built and
  4 minimized with the row, 10 and 8 without (match-here 7 against 5 built). The row is kept: one walk, a smaller emitted table.
- The ACCEPT assertion is part of U7c. Without it, a TEST that keeps its member is invisible unless text follows the span [F17].

**What is not needed.** Every span member is gone before ACCEPT, so a machine with only span checkers has no tentative accept, no accept
distance, no priming row and no reverse phase switch. After minimization it is an ordinary DFA. I expect no `abi` event; U7c's gate checks.

**Which code asks the wrong question** [F3, F4]:

| site | today | for a span |
|---|---|---|
| `prod_open` (dfa.c), `pr->upcoming \|= !cons` | every side that is not CONSUMED is UPCOMING | **change** to "is UPCOMING"; else a span-only machine gets reverse phases |
| `d->facts.resolves` (dfa.c) | copies that bit | right once `prod_open` is |
| `clo_walk`'s switch on the side | no default | the compiler finds it |
| product_check.c `reach_agree` | same two-way test, and reads `k->look` | **change** with U7a |
| `prime_walk_body`, kset.c's frontier | count CONSUMED; pass every checker node as an assertion | already right, leave |
| the memo bypass in `pcrec_build_min_dfa` | any checker bypasses | **must stay**: `nstate_same` ignores the checker and the payload lives in the attempt's arena, so a hit could return another filter's machine or freed storage |

**Machines** [F20]. The tree's build sites are search, attempt, match-here, find-all retry, reverse, three end-marked builds and the
landmark. There is no whole-match build; WHOLE is tested as `(?:P)\z`.

| machine | with a span |
|---|---|
| search, match-here, retry, reverse | the pair through the one closure walk |
| attempt (a `^` or `\G` outside the span) | the same pair, forward only; its state limit is 10,000 |
| end-marked and landmark builds | lower to the left operand alone, record `erased`, and decline, as they do for a lookaround; `(A & B)$` takes the unmarked route |

The model runs the first row's four and WHOLE. It has no attempt machine; U7c's families cover that.

### Anchors

`^ \A $ \Z \z` inside `&` mean the stretch's ends. The **resolver** is one pass over the tree, done after the tree hooks and before
`pcrec_altcls`. It carries, for each direction, whether what lies between a point and the edge is empty, exactly one newline, or
something else:

| anchor | what lies between it and its edge | result |
|---|---|---|
| any | empty on every path | the anchor becomes empty (`/^\d$/` becomes `\d`) |
| `^` `\A` `\z` | something on every path | the piece becomes the empty class, pcrec's "never" (`/a^b/`) |
| `$` `\Z` | on every path something that is not one final newline | the same |
| `$` `\Z` | on some path exactly one newline | refused, row 7 |
| any | empty on some paths only | refused, row 8 (`/(?:^a\|b)+/`, `/(?:a\|)^b/`) |

- **`$` keeps PCRE2's meaning** [F1, ruled]: true at the stretch's end and before a final newline. `a$\n` matches the text `a\n` whole, so
  "never" was wrong.
- **Why there** [F24]: earlier, the hooks have not placed the tree; after the discharge, possessify would read a filter's `$` as the
  subject's; after engine selection, an inner `^` would count as a start anchor; after the first facts seal, the second seal reports a
  moved fact.
- **One pass only** [F38]: `/(?:a^|)^b/` is refused, although turning its first `^` into never would settle the second.

### Complement

`~B` flips TEST and the dead row; no complemented automaton is built. The conditions are on the checker, and they hold for `&` and `& ~` alike:

- B reads only the stretch: no `\G`, no lookaround, no `\b` (rows 4 and 6) [F7];
- B is regular;
- B's DFA is exact, nothing erased or widened (a superset is unsound under both polarities), and complete, with its dead state known.

**There is no bound on B's length.** That limit belongs to negative lookarounds, whose verdict may arrive after the match has ended.
`/\d+/ & ~/7\d*/` is unbounded and runs in the model.

### The first path is not enough

Some passes delete work because only the preferred path matters. Under `&` a rejected first path is followed by the second, so TEST
counts as something that can fail afterwards.

- **Inside the left operand.** On `12` with filter `/^\d$/`, libpcre2 gives (0,1) for `\d+` and **(1,2)** for `(?>\d+)`. Today pcrec removes
  that group as harmless. Rule: when a cut's follow reaches a TEST, the follow is "unknown, may fail", and the discharge declines.
- **Before the span** [F5]. `pcrec_discharge_atomic` runs possessify's survey on every program with a cut, before engine selection. For
  `(?>a+)${a & a}b`, a reader that sees nothing where the `&` stands takes the follow as `b`, drops the cut and answers (0,3) on `aab`,
  where no match exists. Possessify's `first_of` and position-automaton readers therefore get an `A_BOOL` arm in U7b, or widen.
- **altnf** keeps path order by my reading of its rules. U7c's family of `&` over alternations checks it.

### Facts about an `A_BOOL`

The first build answers every fact from the left operand alone. Later, under [FACT-READS], when a reader asks:

- widths may be intersected with each `&` filter's, but `nullable` is "minimum width is 0", so the two must keep one source or the UTF-8
  start gate's self-check refuses the compile [F28];
- first and last sets may be intersected with, and required runs added from, an `&` filter; never a `~` filter;
- exact or whole-language facts always decline.

Lowering to the left operand alone is a superset for both polarities, except inside a NEGATED lookaround's body, where it is a subset
[F10]. No build does that today; a lookaround holding an `&` is erased whole or not at all.

## Size and limits

**The limit** (D213, provisional). `&` uses the limits every pattern has. The 16,384-cell lookaround budget (D206) does not apply: it exists
because a lookaround has an older artifact to fall back to, and `&` has none. A study ([DFA-WIDE-STATES]) will supply the lasting number.

| limit | value | what the user can do | message |
|---|---|---|---|
| states, table machines | 32,000 | simplify a filter | `this '&' needs more than 32000 DFA states; shorten a counted repeat or use fewer filters` |
| states, attempt machine (`^` outside the span) | 10,000 | `--max-dfa-states-goto=N` | today's text, with that option as the only advice |
| table entries | 2,000,000 | simplify | as the first row |
| subset elements | 48,000,000; 30,000,000 on the automatic route | `--max-subset-elems=N`; `--engine=dfa` or `--max-auto-dfa-elems=N` | today's text, which is right |
| NFA states | 131,072 | `--max-nfa-states=N` | today's text |
| emitted C source | 1,000,000 bytes | `--max-emit-bytes=N` | today's text without its `--unroll=1` advice, which is for the VM |
| match-here states | 4,096 | nothing needed | none: that machine is optional and is left out |

**The emitted-source limit is usually met first.** pcrec's artifacts come to about 4.7 to 11 source bytes per cell: 118,734 cells gave
618,758 bytes, 473,592 gave 2,603,776, and a 3-class machine of 73,773 gave 563,029. So the 1,000,000 bytes bind somewhere between about 95,000 and
200,000 emitted cells, long before 2,000,000 entries.

**Ordinary filter stacks** (`cells.py`: the model over pcrec's own byte classes; its counts equal pcrec's build trace exactly on 8 of 8
plain patterns, two in UTF-8). SEARCHED. Search machine as built / minimized; built cells count every mandatory machine and checker;
emitted cells are the minimized tables. Full list: `out/rev1/stacks.txt`.

| program | search states | built cells | emitted cells | outcome |
|---|---|---|---|---|
| digits: 1..999, not `7..`, even | 30 / 8 | 280 | 100 | builds |
| word: starts `a`, not ending `ing`, not containing `foo` | 11 / 7 | 368 | 168 | builds |
| password: length 8..20, a digit, an upper | 566 / 418 | 2,784 | 2,280 | builds |
| the same and a lower | 9,064 / 7,389 | 46,370 | 38,385 | builds |
| line: `error`, `timeout`, not `debug` | 192 / 36 | 3,564 | 1,392 | builds |
| the same in UTF-8 | 448 / 57 | 15,410 | 4,255 | builds |
| line: length ≤ 40, `error`, not `debug` | 8,375 / 475 | 82,809 | 12,627 | builds |
| line: length ≤ 80, `error`, not `debug` | past 32,000 | - | - | refused: states |
| JSONL line, 2 / 3 / 4 field filters | 435 / 927 / 1,943 built | 24,080 / 53,382 / 114,580 | 20,076 / 51,212 / 122,944 | 4 is in the emitted-source range |
| `/.*/ & /a.{13}/`; `{14}`; `{15}` | 8,193; 16,385; past 32,000 | 24,714; 49,299; - | 135; 144; - | the last is refused |

- Small filters are tiny. Three or four ordinary ones reach tens of thousands of cells; rev 0's "tiny" was wrong [F11].
- What multiplies: filters that count or remember unrelated things. The owner, 2026-12-05: "I'm less concerned with the edge cases meant to
  test it than I am with the size of really complicated dfa that is the result of many intersections and lookaround merges". Table rows 4,
  8 and 9 are that case.
- The last row is a construction cost: 16 states after minimizing, 16,385 before. Plain `a.{15}` meets the same limit today and moves to the
  VM; under `&` it is refused.

**How a limit must reach the user** [F12]. Today's retry ladder in compile.c would try the VM, or deny the lookaround row and repeat. Both hide
the reason. For an attempt whose tree holds an `&`:

| site | today | with an `&` |
|---|---|---|
| `fit_sel1_eligible` (compile.c), read by the collapse, drop and size-decline rungs | excludes only `island_route` | **excludes a span too**, on the same line |
| `pcrec_look_product_bearing`, read by the cells charge, the lower bound, `fit_decline_product_applies` and the trace invariant | "a product lookaround is in the DFA" | **false when a span is present**: no budget, no early bound, no retry that denies the lookaround row |
| `ix_product` (the island's exclusion) | reads the lookaround product | reads a second accessor, "bears any checker" |
| `dfa_way_out` (`refuse_list`, `refuse_states`, `refuse_k7`) | "try --engine=vm" | the advice comes from the row |
| `refuse_look_cells` | "deny it with -fno-long-lookaround-dfa" | not reached |

So a lookaround beside an `&` is not budgeted either: it has lost its fallback. This is my reading of D213 and it replaces r266's six-reader split
with one rule. If the study brings a budget back, the first accessor is where it returns.

**Engine row.** The lowering table gets a `span` row: DFA only, no deny flag, since turning it off could only mean refusing (D195).
`island_refuse` in select_engine.c is the pattern to copy, and limits.md §3.9¶4 its precedent in the contract.

**Bounds** [F15] (n = pattern nodes, k = filters, m = a filter's NFA states):

| walk | bound | what stops it |
|---|---|---|
| tree check, resolver | O(n), a loop body visited twice | parser limits |
| atomic discharge | as today, one more arm | its own |
| checker builds | two per filter (forward, reverse), up to 2^m states each | states, subset elements |
| product states | up to the left operand's subsets times the product of the checkers' states | states, entries |
| payload cells | about 2k per crossing and distinct joint state | subset elements |

**Later VM route**, not in U7: at the left operand's exit, run each checker over the stretch and fail if it disagrees. Backtracking then offers
the next path, so "left decides" holds by construction. Trigger: the first wanted `&` program with a capture or backreference.

## The model

`checkers_model/span/` answers each case for WHOLE, SEARCHED and FIND-ALL in three arms:

1. **Definition**: a backtracking enumeration of the left operand's ends in PCRE order; filters judged by Python's `re.fullmatch`.
2. **Machine**: the rows above, in the forward, match-here, retry and reverse machines.
3. **libpcre2**: the left operand as a real pattern, filters judged in a callout, with `NO_AUTO_POSSESS`, `NO_START_OPTIMIZE` and
   `NO_DOTSTAR_ANCHOR` set [F18]. With default options `/.*/ & /b.*/` on `ab` reports no match instead of (1,2).

**Arms 1 and 2 have one author and shared a bug** [F16]: both let an empty pass end a COUNTED loop. libpcre2 leaves only an unbounded one.
Only the third arm is independent. `run_all.sh` reproduces everything below:

| family | programs | refused | cases | machine wrong | libpcre2 differs |
|---|---|---|---|---|---|
| core: all pairs of 58 small patterns, `&` and `& ~` | 6,728 | 0 | 289,304 | 0 | 0 |
| ctx: in sequences, alternations, loops, chains, nested | 1,920 | 0 | 82,560 | 0 | 0 |
| anch: anchors in both operands | 5,120 | 1,176 some paths | 169,592 | 0 | 0 |
| loop (new): counted loops with bodies that can be empty | 3,888 | 0 | 167,184 | 0 | 0 |
| nest (new): an `&` inside a filter | 2,000 | 0 | 86,000 | 0 | 0 |
| nl (new): newlines in subjects, `$ \Z \z` | 1,280 | 192 some paths, 320 `$`-newline | 92,928 | 0 | 0 |

| plant | family | wrong |
|---|---|---|
| the old loop rule | loop | 0 by the machine, **616 by libpcre2** |
| accepting discharges early | ctx | 30,503 |
| dead rows swapped | ctx | 25,749 |
| the reverse pair dropped | ctx | 5,318 |
| TEST keeps its member | ctx; core | 2,435; **0 of 289,304** |
| checker keyed by body; by body and polarity | ctx | 3,540; 292 |
| "some paths" read as every; as none | anch | 6,835; 16,626 |
| `$` read as the exact end | nl | 1,591 |

r266's rules critic wrote a second machine from the text alone; its scripts are in `span/r266/`. Re-run here for five short seeds it gave 0
differences on 41,662 programs. That critic's C prototype (START and TEST in copies of nfa.c and dfa.c) gave 0 wrong of 303,813.

**What the model does not show**: its closure is mine, not `clo_walk`; subjects are short; no attempt machine; UTF-8 only in r266's scripts and
`cells.py`. It judges the RULES. The build needs its own oracle run.

## The first writer (`first-writer`: open with the owner)

The owner, 2026-12-15: "We have discussed and I do want to include new syntax TBD but probably optional & type." So a syntax is wanted. **Open: when it
arrives, and its spelling.** The units below assume the answer I lean to: a test-only entry early, the opt-in pattern syntax last. **That order awaits
his answer.** The mechanism does not depend on it.

- **Test-only entry (U7b).** Takes program TEXT in the notation used here (`/../`, `${..}`, `&`, `~`), so a blinded author can write cases. It
  parses each piece with pcrec's own parser, builds the `A_BOOL`, and returns the tree INTO the ordinary compile, so refusals, engine selection and
  emitted C are all reached. product_check.c's hook cannot serve: it discards its tree and finishes on the VM [F23].
- **Opt-in pattern syntax (U7e).** Off unless its module is enabled. `a&b` and `[a&&b]` already mean something in PCRE2, so it needs an opt-in or a
  form PCRE2 rejects. Ruled precedence (D196 item 2): concatenation binds tightest, then `&`, then `|`. D196's addendum wants the operator family
  spelled together.
- **The predicate front end** comes later and uses the same node.

## Build units, in landing order

Through U7d the default corpus stays byte-identical. Each unit gets a code round before landing. **None starts before the census passes.**

| unit | content | gate and tests | plants (each must go red) |
|---|---|---|---|
| **U7a** refactors, answer-identical | the list below | byte identity over the corpus, both arms of `-fno-long-lookaround-dfa`; product_check's COUNTS unchanged (its source must change) [F26] | none of its own: today every owner has one body, so a wrong key cannot show |
| **U7b** the kind, the entry, every non-size refusal | `A_BOOL`, its kind row, `pcrec_ast_visit`'s arm; the test entry; tree check and resolver; every kind-switch arm, facts from the left operand; `pcrec_ph_node`; the `attempt-look` arm; rows 1-12 | `make strict` finds missing arms (83 kind switches, none with a default); a review list of the 165 `==`/`!=` kind tests in 28 files, one word each [F27]; one test per refusal row, comparing the TEXT; a resolver table test | two filters of one node share an entry (a test reads the entry list); "some paths" called "every"; `$` before a newline called never; the resolver after the discharge; the discharge ignoring TEST (`(?>\d+) & /^\d$/` must be refused naming the group); a PATH reader seeing nothing (`(?>a+)${a & a}b`, same) |
| **U7c** the span rows | `CHK_SPAN`, START and TEST, the `chk_resolve` line with its end-of-subject row and both assertions, filter bodies in `checker_build`, every machine | `span_check` (below); state pins (below); a span-only machine reads unprimed, no distances, no resolve phase; no `memo=hit` on a span build | accepting discharges early; dead rows swapped; TEST keeps its member (`(a+ & (aa)*)b`); the assertion removed; the reverse pair dropped; `prod_open` left two-way; the memo bypass narrowed; an erased checker accepted (a tree built below the refusals, body `(?>a\|ab)`) |
| **U7d** selection, size, emission | the `span` row; the two accessors' use; the ladder exclusion; limit messages; tuning.md §2.32's hunk, since `--list-axes` prints the new row [F36]; emitted C end to end | emitted C against the libpcre2 oracle; a D27 author's cases from core.md's printed lines; one test per limit, checked for both wrong advices; a lookbehind beside an `&` past 16,384 cells still builds | overflow falling to a VM artifact; a refusal saying `--engine=vm`; one saying `-fno-long-lookaround-dfa`; the ladder exclusion removed |
| **U7e** the first public writer | the syntax, if and when the owner says | its own oracle; default bytes identical while off | per writer |

**Pins** [F17] (search, built/minimized; reverse): `(a+ & (aa)*)b` 5/4, 4/4; `a+ & ~a` 3/3, 3/3. The first moves under "TEST keeps its member", "accepting discharges
early" and "the reverse pair dropped"; the second under "dead rows swapped". Rev 0's pin (`/^a|b/ & /./`, 2 states) is the same under every plant and guards only
the resolver.

**`span_check`** [F19, F20, F22]: its own program, not product_check, which runs its cases one at a time and twice.
- Jobs in parallel with a serial control; one count line per family (programs, refused, cases, matches). A small slice in `make test`, the full run opt-in.
- Families: the model's six, plus UTF-8 letters; a `^` or `\G` before the span and a `$` or `\z` after it; lookarounds beside it; `&` over alternations.
- Oracle: libpcre2 with the callout and the three options off, with `/.*/ & /b.*/` on `ab` = (1,2) as its own control. An anchor in the left operand goes through the
  resolver on the oracle's side too, so those programs are also judged by the definition arm, which reads anchors by position.
- WHOLE is asked as `(?:P)\z`.

**Named cells carried from checkers.md's U7 row**: the `^` lines of the semantics table; `/(?<=ab)c${/^x/ & /x/}/` SEARCHED `abcx` = (2,4). The resolver runs before engine
selection, so the `attempt-look` helper meets no inner `^`; its arm skips the node and the cell pins that.

### Answer-identical refactors (U7a; for the go's briefing, D191 add. 2)

1. `PcrecChk` holds its body and its (owning node, operand index); `chk_find` keys on that pair.
2. A role on the `N_CHK` node: START, TEST, or today's crossing.
3. `prod_open` asks for the UPCOMING side by name; `reach_agree` with it.
4. Two accessors: "bears any checker" and "bears a budgeted lookaround product". Equal today.
5. The overflow advice comes from the row, not from `dfa_way_out`'s two-way choice.

Sabotage rows are anchored in code this moves; the builder re-anchors each by site: `nfa_chk`, `nfa_look`, `pcrec_nfa_side_reach`, `checker_build`, `look_lb_pass`, `pcrec_build_min_dfa`,
the `ix_product` exclusion; in U7c also `chk_resolve`, `resolve_into` and the marked pair [F26].

**Register rows** (docs/dev/guide/architecture.md) [F24, F34]: row 5 (kind defaults) is TAKEN in U7b, per pass, wherever the new arm would restate a leaf list, `pcrec_ph_node` switching on TEXT
included; row 4 (measure library) and row 23 (run builders) are DECLINED: facts from the left operand add no width rule and no run builder. They join when a reader asks for intersected facts.

### The partial-anchor unit (later) [F39]

Trigger: a wanted program refused by row 7 or 8. Its shape is known and needs no separate PEEK mechanism: an anchor is a span member under the same rows. `^` is a member
added at START, dropped by the first character, tested where `^` stands. `$` is added where it stands, kills the thread on the next character, and is dropped at TEST. Reverse builds swap them. r266's
`my2.py` gave 0 differences on 17,504 programs against its own definition; its `fuzz2.py`, re-run here for one seed, gave 0 on 8,681. libpcre2 cannot judge these, and state counts are unmeasured. The `^` member is read
without being discharged, which is what checkers.md §7.5 needs, so whichever lands first builds that read for both.

## The fail-fast census (before U7a; frozen here, NOT run)

About an hour, no pcrec change. It answers one question: do enough real programs work in the first build, at a size that fits? D191 add. 2: a unit stopped at its census lands none of its refactors, hence "before U7a" [F31].

**Frozen terms** [F29, F30]:

| term | value |
|---|---|
| unit | one distinct (program text, definitions) pair |
| reach population | core.md and library.md at the census's commit: worked lines with answers and an `&` or `~` (`r266/extract.py`), plus the 13 programs of `r266/prose_core.txt` |
| denominator | the label-free ones: no label, capture, group question or count. The others are reported as a count, with how many test a single label |
| size population | the 20 three-filter stacks of `span/census_family.txt` |
| reported, no verdict | the JSONL and UTF-8 lines of the same file |
| mode | SEARCHED |
| instrument | `cells.py`, `calib` run first |
| "over" | a mandatory machine past 32,000 states or 2,000,000 entries, or more than 95,000 emitted cells |

**Verdict**, first row that matches:

| outcome | verdict |
|---|---|
| `calib` differs, or a listed program cannot be read | none: repair and re-run |
| fewer than 10 label-free programs work | **STOP**: the client needs labels first |
| more than half of the label-free programs are refused | **STOP**: lift the largest reason first |
| 7 or more of the 20 stacks are over | **STOP** until [DFA-WIDE-STATES] reports |
| a quarter to a half refused, or 3 to 6 stacks over | **GO, with a condition**: the go request names the largest refusal reason, its unit and the stacks |
| otherwise | **GO** |

**What is already known**, so nobody reads this rule as blind. r266's trial, reproduced here byte for byte, found 24 label-free worked programs: 14 work, 9 need row 3's case widening, 1 has no left operand. With the 13 prose programs that is 20 of 37 working, 46% refused. The reach half will
therefore probably land in "GO, with a condition", and the condition will be `(?i)` around `&`. The 20 stacks were written for this file and have not been run; the stacks in "Size and limits" are deliberately not among them.

## What the neighbours reuse

- **[LOOK-MERGE]** folds `(?=M)N` into one body position by position. When both sides have one fixed length, `M & N` is that fold and `M & ~N` its difference. Trigger: LOOK-MERGE's build.
- **[POSTFACT]**: `$x ~ B` is ruled a SEARCH (D193 add. 3), so it reuses the checker builder on `any B any`, not on B [F37]. On a whole match it can become an `&` only where rejection may make the search try another path; a post-match test judges the one reported.
- **`h: S`**, a label test, is this pair with START at the label's open and TEST at its close, when the text is only required to match S. A verdict read later is checkers.md §7.5's unit.

**Architecture note** [F34]. Sites of checkers_arch.md this touches: S1-S3, S6 (the `span` row), S7 (the engine verdict), S8 (nfa.c), S9, S12, S14 (the erased bit), S19-S21, S32 (the visitor). Nothing outside the map: atomic.c is already in S20. One departure: S23 gives a product row a deny, and this row has none (D195).

**U7e's pages** (D80): pattern_language.md; limits.md §3.3.4a, whose "never refuses a compile by itself" stays true only because `&` is not budgeted, and §8.4; match_api.md §6.3.3 and §8.2; cli.md §1.13 and §1.15; registry.md; tuning.md §2.32; pcre2_compliance.md; `lib/pcrec.h`.

## Questions open

- **first-writer** (owner): when the pattern syntax arrives, and its spelling. Leaning: test-only entry in U7b, opt-in syntax last.
- **left-operand lookarounds** and **case flag around `&`** (predicate manager, M-23). Refused by name until settled.
- **span-size-limit** (owner, D213): general limits for now; the lasting number after the study.

## Standing questions (docs/design/CLAUDE.md)

1. **Measurement regime.** State and cell counts are deterministic; box and compiler do not matter. No timing was taken, so nothing here says how fast a large table runs: that is [DFA-WIDE-STATES]. The bytes-per-cell range is from six pcrec compiles and would move with the emitter.
2. **Independent control.** libpcre2 is the only arm that shares no author with the machine, and it goes through the resolver for a left operand's anchors; there the definition arm, which reads them by position, is the control. `cells.py` is checked against pcrec's own build trace. Each driver prints its population, and every plant is run, including one that is expected to show nothing.
3. **What moves on regeneration.** Nothing: no table, stamp or pin is generated. U7c's state pins are test constants. The census's lists are frozen by this file's commit.
