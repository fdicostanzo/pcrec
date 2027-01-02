# The exact-span row: `A & B` and `A & ~B` ([CHECKERS] unit U7): design

Rev 3, 2026-12-21, lane u7rev3, after reviews r266, r270 and r272 (`docs/dev/reviews/2026-12-21-r266-u7span.md`, `2026-12-21-r270-u7span2.md`,
`2026-12-21-r272-u7span3.md`; findings cited as [F1]..[F39], [G1]..[G17] and [H1]..[H13]). Build go: D222. The base design is
checkers.md §1.3, §2.1, §3.1-3.4 and its U7 row; where they differ, this file wins. Code facts were read at 2656721e7.

**Where it stands** (2026-12-22). The census said STOP until [DFA-WIDE-STATES] reported: 8 of its 13 programs with many filters do not fit the limits. The
study has reported and the owner ruled that `&` keeps the general limits, with none of its own (D219). The owner gave the build go for U7a to U7e on 2026-12-22 (D222). U7a starts once the wide-alternation fix (lane subsetwide) has landed.
U7b is built (lane bool7b, 2026-12-22); where its code corrected a sentence below, the place is marked [U7b], and the list is in the lane report.
U7c is built (lane bool7c, 2026-12-22): the machines run, tests build them in process. Marks: [U7c].
U7d is built (lane bool7d, 2026-12-23): row 14 is gone and the programs compile to C. Marks: [U7d].

`A_BOOL`, `CHK_SPAN` and the module name `bool-ops` are placeholders. Words used here: the **left operand** consumes the text; a **filter** is
anything to its right, which only judges; the **stretch** is the text the left operand matched; the **checker** is a filter's DFA; the **package**
is the optional module that gives `&` and `~` their meaning in a pattern (D214).

## Goals

In priority order:

1. **Exact answers**, for whoever writes `&`. Measure: 0 differences from libpcre2 over the families below, in the emitted code.
2. **Nothing moves for users of today's patterns.** Measure: the default corpus is byte-identical through every unit up to U7e.
3. **Representative programs can be built**, for the predicate manager and the bench. D212 add. 1: "lets proceed to intersection
   and perhaps conditions before we continue more optimizations so that we can build some representative patterns". Measure: from
   U7d on, a pattern written with the package on compiles to C and runs, for the 23 working programs of `census_programs.tsv`, each by its listed
   hand translation; the 18 with an expected answer give it.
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
its own preference order never matters: only its language does. Results from the model (`checkers_model/span/out/rev2/named.txt`):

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

Decided by the first row that matches, top to bottom. Every refusal names the offset of the piece. Messages are drafts. "Later" says who can lift the
row; relaxing a refusal later breaks nobody. Each row's premise and advice was run on today's compiler (lane report u7rev2, "Refusal rows";
row 2's advice and row 4's recursive case, lane report u7rev3).

| # | the program has | decided in | message | later |
|---|---|---|---|---|
| 1 | no left operand (`~B` alone, `~B & ~C`) | the parser | `'&' needs a part that matches text; every part here is a complement; for any text except B, write (?s:.*)&~B` (the spelling: D218) | the owner's question below |
| 2 | an inline flag in force at the start of the first operand, or at an `&`, that differs from the pattern's start state | the parser | `an inline flag is in force around '&', which is not supported yet; write it on each part that needs it, operands included, as (?i:...)` | U8/U9, once M-23 settles the meaning |
| 3 | an `&` inside a filter, other than a chain that can be flattened | the tree check | `'&' inside a filter of another '&' is not supported yet` | a nested checker build |
| 4 | a subroutine call inside an operand, or a call whose target holds an `&` or lies in an operand | the tree check | `a subroutine call into or inside '&' is not supported yet`, and unless the call is recursive `; write the group out where it is called` | a resolved copy of the callee per call |
| 5 | `\G` in either operand | the tree check | `\G cannot be used inside '&': it reads the search start, not the matched text` | none |
| 6 | `(?m)^` or `(?m)$` in either operand | the tree check | `a multiline anchor inside '&' is not supported yet` | the partial-anchor unit |
| 7 | a lookaround, `\b` or `\B` in either operand | the tree check | `a lookaround or word boundary inside '&' is not supported yet` | after M-23 |
| 8 | an anchor at the edge on only some paths | the resolver | `this anchor is at the edge of the matched text on only some paths, which is not supported inside '&'` | the partial-anchor unit |
| 9 | a cut (`(?>..)`, `a++`) the discharge could not remove, in or beside the `&` | engine selection | `this atomic group needs the VM engine, which cannot run '&'`; for `a++`, `this possessive quantifier ...` | the VM route |
| 10 | anything else that needs the VM: a backreference, a variable, a callout, `\K`, a recursive call beside the `&`, a lookaround beside it that the DFA cannot host, a lookaround that holds the `&` | engine selection | `X needs the VM engine, which cannot run '&'` | the VM route |
| 11 | a live capture | engine selection | `captures need the VM engine, which cannot run '&'; pass --no-captures` | tags, or the VM route |
| 12 | an option that asks for the VM: `--engine=vm`, `-fprefilter`, `--emit-ir` | engine selection; the listing | `OPTION needs the VM engine, which cannot run '&' (pattern offset N)` | the VM route |
| 13 | a `\b` beside the `&` over the Unicode word set, in UTF-8 | engine selection | `'&' beside a word boundary over the Unicode word set is not supported yet; restrict the boundary's word set, as (?aW:\b)` | the island beside a product |
| 14 | nothing above (U7b and U7c only) | after row 13 | `'&' is not built yet` | removed [U7d] |
| 15 | a general size limit crossed | the build or the emitter | see "Size and limits" | [DFA-WIDE-STATES] |

- **Two refusals of the grammar** [U7b] come before the table: `'&' has an empty operand; write (?:) for the empty text` (or `'~'`), also for an operand that
  holds nothing but an inline flag (`a&(?i)(?:)` holds an empty text and is accepted), and `'~' stands only at the very start of an operand of '&', before any option setting; write \~ for the character`.
- **Complement first.** `~B & A` means `A & ~B`. The parser reorders, so the tree always has a real left operand [F8].
- **Flattening** [G11]. A filter that is itself a whole chain joins its parent: `A & (~B & ~C)` is `A & ~B & ~C`, `A & (B & C)` is `A & B & C`. That is
  exact (`run_span.py flat`: 0 differences on 68,448 cases). `A & ~(B & C)` has no such form and takes row 3.
- **Row 2** [G3, G11; F9]. Case is folded into each letter while parsing and no node records the flag, so nothing after the parser can decide this row.
  The parser compares two flag states with the pattern's start state: the one at the start of the first operand and the one at each `&` [H1]. It keeps the
  first for every alternative, since it cannot know yet that an `&` follows. Comparing at the `&` alone is not enough: in `(?i)(?:(?-i)a.&ab)` the left operand has
  reset the flag by then, and `ab` would be read case-sensitively in silence (no match on `aB`, where core.md line 2814 holds). The **start state** is the
  one after the leading `(*..)` options, so `(*UCP)` is a default like `--ucp`; it could not be written inside an operand anyway [H6].
  Every operand therefore starts under the **pattern's default flags**, and a flag it writes itself is its own. A whole-pattern option (`-i`) is a default, reaches every operand
  like a `(?i)` written inside each, and is admitted, as core.md's file-level option is. Meaning of the refused form: core.md widens the RESULT by case (`/(?i)${/[abAB]{2}/ & ~/ab/}/` holds on `ab`), and testing both operands
  over the text rejects it. **Accepted as refused in the first build** (D217); the later meaning is open. The row covers the other inline flags too: dropping a surrounding `(?s)` in silence would change what `.` matches.
  **The advice** says "each part that needs it" because the flag may also cover text beside the `&` [H5]: `(?i)id-(?:[a-z]+&b.*)` with the flag moved into the operands only
  no longer matches `ID-blah`, and `(?m)^(?:\d+&~7\d*)$` becomes `(?m:^)(?:\d+&~7\d*)(?m:$)`. Written so, both operands are tested over the text, the second of the two meanings above.
- **Row 4** [G1]. A call that is not recursive is copied into the DFA, so it does not need the VM. All copies come from the one tree of the callee, after
  the resolver has rewritten it where it stands. `(?:(^a)(?1)&..)` on `aa` would lose its `^`, become `(a)(?1)` and answer (0,2); the truth is no match. A callee
  outside the operand (a `(?(DEFINE)..)`, a `.rxt` definition, which is inserted as a call) also hides its `&`, `\G` or `\b` from rows 3 to 8. A front end that
  parses a copy at each place, as a predicate hole can, meets no call. A recursive call, `(?:a&b)(?R)?`, cannot be written out, so its message gives no advice [H7]. The same holds for a call to a group
  that is not recursive itself but reaches one that is [U7b].
- **Row 7 is one refusal for two situations** [F6, F33, G14]. The record's text (operand-context, 2026-11-17): "in a filter operand, ANY piece that MIGHT look
  outside the matched text is a COMPILE ERROR"; the owner's words there: "any piece that might look outside is a compiler error". Why, in his words
  (operand-world): "There is no outside subject (unless we allow context, etc). That's its whole world." A piece that provably stays inside
  (`/x(?!ab)../`) is allowed by the language but not built. Telling them apart needs a reach computation, so the first build refuses both and says "not
  supported yet". Both quotations are about filters. For the LEFT operand core.md disagrees with itself (`/ab\b/ & /a.*/` a compile error,
  `/x(?!ab)../ & /x.*/` a program). **Open**: the predicate manager settles it (M-23).
- **Rows 9 to 11**: the construct is named before the captures, because `(a)\1` stays on the VM under `--no-captures`.
- **Rows 9 to 14 are one first-match table in select_engine.c** (`span_refusals[]`), asked right after the engine analyses [U7b]. Row 13 stands there and not in
  the island's exclusion list: by then no program with an `&` is left for that list. The `span` engine row is a row of `analyses[]`, not of the lookaround
  table: it is about the program, not about one lookaround.
- **A callout marked `once` with an `&` behind it** is refused earlier, by the callout pass in its own words; every other callout takes row 10 [U7b].
- **Row 13** [G7]: no engine hosts this, so "needs the VM" would be false. It has its own words, because today's say "a lookaround"; its advice is scoped to the `\b`, since a bare `(?aW)` in front would meet row 2.
- **Lookarounds BESIDE an `&`** (`a+(?=b)` before one, `(?<=x)` ahead of one) are admitted when the product row hosts them. r266 ran
  such mixes against libpcre2 with 0 differences.
- **An `&` INSIDE a lookaround**, `(?=a+&~aa)b` or `(?![ab]&~a).`, takes row 10 [H8]. Two helpers in ctxnode.c, `lang_charset` and `pcrec_look_product_body_ok`, decide while parsing
  whether a lookaround's body can be hosted. Both answer no for `A_BOOL`; an answer from the left operand alone would give a wrong result.

## The mechanism

**Tree.** `A_BOOL`: `l` is the left operand; `u.span` is a list of (polarity, body). `A & B & ~C` is one node with two filters.
Kind row: `KIND_ROW(A_BOOL, OWN, TRANSPARENT, NONE, NFA_ERASED_LOOK, BODY)` in `src/core/kindrow.def`.

**Record.** The tree check writes the compile attempt's earliest `A_BOOL` into the attempt's record (`Ctx.span`, NULL when there is none), with their
number (`Ctx.nbools`). Every later question, "is there an `&`?" and "at which offset?", reads that one field [G7]. The record names a node of the tree in hand, so a
pass that copies or drops nodes writes it again when it is done (`pcrec_span_record`, r298 F4). The derivation is the only one today: for `^(?:a&.)|b$` the later part is
plain `b$` and has no record. `pcrec_span_verify` compares record and tree behind the atomic discharge, on every compile with the package on.

**NFA.** The left operand's fragment between one START node and one TEST node per `A_BOOL`, each handling the whole filter list in one
payload edit [F14]. A pair per filter would intern up to k payloads at each crossing, about k² cells for k filters. A reverse build
swaps the two: START sits at the right edge, and each checker is the DFA of the reversed body.

**What a START or TEST node indexes** (ruling `entry-order`, main 2026-12-22). The checker entries of one owning node are made in one loop, in filter order, and
are contiguous in the entry list. `NState.chk` of the START and of the TEST names the FIRST of them; the count comes from the owner (`AstSpan.n`). So one node
pair reaches all k entries with no list of its own, and an entry's operand index is its distance from the first. Built by U7c.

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
  4 minimized with the row, 10 and 8 without (match-here 7 against 5 built). It runs only where something else (`\z`, `$`, a lookahead) has asked for
  that view [G5]. The row is kept: one walk, a smaller emitted table there.
- The ACCEPT assertion is part of U7c. Without it, the model does not see a TEST that keeps its member unless text follows the span [F17]. The C does [U7c]: its
  closure takes an accept with a member pending for a tentative one, which nothing resolves, so even `a&a` finds no match.

**What is not needed.** Every span member is gone before ACCEPT, so a machine with only span checkers has no tentative accept, no accept
distance, no priming row and no reverse phase switch. After minimization it is an ordinary DFA. No `abi` event: U7c moved no emitted byte.

**Cost of the payload edits** [U7c, r300]. A START or a TEST rebuilds its thread's payload in one walk, linear in the members pending plus the node's filters. One node with k filters is
linear in k (measured to 240). That is one copy of the node: r copies of a counted body ask for the same edits r² times, k · r² members in all, and no budget sees it, since the payloads
are stored once. So an edit already made is looked up (`pay_edit`, dfa.c): the 200 filters of `(?:a?&a*&a*..){r}` walk 800 members at any r, and what is left is the plain
closure: r² steps for one node, and K · r² lookups for K nodes in the body (K193 in known_issues.md; r305 B7F-3). The memo's size follows the step memo's rule (`idmap_room`): a
sixteenth of the elements the machine holds, payloads included, and 32,768 edits in any case. A program with more useful edits than that pays the walk for the rest; a fixed 32,768
cost 160 different lookaheads in a loop, 1.1 KB, five times the instructions (r305 B7F-1). Loops nested d deep, each with an `&`, keep up to d members pending on up to d threads in each of up to d states: cubic in d. The nesting limit of 250
binds first; there the five builds of one `span_check` program take 0.8 s together.

**Which code asks the wrong question** [F3, F4]:

| site | today | for a span |
|---|---|---|
| `prod_open` (dfa.c), `pr->upcoming \|= !cons` | every side that is not CONSUMED is UPCOMING | **change** to "is UPCOMING"; else a span-only machine gets reverse phases |
| `d->facts.resolves` (dfa.c) | copies that bit | right once `prod_open` is |
| `build_dfa_body`'s N_CHK case (dfa.c), `side == CHK_UPCOMING` sets `has_end` | a pending lookahead asks for the end-of-subject view | **leave**: a span does not ask for it [G5]; if it did, `(a+ & (aa)*)b` grows from 5/4 to 6/5 with the same answers |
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

The model runs the first row's four and WHOLE. It has no attempt machine; U7c's families cover that. `span_check` builds search, reverse, match-here and attempt; the retry
machine is the same lowering and has no family of its own [U7c].

### Anchors

`^ \A $ \Z \z` inside `&` mean the stretch's ends. The **resolver** is one pass over the tree. For each direction it knows whether what lies between a point
and the edge is empty, exactly one newline, or something else. For `$` and `\Z`, "exactly one newline" counts as empty, because PCRE2's `$` is true at the
end and before one final newline [F1, G8]; the newline is the one the definitions table gives `\Z`.

| anchor | what lies between it and its edge | result |
|---|---|---|
| any | empty on every path | the anchor becomes empty (`/^\d$/` becomes `\d`; `/a$\n?/` becomes `a\n?`) |
| any | something on every path | the piece becomes the empty class, pcrec's "never" (`/a^b/`, `/a\z\n/`) |
| any | empty on some paths only | refused, row 8 (`/(?:^a\|b)+/`, `/(?:a\|)^b/`) |

**Where the tree check and the resolver run** [F24, G2]: in `compile_driver`, after the composer hook and BEFORE the derivation hook. The hook list has two
members:

| hook | reads | so |
|---|---|---|
| the composer (`pcrec_rxt_compose`) | the caller's group count, group names and calls; it inserts `.rxt` definitions as groups with calls to them | the tree check must come after it, or it misses an inserted `&` and an inserted call |
| the derivation (`pcrec_derive_split_q`, only when a compound's later part is compiled) | every `^`, `\A` and `\G` outside a lookbehind, as the SUBJECT's start; it turns each into never and drops the arms that die | the resolver must come before it, or an operand's `^` becomes never too |

The witness is `^x|(?:^a&.)b$` on `cab`, truly (1,3): today `^x|ab$` is split, and the part for later starts would lose the operand's `a`. After the resolver no
operand holds an anchor or `\G`, so the derivation's `A_BOOL` arm can descend into the left operand safely. The other slots stay wrong for rev 1's reasons: after the
discharge, possessify would read a filter's `$` as the subject's; after engine selection, an inner `^` would count as a start anchor; after the first facts seal,
the second reports a moved fact.

**What counts as a path** [U7b]. The pass keeps one summary per node: which of empty, one newline and anything else its text can be. A loop's body stands for every
iteration, so on both sides of it any number of the other iterations may lie: `(?:^a){2}` is refused, although its second `^` alone is never. A body that is never
entered (`{0}`) has nothing to decide and its anchors just go. Text the tree does not spell (a backreference, a variable) can be all three. The summary sits in a
spare byte of every node; computing it again per level would be quadratic in the nesting.

**One pass only** [F38]: `/(?:a^|)^b/` is refused, although turning its first `^` into never would settle the second.

### Complement

`~B` flips TEST and the dead row; no complemented automaton is built. The conditions are on the checker, and they hold for `&` and `& ~` alike:

- B reads only the stretch: no `\G`, no lookaround, no `\b`, and no call that could bring one in (rows 4, 5 and 7) [F7, G1];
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

The first build answers every fact about the TEXT (widths, `nullable`, first and last sets, required runs) from the left operand alone. A fact about which constructs are PRESENT
(the kind mask, with its live-capture bit; the group offsets) comes from every operand [H2]: engine selection reads row 11 from that mask, and from the left operand alone
`\d+&(\d)\d*` would compile to a DFA that never sets group 1. Later, under [FACT-READS], when a reader asks:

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
| states, table machines | 32,000, or fewer when 2,000,000 entries / classes is less | simplify a filter | `this pattern needs more than N DFA states, and a pattern with '&' has no other engine; shorten a counted repeat, use fewer filters, or match the part without '&' in a pattern of its own`, N = the number that bound: the states need not be the `&`'s [r309 F6] |
| states, attempt machine (`^` outside the span) | 10,000 | `--max-dfa-states-goto=N` | today's text, with that option as the only advice |
| cells of the attempt machine, states x (byte classes + 24, 36 at the least) | 111,000 | `--max-attempt-dfa-cells=N` | `limits.md` 8.1's text; it is met before the next row's limit |
| emitted CODE | 500,000 bytes | `--max-emit-code-bytes=N` | today's text without `--unroll=1` |
| emitted C source | 1,000,000 bytes | `--max-emit-bytes=N` | today's text without `--unroll=1`, which is for the VM |
| subset elements | 48,000,000; 30,000,000 on the automatic route | `--max-subset-elems=N`; `--engine=dfa` or `--max-auto-dfa-elems=N` | the first: today's text without its "try --engine=vm" [G6]; the second: names its two options, where today the compile moves to the VM with a note |
| NFA states | 131,072 | `--max-nfa-states=N` | today's text |
| context sets; context atoms (`\b` and one-character lookarounds BESIDE the `&`) | 32; 16 | use fewer different ones | today's text without "try --engine=vm" |
| match-here states | 4,096 | nothing needed | none: that machine is optional and is left out |

**Which limit is met first** [G4, G15] depends on the shape:

- filters that count: the 32,000 states (`length <= 80` below);
- many byte classes: the source bytes. A 35-class pattern of 82,635 mandatory cells builds at 918,463 bytes; its next size, 164,430 cells, is refused at
  1,004,127 bytes, about 6 per cell, after the optional match-here machine was dropped. Wide machines ran up to 7.4 bytes per cell in r270's table;
- a `^` outside the span: the CODE bytes, since the attempt machine is code. `^(?:a|b)*a(?:a|b){10}c` builds with 350,914 bytes of code; `{11}` (4,097
  states by r270's trace) is refused at 690,888 (since walkfix by its cells, before a byte is written). Raising that limit alone meets the source limit next (1,100,773 bytes); raising both builds.

**Ordinary filter stacks** (`cells.py`: the model over pcrec's own byte classes; its counts equal pcrec's build trace exactly on 8 of 8
plain patterns, two in UTF-8). SEARCHED. Search machine as built / minimized; built cells count every mandatory machine and checker;
emitted cells are the minimized tables, the mandatory ones and the optional match-here. Full list: `out/rev2/stacks.txt`.

| program | search states | built cells | emitted cells | outcome |
|---|---|---|---|---|
| digits: 1..999, not `7..`, even | 30 / 8 | 280 | 100 | builds |
| word: starts `a`, not ending `ing`, not containing `foo` | 11 / 7 | 368 | 168 | builds |
| password: length 8..20, a digit, an upper | 566 / 418 | 2,784 | 2,280 | builds |
| the same and a lower | 9,064 / 7,389 | 46,370 | 38,385 | builds |
| line: `error`, `timeout`, not `debug` | 192 / 36 | 3,564 | 1,392 | builds |
| the same in UTF-8 | 448 / 57 | 15,410 | 4,255 | builds |
| `.{8,20}&.*\d.*&.*[A-Z].*`, bytes; UTF-8 [r300, pcrec's trace, built only] | 525; 8,909 | - | - | builds; builds |
| the same and `&.*[a-z].*` (row 4, the password with a lower), bytes; UTF-8 [r300] | 7,863; past 32,000 | - | - | builds; refused: states |
| line: length ≤ 40, `error`, not `debug` | 8,375 / 475 | 82,809 | 12,627 | builds |
| line: length ≤ 80, `error`, not `debug` | past 32,000 | - | - | refused: states |
| JSONL line, 2 / 3 / 4 field filters | 435 / 927 / 1,943 built | 24,080 / 53,382 / 114,580 | 20,076 / 51,212 / 122,944 | builds; 4 has 96,254 mandatory cells, near the source limit |
| `/.*/ & /a.{13}/`; `{14}`; `{15}` | 8,193; 16,385; past 32,000 | 24,714; 49,299; - | 135; 144; - | the last is refused |

- Small filters are tiny. Three or four ordinary ones reach tens of thousands of cells [F11].
- What multiplies: filters that count or remember unrelated things. The owner, 2026-12-05: "I'm less concerned with the edge cases meant to
  test it than I am with the size of really complicated dfa that is the result of many intersections and lookaround merges". Table rows 4,
  8 and 9 are that case, and in the census 8 of the 13 programs with four to six filters do not fit.
- The last row is a construction cost: 16 states after minimizing, 16,385 before. Plain `a.{15}` meets the same limit today and moves to the
  VM; under `&` it is refused.

**How a limit must reach the user** [F12]. Today's retry ladder in compile.c would try the VM, or deny the lookaround row and repeat. Both hide
the reason. For an attempt whose tree holds an `&`:

| site | today | with an `&` |
|---|---|---|
| `fit_sel1_eligible` (compile.c), read by the collapse, drop and size-decline rungs | excludes only `island_route` | **excludes a span too**, on the same line |
| `pcrec_look_product_bearing`, read by the cells charge, the lower bound, `fit_decline_product_applies` and the trace invariant | "a product lookaround is in the DFA" | **false when a span is present**: no budget, no early bound, no retry that denies the lookaround row |
| `ix_product` (the island's exclusion, select_engine.c) | returns the lookaround product's node, whose offset the message prints | a second exclusion row returns `Ctx.span`, with row 13's words [G7] |
| `dfa_way_out` (`refuse_list`, `refuse_states`) and `refuse_k7`'s own text | "try --engine=vm" | the advice comes from the row |
| `-fprefilter`'s refusal (select_engine.c) | "pass --engine=vm, or drop -fprefilter" | row 12 [G6] |
| `--emit-ir`'s refusal (compile.c) | "Pass --engine=vm for the VM program" | row 12; the island already has an arm of its own there [G6] |
| `refuse_look_cells` | "deny it with -fno-long-lookaround-dfa" | not reached |

So a lookaround beside an `&` is not budgeted either: it has lost its fallback. This is my reading of D213 and it replaces r266's six-reader split
with one rule. If the study brings a budget back, the first accessor is where it returns. All of these ask `Ctx.span`, so there is one record.

**Engine row** (U7b, since rows 9 to 13 need it). The lowering table gets a `span` row: DFA only, no deny flag, since turning it off could only mean refusing (D195).
`island_refuse` in select_engine.c is the pattern to copy, and limits.md §3.9¶4 its precedent in the contract.

**Bounds** [F15] (n = pattern nodes, k = filters, m = a filter's NFA states):

| walk | bound | what stops it |
|---|---|---|
| tree check, resolver | O(n): one summary per node bottom-up (empty / one newline / else), then one rewrite top-down, closing a loop on its body's stored summary; never a second visit, which is 2^depth when loops nest [G14] | parser limits |
| atomic discharge | as today, one more arm | its own |
| checker builds | two per filter (forward, reverse), up to 2^m states each | states, subset elements: a set's elements, and one for each cell of its table (states times byte classes) [r309 F2] |
| product states | exponential in (left operand positions times joint checker states): one state is an ordered list of threads, one per live start. `/.*/ & /a.{13}/` has 8,193 | states, entries |
| payload cells | about 2k per crossing and distinct joint state, stored once; the walks that make them again under a repeat are not in this number, the edit memo takes them [r300] | subset elements, for what is stored |

**Later VM route**, not in U7: at the left operand's exit, run each checker over the stretch and fail if it disagrees. Backtracking then offers
the next path, so "left decides" holds by construction. Trigger: the first wanted `&` program with a capture or backreference.

## The model

`checkers_model/span/` answers each case for WHOLE, SEARCHED and FIND-ALL in three arms:

1. **Definition**: a backtracking enumeration of the left operand's ends in PCRE order; filters judged by Python's `re.fullmatch`.
2. **Machine**: the rows above, in the forward, match-here, retry and reverse machines.
3. **libpcre2**: the left operand as a real pattern in a group; after the group a callout runs each filter, itself compiled by libpcre2, on the captured text,
   anchored at both ends. `NO_AUTO_POSSESS`, `NO_START_OPTIMIZE` and `NO_DOTSTAR_ANCHOR` are set [F18]; with default options `/.*/ & /b.*/` on `ab`
   reports no match instead of (1,2). The left operand's own anchors go through the resolver first, since libpcre2 would read them as the subject's.

**Arms 1 and 2 have one author and shared a bug** [F16]: both let an empty pass end a COUNTED loop. libpcre2 leaves only an unbounded one.
Only the third arm is independent. `run_all.sh` reproduces everything below (`out/rev2/`):

| family | programs | refused, row 8 | cases | machine wrong | libpcre2 differs |
|---|---|---|---|---|---|
| core: all pairs of 58 small patterns, `&` and `& ~` | 6,728 | 0 | 289,304 | 0 | 0 |
| ctx: in sequences, alternations, loops, chains, nested | 1,920 | 0 | 82,560 | 0 | 0 |
| anch: anchors in both operands | 5,120 | 1,176 | 169,592 | 0 | 0 |
| loop: counted loops with bodies that can be empty | 3,888 | 0 | 167,184 | 0 | 0 |
| nest: an `&` inside a filter | 2,000 | 0 | 86,000 | 0 | 0 |
| nl: newlines in subjects, `$ \Z \z` | 1,280 | 200 | 130,680 | 0 | 0 |
| call: calls in and into operands, each call given its own resolved copy | 4,050 | 960 | 132,870 | 0 | 0 |
| split: an outer `^` beside operands holding `^`, run as the two parts of a split | 1,428 | 0 | 61,404 | 0 | 0 |

The build refuses all of `nest` that cannot be flattened, and all of `call`; the model shows that the later forms are answerable.

| plant | family | wrong |
|---|---|---|
| the old loop rule | loop | 0 by the machine, **616 by libpcre2** |
| accepting discharges early | ctx | 30,503 |
| dead rows swapped | ctx | 25,749 |
| the reverse pair dropped | ctx | 5,318 |
| TEST keeps its member | ctx; core | 2,435; **0 of 289,304** |
| checker keyed by body; by body and polarity | ctx | 3,540; 292 |
| "some paths" read as every; as none | anch | 6,835; 16,626 |
| `$` read as the exact end | nl | 2,711 |
| a call reuses the callee as resolved where it stands [G1] | call | 10,902 |
| the derivation before the resolver [G2] | split | 14,306 |

r266's rules critic wrote a second machine from the text alone; its scripts are in `span/r266/`. Re-run here for five short seeds it gave 0
differences on 41,662 programs. That critic's C prototype (START and TEST in copies of nfa.c and dfa.c) gave 0 wrong of 303,813.

**What the model does not show**: its closure is not `clo_walk`; subjects are short; no attempt machine; UTF-8 only in r266's scripts and
`cells.py`; no case flags, since its tree, like pcrec's, records none [G3], so row 2 needs a test on the real parser; no outer `$` or `\z`, so [G2]'s witness runs
without its `$`; no plant for a callee outside the operand that holds an anchor. It judges the RULES. The build needs its own oracle run.

## The first writer: the optional package (D214)

The owner, 2026-12-21: "the syntax comes as an optional package of & ~ and whatever else is part of It" and "I'm almost certain that those are the
operators". The manager's choice under his item 4: this package is the ONLY writer. It is off by default, built with U7b, marked provisional until U7e documents it.

**What it means.** With the package on, `&` and `~` are operators in a pattern:

- `L & F & ~G`, tightest first: sequence, then `&`, then `|` (D196 item 2). `ab&cd|e` is `((ab)&(cd))|e`. Grouping is `(?:..)`.
- `~` stands only at the very start of an operand, before any flag written in it, and covers the whole operand: `\d+&~7\d*`. An unescaped `~` anywhere else, and an empty operand (`a&`, `&b`), are refused,
  which keeps both meanings open. `\&`, `\~`, `[&~]` and `\Q&~\E` are the plain characters, as today.
- An operand starts under the pattern's default flags; row 2 covers the rest. A bare flag written in an operand lasts to the end of the enclosing group, as in PCRE, not to the end of
  the operand [H3]: `a&(?i)b|c` finds `C`, and `a&(?i)b&c` meets row 2 at its second `&`. The bracketed form above shows grouping only, not flags. Spaces are characters; a `(?x)` around an `&` meets row 2 like any other flag.

**How it is enabled.** By its module name, `--features classes,modifiers,bool-ops`, in the library's `features` member and in a `.rxt` file's features line.
`all` and the named sets leave it out. The nearest precedent is `--allow-code`: its rows carry `RF_INVOKER_ONLY`, and `invoker_only_mask()` in enabled.c takes those
modules out of `all` and the named sets. That flag cannot be reused, because it also refuses the name in every features text. So the registry gets one more
row flag, "by name only", read at the same two places. Two consequences, both U7b's:

- today `--features all,bool-ops` is refused (`unknown module 'all'`: `all` cannot stand in a list), so a user of everything would have to spell every module. U7b
  lets `all` and a named set be list members;
- every other module's construct is refused by name when the module is off. Here "off" means a plain character. The registry row needs a value that says so, and
  `registry_check` its arm.

**Off = nothing changes.** The parser tests the package's bit before it treats `&` or `~` specially. Test: `a&b`, `a~b`, `~a`, `&`, `[a&&b]` and the whole corpus give
byte-identical artifacts before and after U7b, under `none`, `std1` and `all`; the first four match their own text.

**What else belongs to it** (D196 addendum 1's family). PROPOSED; the owner has said only "whatever else is part of it":

| member | proposal |
|---|---|
| `&`, unary `~`, and-not as `A & ~B` | in, first build |
| `&!`, a second spelling of and-not | out: D214 reads `~` as the general complement |
| or-not `A \| ~B` | out of the first build: its right side is a bare complement, the question below |
| exclusive or | a tool, not syntax (D196 addendum 2) |
| set operations inside `[..]` | not here: [CLASS-SETOPS], which PCRE2 spells `(?[..])` |

**A bare `~B`, with nothing to its left, is refused (row 1).** It has no left operand to say how much text to take, and the predicate language rules the same ("filter-only").
Allowing it would mean choosing one. With "any text, longest first" as the left side, `~foo` finds all of `foobar`, but on `foo` it finds `fo`, because the stretch `foo` is
rejected and the next shorter one passes; with "shortest first" it finds the empty text at 0 every time (`named.txt`, libpcre2 agreeing). **OWNER question `bare-complement`**: refuse
it always, or let it mean one of these? Refusing now closes no door.

The **predicate front end** comes later and builds the same node.

## Build units, in landing order

Through U7d every artifact stays byte-identical while the package is off. Each unit gets a code round before landing. Build go: D222. The census's
STOP and the condition of its reach half are both met (D219, D217).

| unit | content | gate and tests | plants (each must go red) |
|---|---|---|---|
| **U7a** refactors, answer-identical | the list below | byte identity over the corpus, both arms of `-fno-long-lookaround-dfa`; product_check's COUNTS unchanged (its source must change) [F26]; every refusal in dfa.c's `decline_kinds[]` prints the same text before and after, one witness per row [G9] | a changed word in one refusal text |
| **U7b** the package, the kind, every non-size refusal | the module `bool-ops`: its registry rows, the by-name flag, `all` in a list; parsing `&` and `~`, rows 1 and 2; `A_BOOL`, its kind row, `pcrec_ast_visit`'s arm; tree check, `Ctx.span` and resolver, before the derivation; every kind-switch arm: text facts from the left operand, construct facts from every operand, "no" in the two helpers of ctxnode.c; `pcrec_ph_node`; the `attempt-look` arm; the `span` engine row without its size half; rows 3-13; row 14, which stops every program that passes them [G12]; the provisional line in the spec | the off test above, and `--features all` compiles `a&b` as text; `make strict` finds missing arms (83 kind switches, none with a default; 91 arms were written) [U7b]; a review list of the 165 `==`/`!=` kind tests in 28 files, one word each [F27]; one test per refusal row, comparing the TEXT; for row 2 also `(?i)(?:(?-i)a.&ab)` [H1], and `(*UCP)\w+&~\d+` not refused by it [H6]; rows 9, 10 and 11 with the construct in a filter, `\d+&(\d)\d*` for row 11 [H2]; `(?=a+&~aa)b` and `(?![ab]&~a).` for row 10 [H8]; row 4 with and without its advice [H7]; `a&(?i)b\|c`: the letter `c` is parsed caseless [H3]; no refusal of an `&` program contains `--engine=vm` [G6]; a resolver table test; 250 nested loops compile in time linear in the pattern | `all` enables the package; `&` special while off; the flag test removed (`(?i)(?:[abAB]{2}&~ab)` and `(?i)(?:(?-i)a.&ab)` both meet row 14, not row 2); only its comparison at the start of the first operand removed (the second does) [H1]; the kind mask read from the left operand (`\d+&(\d)\d*`) [H2]; the call row removed (`(?:(^a)(?1)&..)`); the resolver after the derivation (`^x\|(?:^a&.)b$`); "some paths" called "every"; `$` before a newline called never; the resolver after the discharge; the discharge ignoring TEST (`(?>\d+)&^\d$` must be refused naming the group); a PATH reader seeing nothing (`(?>a+)(?:a&a)b`, same) |
| **U7c** the span rows | `CHK_SPAN`, START and TEST, the `chk_resolve` line with its end-of-subject row and both assertions, filter bodies in `checker_build`, every machine. Row 14 still stops the compile; tests build the machines in process, as product_check does | `span_check` (below); state pins (below); a span-only machine reads unprimed, no distances, no resolve phase | two filters of one node share an entry (read from the entry list) [G9]; accepting discharges early; dead rows swapped; TEST keeps its member (`(a+&(?:aa)*)b`): expect the ACCEPT assertion by name; the same with the assertion removed: expect wrong answers [G9]; the reverse pair dropped; `prod_open` left two-way: expect the resolve-phase check, no answer moves; an erased checker accepted (a tree put in through the compose hook, body `(?>a\|ab)`) |
| **U7d** size, emission | the conditions of r300, listed under this table; row 14 removed; the accessors' use; the ladder exclusion; limit messages; tuning.md §2.32's hunk, since `--list-axes` prints the new row [F36]; emitted C end to end | **the emitted C against libpcre2's callout oracle**, `span_check`'s families; a D27 author's cases from core.md's printed lines, in package syntax; `census_programs.tsv`'s 18 answers; `a&(?i)b\|c` finds `C` [H3]; one test per limit, one of them behind a `^`; no `memo=hit` on a span build, with a witness whose first attempt is over the source limit, since only a retry can hit [G9]; a lookbehind beside an `&` past 16,384 cells still builds | overflow falling to a VM artifact; a refusal saying `--engine=vm`, `--unroll=1` or `-fno-long-lookaround-dfa`; the ladder exclusion removed; the memo bypass narrowed |
| **U7e** the package made public | the "provisional" mark removed; the pages below; the final spelling, if the owner changes it | the pages' examples run; `--explain '&'` and `--explain '~'` print their rows (today "no construct matches", as for every single character) [r300 F14] | per page |

**Conditions on U7d** [r300 F7, F10 to F13]:

- **Routes counted.** The end-to-end run counts the emitted stamps and fails on a zero for `rev-end`, `cover`, `landmark-walk`, `compound`, `ITER_RETRY "retry"` and a size retry. A sample of 79 programs of
  `span_check`'s families took none of rev-end, landmark-walk or compound. Programs that do: `(?:[ab]+&~.*ab.*)$` (also any `(?:P)\z`), `\w+@(?:\w+&~.*ar.*)`, `^c|(?:[ab]+&~.*ab.*)$`; for the size retry
  `@(?:[a-z0-9 ]*&..)` with seven word filters.
- **Pages in the same change** (D80): pattern_language.md §7.13 ("every pattern that uses one of its operators is refused" and the `'&' is not built yet` row), and limits.md §3.3.3, §3.3.4a, §3.9 and §8.4 where they
  say an overflow falls back to the VM.
- **Tests that name row 14.** `span_check` demands its text of every program, so every family goes red until that is removed; sabotage row S4951 loses its anchor.
- **`--warn-emit-bytes`' advice.** It names the unroll factor, which does nothing for an `&`.
- **The dead find-all retry.** `.*&..` emits a retry machine that can never find anything when a filter rejects the empty text: 178,137 bytes of C against 134,853 for `.+&..`. Only "can report an empty match" has to
  change (no, when an `&` filter cannot be empty or an `&~` filter can); `nullable` stays, the UTF-8 start gate reads it [F28]. In U7d or after it.
- **Memory of many filters.** `a(?:b` + `&~.*a.{12}` 320 times + `)` holds 616 MB for 18 KB of C, 640 filters under `--engine=dfa` 1,228 MB: each checker's scratch build stays in the attempt's arena. Measured again once
  such a program can be reached; an arena scope closed after the tables are copied is the lead, not tried.
- **UTF-8 in the limit tests.** One witness: the password program with a lower, built in bytes and refused in UTF-8 (the size table). No other limit is asked for (D219).
- **`pcrec_checker_bearing` gets its first reader**, and its `&` clause a plant.

**As built** [U7d], in the order above:

- Routes: `emit-slice` and `emit-full` count ten stamps and are red on a zero. The family `route` holds the programs that take the rare ones.
- `span_check` asks that every program compiles. S4951 is deleted.
- `--warn-emit-bytes` on any DFA artifact says the size is tables and names no unroll factor, with or without an `&`.
- The dead retry machine: `reports_empty` reads the filters. `.*&..` and `.+&..` now give the same 15,720 bytes. `nullable` is still the left operand's.
- Memory: a checker's scratch build is released once its tables are copied. 320 filters 616 to 59 MB, 640 filters 1,228 to 111 MB. The time is unchanged (1.9 s and 3.9 s):
  equal filters are each built again. Not done: one machine for equal filters.
- UTF-8: the password program is in `limits.tsv`, built in bytes and refused in UTF-8.
- `pcrec_checker_bearing` is read where the machines are final: a program with checkers on an attempt that says it has none is an internal error (plant S5091).
- A pattern with an `&` that overflows is refused from the same table as every other DFA cap, `decline_kinds[]`, by a third advice column. No text names the VM.
- The spec-first author the U7d row asks for is lane andd27 (2026-12-23, `docs/dev/reviews/2026-12-23-r309-bool7d-code/andd27_REPORT.md`). The cases
  are in the tree as `tests/bool_ops_d27/`, `make test-bool-ops-d27` [r309 F13].
- A checker's table is charged to the subset elements, one per cell. Before that, filters over many byte classes were bounded by nothing: `.*` beside
  128 filters `&~(?:W){200}`, W the 62 letters and digits written in a row, held 963 MB; it is refused now at 129 MB [r309 F2].
- A called group too large to be copied to its calls is refused with the advice to write it out where it is called, not as something that needs the VM [r309 F3].
- Refusals name the definition they are about, and rows 1, 4 and 10 give only advice that works where it is given (r298 F6, F10, F11). Flattening a chain of chains is linear (r300).
- r298 F13, an exact mark in `landmark_ctx` that a filter or a `(?!b)` narrows: left as it is and stated at the field (src/facts/facts.h); no reader but a trace.

**Pins** [F17] (search, built/minimized; reverse): `(a+ & (aa)*)b` 5/4, 4/4; `a+ & ~a` 3/3, 3/3. The first moves under "TEST keeps its member", "accepting discharges
early" and "the reverse pair dropped"; the second under "dead rows swapped". Rev 0's pin (`/^a|b/ & /./`, 2 states) is the same under every plant and guards only
the resolver.

**`span_check`** [F19, F20, F22, G9]: its own program, not product_check, which runs its cases one at a time and twice.
- Jobs in parallel with a serial control: the full run compares the lines of `JOBS=1` and `JOBS=n`. One count line per family (programs, refused, cases, matches), each
  pinned. A worker that exits non-zero, or a missing count line, is red. A small slice in `make test`, the full run opt-in.
- Families: the model's core, ctx, anch, loop, nl and split, plus UTF-8 letters; a `^` or `\G` before the span and a `$` or `\z` after it; lookarounds beside it; `&` over
  alternations. `nest` and `call` go to the refusal tests, except the chains that flatten.
- Which arm judges what: **libpcre2** judges the left operand as a pattern and each filter through the callout, anchored at both ends, with the three options off; its own
  control is `/.*/ & /b.*/` on `ab` = (1,2). It cannot judge an anchor in the left operand on its own, since that goes through the resolver on its side too; there the
  **definition** arm judges, in Python: ends by position, filters by `re.fullmatch`. `span_check` reads both arms' answers from a file the model writes.
- U7c runs the machines against these answers; U7d runs the emitted C against the same ones.
- WHOLE is asked as `(?:P)\z`.
- [r300] `named` also holds four cells the sabotage rows need, two of them with a lookahead pending on each side of the span; `pins` the states of `a+&a` and of a repeated lookahead, and what the payload edits walk and keep.
- As built [U7c]: 11 families, 26,781 programs, 1,064,926 cases in the full run, 0 wrong; the counts of the model's six families equal the model's. The end-of-subject row has a pin of its
  own, `(?:[ab]+&~.*ab)\z`, 15/4 (10/8 without the row), since no answer shows it.

**Named cells carried from checkers.md's U7 row**: the `^` lines of the semantics table; `/(?<=ab)c${/^x/ & /x/}/` SEARCHED `abcx` = (2,4), written `(?<=ab)c(?:^x&x)`; `^x|(?:^a&.)b$` on `cab` = (1,3) [G2]. The resolver runs before engine
selection, so the `attempt-look` helper meets no inner `^`; its arm skips the node and the cell pins that.

### Answer-identical refactors (U7a; for the go's briefing, D191 add. 2)

1. `PcrecChk` holds its body and its (owning node, operand index); `chk_find` keys on that pair.
2. A role on the `N_CHK` node: START, TEST, or today's crossing.
3. `prod_open` asks for the UPCOMING side by name; `reach_agree` with it.
4. Two accessors: "bears any checker" and "bears a budgeted lookaround product". Equal today. U7b derives the first's span half from `Ctx.span`.
5. The overflow advice comes from the row, not from `dfa_way_out`'s two-way choice.

Sabotage rows are anchored in code this moves; the builder re-anchors each by site: `nfa_chk`, `nfa_look`, `pcrec_nfa_side_reach`, `checker_build`, `look_lb_pass`, `pcrec_build_min_dfa`,
the `ix_product` exclusion; in U7c also `chk_resolve`, `resolve_into` and the marked pair [F26].

**Register rows** (docs/dev/guide/architecture.md) [F24, F34]: row 5 (kind defaults) is TAKEN in U7b, per pass, wherever the new arm would restate a leaf list, `pcrec_ph_node` switching on TEXT
included; row 4 (measure library) and row 23 (run builders) are DECLINED: facts from the left operand add no width rule and no run builder. They join when a reader asks for intersected facts.
The other rows U7b's code meets (r298 F12):
- row 3 (refusal table): its event, the next force flag, did not fire. `tree_rows[]` (span.c) and `span_refusals[]` (select_engine.c) are the first-match shape it wants for `prefilter_decision`, to copy when it does.
- row 19 (one first-row walker): TAKEN, `span_refusals[]` walks on `PCREC_FIRST_ROW_OR_NONE`. `tree_rows[]` is asked per node and answered per program, so it has no walk of that form.
- row 46 (REACH from the declared tables): NOT TAKEN; both tables are reached through `refusals.tsv`, which has a case for every row, and none of its three events fired.
- row 55 (one per-group record): its event is [GROUP-DEMAND]'s build. The tree check's `group[]` and `spanned[]` are two more private per-group arrays for its list.

### The partial-anchor unit (later) [F39]

Trigger: a wanted program refused by row 6 or 8. Its shape is known and needs no separate PEEK mechanism: an anchor is a span member under the same rows. `^` is a member
added at START, dropped by the first character, tested where `^` stands. `\z` is a member with the empty language and `$` one with the language "at most one final newline" [G16]; each is added where it stands and
judged at TEST. Reverse builds swap them. r266's `my2.py` gave 0 differences on 17,504 programs against its own definition; its `fuzz2.py`, re-run in rev 1 for one seed,
gave 0 on 8,681. Both read `$` as the exact end, so they are evidence for `^` and `\z` only. libpcre2 cannot judge these, and state counts are unmeasured. The `^` member is read
without being discharged, which is what checkers.md §7.5 needs, so whichever lands first builds that read for both.

## The fail-fast census (before U7a): run 2026-12-21, STOP

It asks: do enough real programs work in the first build, at a size that fits? D191 add. 2: a unit stopped at its census lands none of its refactors, hence "before U7a" [F31].
**Enough work (23 of 38); too many of the large ones do not fit (8 of 13).** The limits and verdict rows of both halves and the lists of the size half
were frozen before the size half ran; three lines of the reach list were added after it [H10], and they move no verdict.

### The reach half: counted

`census_programs.tsv` lists every `&`/`~` program of core.md and library.md at commit fa1bd61f6 with no label, capture,
group question or count: one line per (program, definitions, file options), with its verdict, its refusal row and its hand translation [G11, H10]. Left out by line: six that core.md itself
calls compile errors (565, 2196, 2257, 2571, 2974, 3449) and one that tests a constant (1841).

**23 of 38 work; 15 (39%) are refused**: 11 by row 2, 2 by row 9 (a cut), 1 by row 1, 1 by row 10 (a backreference). 18 working ones have an expected
SEARCHED answer and give it in all three arms (`cells.py programs`): 17 printed, and core.md 2556, whose printed answers are WHOLE ones only and whose text says "nothing" [H13].

**A hand translation** respells each piece in the package's syntax and keeps the program's structure and flags [H11]. It moves no flag from around an `&` into it and restructures nothing. How the
doubtful cases are read: a file-level case option is a default, not a flag around the `&` (2 programs, work); where such an option covers the outer text but not the inserted `&`, it is written on
that text (core.md 2810, works); a filter that is itself a chain is flattened (1, works).

So "refused" is not "cannot be had". Five of the eleven row 2 programs (core.md 2568, 2570, 2808, 2813, 2814) give their printed answer today with the flag written inside, as the message advises;
2567 and 2809 do not. The row 1 program (2069) works when restructured, as `(?:(?:\d;)*&~(?:\d|;)*7(?:\d|;)*)\d;`.

Its rule, and what it gave:

| outcome | verdict | why this number | reached? |
|---|---|---|---|
| fewer than 10 programs work | **STOP**: the client needs labels first | goal 3 needs a set the bench can draw on; below 10 one family of examples decides it | no: 23 |
| more than half refused | **STOP**: lift the largest reason first | a feature that says no more often than yes is not the first build | no: 39%; it would take 5 more of the 38 |
| otherwise | **GO, with this condition: U7a does not start until M-23 is answered or the owner accepts row 2 as refused in the first build** [G10] (MET: D217, 2026-12-22) | row 2 is 11 of the 15 refusals | **yes** |

### The size half: run

| term | value |
|---|---|
| group `three` | the 20 three-filter stacks of `census_family.txt` |
| group `many` | 13 programs of the same file: ten of 4 to 6 filters, and JSONL lines with 4, 5 and 6 field filters |
| reported, no verdict | JSONL 2, 3, 7, 8 and the UTF-8 lines |
| mode, instrument | SEARCHED; `cells.py`, `calib` run first |
| "over" | a mandatory machine past 32,000 states or 2,000,000 entries, or more than 135,000 MANDATORY emitted cells [G15]. 135,000 is 1,000,000 bytes at 7.4 bytes per cell, the highest rate seen on wide machines; at 6 it would be about 167,000, so a program between the two may still build. The cells are printed, so another number can be applied |

**Result** [H4]: **`three` 3 of 20 over, `many` 8 of 13 over.** Outputs: `out/rev3/calib.txt` and `census.txt`, as printed by the script and list at d769ccabd; `cells.py tally` counts them [H12].

**Verdict**, first row that matches:

| outcome | verdict | why this number | what was found |
|---|---|---|---|
| `calib` differs, or a listed program cannot be read | none: repair and re-run | the counts would mean nothing | no: 0 of 8 differ, all 39 programs were read and finished. A run that does not finish counts as this row [H12] |
| 5 or more of the 20 `three` are over | **STOP** until [DFA-WIDE-STATES] reports | three filters are the ordinary use; one refusal in four breaks goal 3 | no: 3. Five lines count to 30 or more [H9]; `{4,63}`, `{32}\|{40}` and `{1,100}` pass 32,000 states, `\w{1,31}` and `{12,64}` fit |
| 7 or more of the 13 `many` are over | **STOP**, the same | the owner's worry is "the result of many intersections"; if most such programs do not fit, the study must come first | **yes: 8.** Six of the ten written stacks pass 32,000 states; JSONL 5 and 6 need 222,629 and 463,129 mandatory cells. JSONL 4 fits (96,254) |
| 2 to 4 of `three`, or 4 to 6 of `many` are over | **GO, with a condition**: the go request lists them, and U7d's limit message is tested on one of each kind | below a stop, but a user will meet it | not reached; `three` alone would be here |
| otherwise | **GO** on size | | no |

So U7a waits for the study. The reach half's condition holds as well, whatever the size half says.

**An observation made AFTER the data; it is no part of the rule.** The 9 programs refused for states (3 `three`, 6 `many`) are refused for one machine only, the leftmost search. Each has a filter that
fixes or caps the length (32 or 40 characters; 3 to 30; up to 1 to 200). Their match-here machines stay small beside it: at most 8,649 states built and 2,793 minimized, though two of
the nine (8,649 and 4,542) are past today's 4,096 for that optional machine. JSONL 5 and 6 are another kind: every machine is under 32,000 states, and the emitted size refuses them. JSONL 8, reported
without a verdict, passes 32,000 states with no length filter, and its match-here machine is large too (17,473). So there are two questions, not one: larger tables, which the study
looks at, and **whether the search can run without the leftmost-search machine**, which is a question for this design. Neither is answered here.

**Not blind**: the reach half was counted before this rule's reasons were written, and the critics of r266, r270 and r272 ran stacks of their own; r272's, similar to the listed ones, predicted 7 `many` over just before the run. The 20
and the ten were written without running them; the stacks in "Size and limits" are deliberately not among them, except JSONL 4.

## What the neighbours reuse

- **[LOOK-MERGE]** folds `(?=M)N` into one body position by position. When both sides have one fixed length, `M & N` is that fold and `M & ~N` its difference. Trigger: LOOK-MERGE's build.
- **[POSTFACT]**: `$x ~ B` is ruled a SEARCH (D193 add. 3), so it reuses the checker builder on `any B any`, not on B [F37]. On a whole match it can become an `&` only where rejection may make the search try another path; a post-match test judges the one reported.
- **`h: S`**, a label test, is this pair with START at the label's open and TEST at its close, when the text is only required to match S. A verdict read later is checkers.md §7.5's unit.

**Architecture note** [F34]. Sites of checkers_arch.md this touches: S1-S3, S6 (the `span` row; the two body tests in ctxnode.c), S7 (the engine verdict), S8 (nfa.c), S9, S12, S14 (the erased bit), S19-S21, S27 (the island's exclusion), S32 (the visitor). The parser is a second writer beside S24's front end, and the order of the tree hooks (compile.c) is not a site of the map; nothing else is outside it: atomic.c is already in S20. One departure: S23 gives a product row a deny, and this row has none (D195).

**Pages** (D80; U7d takes the ones its conditions name). U7b, because a user can then reach the package: a line marked provisional in pattern_language.md; cli.md §1.17 (`all` in a list, the by-name module);
registry.md; pcre2_compliance.md's generated index; `lib/pcrec.h`. U7e: pattern_language.md in full; limits.md §3.3.3, §3.3.4a (its "never refuses a compile by itself" stays true
only because `&` is not budgeted), §3.9 and §8.4, each where it says an overflow falls back to the VM; match_api.md §6.3.3 and §8.2; cli.md §1.13, §1.15 and §2.10; ir_listing.md §1;
tuning.md §2.5, §2.11, §2.32 (U7d) and §2.57 [G14]. `--count-groups` stops before engine selection, on the argument that nothing after it refuses; rows 9 to 13 do, so it would count the
groups of a program the compile refuses. **Decided** [U7b]: a program with an `&` takes the later stop, after engine selection, so rows 9, 10 and 14 are asked there
(12 and 13 cannot arise under that query's fixed options and byte encoding). Row 11 is the stated exception (cli.md §2.13): captures are off for the query. The
registry readers: the `built` column says `unbuilt` for both rows while row 14 stands, off the same constant as the refusal. [U7d]: `built`.

## Questions open

- **bare-complement**: ANSWERED, stays refused (D218); the message shows `(?s:.*)&~B`.
- **package-members**: ANSWERED, as proposed: `A&B` and `A&~B` only, `~` covers its whole operand (D218).
- **left-operand lookarounds** and **case flag around `&`** (predicate manager, M-23). Refused by name until settled; the second is also the condition of the census's reach half, which the owner can lift.
- **span-size-limit**: ANSWERED, no limit of its own; the general limits only (D219).
- **search-without-the-wide-machine** (this design, after the study): can SEARCHED run without the leftmost-search machine when only that one is too large? See the census's observation.

## Standing questions (docs/design/CLAUDE.md)

1. **Measurement regime.** State and cell counts are deterministic; box and compiler do not matter. No timing was taken, so nothing here says how fast a large table runs: that is [DFA-WIDE-STATES]. The bytes-per-cell numbers are from about a dozen pcrec compiles and would move with the emitter.
2. **Independent control.** libpcre2 is the only arm that shares no author with the machine, and it goes through the resolver for a left operand's anchors; there the definition arm, which reads them by position, is the control. `cells.py` is checked against pcrec's own build trace. Each driver prints its population, and every plant is run, including one that is expected to show nothing.
3. **What moves on regeneration.** Nothing: no table, stamp or pin is generated. U7c's state pins are test constants. The census's lists are frozen by this file's commit; `census_programs.tsv` names the commit its line numbers belong to.
