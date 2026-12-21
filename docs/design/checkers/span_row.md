# The exact-span row: `A & B` and `A & ~B` ([CHECKERS] unit U7): design

Rev 0, 2026-12-21, lane u7design, tree 2c26df114. Design only; no build go. The base design is checkers.md §1.3,
§2.1, §3.1-3.4 and its U7 row; this file re-reads them against the code U2 and U3 built and splits the unit.
`A_BOOL`, `CHK_SPAN` and `&` are placeholder names. Words used here: the **host** is the left operand, which consumes
the text; an **operand** is anything to its right, which only judges; the **stretch** is the text the host matched.

## Goals

In priority order:

1. **Exact answers.** Whoever writes `&` gets D196's semantics in every match mode. Measure: 0 differences from the
   independent oracle over the enumerated families below, in the emitted code.
2. **Nothing moves for everyone else.** Measure: the default corpus is byte-identical at every step up to the first writer.
3. **One mechanism.** The span row is rows and one node role added to the built checker product, not a second product.
   Measure: no new emitted table or loop; new code only where "Build units" says.
4. **A clean no.** Any program the DFA cannot host is refused at compile time with the reason and the way out, never
   answered differently and never sent to an engine that cannot run it.

Non-goals: speed work on the row (D212 add. 1 holds optimizations), the VM route, captures or labels in operands,
the surface spelling, equivalence tools.

## What the 2026-12-01 sketch says that today's code changes

| sketch (checkers.md) | today | this design |
|---|---|---|
| Complement is limited to bounded bodies (cond_family §4's wording) | checkers_arch.md already separates them: a negative LOOKAROUND needs a bound, "a written `~` over the exact span has no bound" (r121 F13) | no bound. See "Complement" |
| §3.1: a checker entry is keyed by its `A_LOOK`; polarity and side live on the list entry | built so (`PcrecChk.look`, `chk_find`) | the entry gets its own body and a source pointer, because one `&` node can own several checkers |
| §3.1: "an `N_CHK` pair" | `N_CHK` has one role; `ChkSide` is CONSUMED / UPCOMING | a third side, `CHK_SPAN`, and a START / TEST role on the node |
| §3.4: START and TEST rows | `chk_resolve[2][3]` holds only the lookaround rows; its comment reserves the place | a span line in the same table ("The rows") |
| §1.3: host anchors are PEEK members; anchor-only operands use stretch views | `checker_build` refuses every anchor and view | anchors are RESOLVED before lowering; PEEK becomes a later unit for the few that cannot be |
| §1.3: `chk[2]` plus a truth table `fn`, `eval_at`, a closure field | no client for XOR, `eval_at` or the closure | a list of (polarity, body); a chain is a conjunction. The other fields come with their clients (D77) |
| Binding checks: kindrow, `pcrec_ph_node`, possessify's PATH readers, the attempt-look helper | also needed: the atomic discharge | "The first path is not enough" below |
| §3.7: an overflow declines to the old artifact | right for a lookaround | `&` has no old artifact, so it is a refusal ("Size") |
| `case A_LOOK` 76 times in 28 files | 85 lines in 29 files: `grep -rnE "case A_LOOK" src \| wc -l`, `grep -rlE "case A_LOOK" src \| wc -l` | U7b visits all of them |

## Semantics

**The match order is ruled; there is no open question.** D196 item 1 (Frank 2026-11-12): "**Asymmetric.** The left
operand keeps PCRE's priority order (first alternative wins, greedy prefers longer, lazy shorter); the right operand
only FILTERS which of its ends are admitted. The match reported is the leftmost start, then the left operand's
first-preferred end the right operand accepts exactly." And join-order (2026-11-17): "join-order: left side decides."

So the host's paths are tried in PCRE's order and the first whose stretch passes every operand wins. If none passes at a
start, the search moves to the next start. Results below come from the model, not by hand (`checkers_model/span/out/named.txt`):

| program | subject | WHOLE | SEARCHED | FIND-ALL |
|---|---|---|---|---|
| `/a+/ & /(?:aa)*/` greedy host | `aaaaa` | fails | (0,4) | (0,4) |
| `/a+?/ & /(?:aa)*/` lazy host | `aaaaa` | fails | (0,2) | (0,2) (2,4) |
| `/a\|ab\|abb/ & ~/a/` first alternative rejected | `abb` | holds | (0,2) | (0,2) |
| `/.+/ & /a.*/` start moves on | `bab` | fails | (1,3) | (1,3) |
| `/a*/ & ~/a/` empty stretches | `ab` | fails | (0,0) | (0,0) (1,1) (2,2) |
| `/^a\|b/ & /./` | `b` | holds | (0,1) | (0,1) |
| `/(?:${/^a/ & /./})+/` | `aa` | holds | (0,2) | (0,2) |
| `/(?:${/^a\|b/ & /./}b)+ & /.+/` nested spans | `abab` | holds | (0,4) | (0,4) |
| `/x${/a$/ & /a/}y/` | `xay` | holds | (0,3) | (0,3) |
| `/\d+/ & /^\d$/` | `a12 1` | fails | (1,2) | (1,2) (2,3) (4,5) |
| `/\d+/ & ~/7\d*/` | `7 12 77 37` | fails | (2,4) | (2,4) (8,10) |

Those of these lines that core.md prints agree with it. `/a*/ & ~/a/` on `ab` is worth a look: the host's first choice
at 0 is `a`, which the operand rejects, so the empty stretch at 0 is the match.

An operand matches the stretch as if it were the whole text (core/filters/and), so its own preference order never
matters: only its language does.

## The mechanism

**Tree.** `A_BOOL`: `l` is the host; `u.bool` is a list of (polarity, body). `A & B & ~C` is one node with two operands.
Kind row as the sketch proposed: `KIND_ROW(A_BOOL, OWN, TRANSPARENT, NONE, NFA_ERASED_LOOK, BODY)`.

**NFA.** The host's fragment between a START node and a TEST node, one pair per operand. A reverse build swaps them:
START sits at the host's right edge, and the checker is the DFA of the reversed body.

**State.** An operand is a per-thread member (checker, checker state) in the interned payload that U2 built for
upcoming obligations. Threads with different members stay distinct, in priority order. That is what lets a rejected
first path fall through to the next one.

**The rows** (the span line of `chk_resolve`):

| event | `&` (holds if in) | `& ~` (holds if out) |
|---|---|---|
| START | add the checker's start state, then apply the rows below | same |
| checker state accepting, not at TEST | keep | keep |
| checker state dead (no accept reachable) | the thread dies | drop the member: it can no longer fail |
| TEST, member present | pass and drop if accepting, else die | pass and drop if not accepting, else die |
| TEST, member absent | cannot occur | pass (dropped earlier) |
| ACCEPT with a span member pending | cannot occur: assert | same |

This differs from the lookahead rows in one place: an accepting state decides nothing before TEST. A lookahead
discharges there. Sharing that row is the most likely mistake, and the model's plant for it gives 30,503 wrong cells of 82,560.

**What is not needed.** Every span member is gone at TEST, before ACCEPT. A machine with only span checkers therefore has
no tentative accept, no accept distance, no priming row and no reverse phase switch. After minimization it is an ordinary
DFA, and today's emitters should print it unchanged. I expect no `abi` event from the mechanism; U7c's gate checks that.
Code that asks "does this NFA have checkers?" to mean "does it need priming or distances?" must ask about sides instead
(the machine-fact record, `prime_build`, the memo bypass, kset.c's frontier).

**Where it applies.** The match-here, search, reverse, find-all retry and whole-match builds all take the pair through the
one closure walk. The model runs all five.

### Anchors in an operand or a host

`^`, `\A`, `$`, `\z`, `\Z` inside `&` mean the stretch's ends (core/filters/and). Before lowering, a small walk asks of each
anchor whether it sits at that edge on every path, on none, or on some:

- **every path**: it is always true, so it becomes empty (`/^\d$/` becomes `\d`);
- **no path**: it can never hold, so that piece becomes never (`/a^b/`);
- **some paths**: `/(?:^a|b)+/` or `/(?:a|)^b/`. Refused at first ("an anchor that is at the edge on only some paths").

With the first two, the checker builder never meets an anchor, so its refusal stays as it is. All the anchored lines in
the table above resolve this way. In a family built to stress anchors, 1,176 of 5,120 programs (23%) are the third kind.
That share says nothing about real use; the census counts that. The third kind is what the sketch's PEEK
member is for. Its rule is already modelled (`checkers_model/predmodel.py`), so it is a later unit, not a redesign.

Multiline `(?m)^`/`$` in an operand is refused in the first build. The model has no newline in its alphabet, and it reads
`$` as the exact end, as core.md states. If the first writer is a pcrec pattern syntax, its spec must say whether `$` keeps
PCRE's "or before a final newline" there.

### Complement

`~B` flips TEST and the dead row; no complemented automaton is built. Its conditions are on the checker, and
they are the same for `&` and `& ~`:

- B is regular (no backreference, call, callout, variable or recursion);
- B's DFA is EXACT: nothing erased or widened. A superset for B is unsound for `~B`, and for `&` too;
- B's DFA is complete, with its dead state known;
- B's DFA fits the caps.

**No bound on B's length.** The brief, like older texts, says "bounded bodies". That limit belongs to negative
lookarounds, whose verdict may arrive after the match has ended. A span's verdict is always due at TEST.
`/\d+/ & ~/7\d*/` is unbounded and runs in the model.

### The first path is not enough

Some passes delete work because "the preferred path is the only one that matters". Under `&` a rejected first path is
followed by the second, so the span's TEST must count as something that can fail afterwards.

Witness, run on libpcre2 with a callout as the operand, subject `12`, operand `/^\d$/`: host `\d+` gives (0,1) and host
`(?>\d+)` gives **(1,2)**. Today pcrec removes that atomic group as harmless: `(?>a+)` and `a++` both compile to
`RX_ENGINE "dfa"`. Inside a host that removal would turn (1,2) into (0,1).

Rule: when a cut's follow reaches a TEST, it is "unknown, may fail", so the discharge declines. In a host the surviving cut
needs the VM, so the program is refused, naming the group. Inside an operand a cut matters only if it changes the
operand's language; the follow there is the end of the stretch. The first build refuses any surviving cut there too.
Possessify marks loops only for VM artifacts, so it is not exposed until a VM route exists, but its PATH readers still get
an `A_BOOL` arm that widens. altnf's rewrites keep path order by my reading of their rules; U7b's D27 cells check it.

### Facts about an `A_BOOL`

- **Widths**: the intersection of the host's range with each `&` operand's; a `~` operand contributes nothing. An empty
  range is never.
- **Required runs, first and last sets**: from the host; an `&` operand's may be added; a `~` operand's never.
- **Nullable** (gates the empty-match start check): the host alone is the safe answer.
- **Exact or whole-language facts** (a finite-set strategy, "this literal is the whole pattern"): decline.
- **Prefilter (ERASE) builds**: lower to the host alone. That is a superset for both polarities, and marked erased.

First build: every reader takes the host-only answer. Intersections are added under [FACT-READS] when a reader wants them.

### Lookarounds and `\b` inside an operand

Refused in the first build. What they should see is the owner's open question `filter-reads-outside` below. Relaxing a refusal later breaks nobody.

## Engines and refusals

- The lowering table gets a `span` row: DFA only, no deny flag. Turning it off could only mean refusing the program.
- `--engine=vm` on an `&` program is **refused**, naming the span and the fact that the VM cannot run it. So is `&` beside
  anything that needs the VM: captures, backreferences, surviving atomic groups, callouts. The Unicode word-set island's
  refusals in select_engine.c (`island_refuse`) are the pattern to copy, with `--no-captures` named as the way out.
- The overflow message in dfa.c says "try --engine=vm" (`dfa_way_out`). That advice is wrong for `&` and must become a
  value the row supplies.
- **Later VM route**, not in U7: at the host's exit, run each checker over the stretch and fail if it disagrees.
  Backtracking then offers the host's next path, so left-decides holds by construction. That lifts every VM refusal above.
  Trigger: the first wanted `&` program with a capture or backreference.

## Size

D206 gives checker products one budget: 16,384 table cells counted as states are built, plus an early lower bound. A
lookaround over budget falls back to the artifact pcrec built before. `&` has none, so going over is a clean refusal that
names the limit and `--max-lookaround-dfa-cells=N`, which can already raise it. The 32,000-state cap still applies. The lower
bound uses lookaround body widths and must skip span checkers. Whether 16,384 is the right number here is the owner's question `span-size-limit`.

Model counts, built / minimized states of the search machine (`count_span.py`; a small alphabet, so not pcrec's numbers):

| program | states |
|---|---|
| `/\d+/ & ~/7\d*/` | 4 / 2 |
| `/\d+/` & 1..999 | 4 / 4 |
| `/\d+/` & 0..221 | 6 / 6 |
| `/[a-z]+/ & /b.*/ & ~/.*ab/` | 4 / 4 |
| a comma list whose items are not `ab` | 10 / 6 |
| `/a+/ &` length divisible by 2; and 3; and 5; and 7 | 4, 12, 60, 420 (all minimal) |
| `/[ab]+/ & /[ab]*a[ab]{8}/` | 769 / 512 |
| `/.*/ & /a.{8}/`; with `{16}` | 257 / 10; past 4,000 |

1. Ordinary value and word filters are tiny.
2. Stacked operands multiply only when they count unrelated things. The owner's worry (2026-12-05) about many
   intersections stacked together is real for that shape and absent from the ordinary ones here.
3. The last line is a construction cost, not an answer size. It is not special to `&`: today's plain `a.{16}` already
   overflows the DFA ("dfa overflowed: >32000 states") and runs on the VM. Under `&` the same shape is refused.

## The model

`checkers_model/span/`: three answers per case, for WHOLE, SEARCHED and FIND-ALL.

1. **Definition**: a backtracking enumeration of the host's ends in PCRE order, each operand judged by Python's
   `re.fullmatch` on the extracted stretch.
2. **Machine**: the rows above, in all five machines.
3. **libpcre2**: the host as a real pattern, with a callout judging the operand on the captured text.

| family | programs | cases | machine wrong | libpcre2 differs |
|---|---|---|---|---|
| core: host & [~]operand, all pairs of 58 small patterns | 6,728 | 289,304 | 0 | 0 |
| ctx: `&` in sequences, alternations, loops, chains, nested | 1,920 | 82,560 | 0 | 0 |
| anch: anchors in hosts and operands (1,176 refused) | 5,120 | 169,592 | 0 | 0 |
| ctx with the lookahead's accept row (plant) | 1,920 | 82,560 | 30,503 | not run |
| ctx with the reverse pair dropped (plant) | 1,920 | 82,560 | 5,318 | not run |

An earlier run had 14,310 core and 359 anch mismatches. The cause was a bug in the model's own checker builder (`x?` accepted
`xx`); it was fixed and everything re-run. No rule changed.

What the model does not show: its closure is mine, not `clo_walk`; its letters are `a`, `b`, `c` plus digits in the named
rows, with no newline and no UTF-8; subjects are at most 10 characters.
It judges the RULES. The build still needs its own oracle run.

## First writer: the choices (the owner's question `first-writer`)

The mechanism needs only an `A_BOOL` in the tree, so it does not depend on this answer.

| choice | cost | what it lets us build first |
|---|---|---|
| **Test-only entry**: a hook builds the node, as tests/core/product_check.c did for U2 | smallest; no public surface, no spec change | the whole mechanism, proven against libpcre2. No program anyone can write |
| **A pcrec pattern syntax** ([REGEX-BOOL-OPS]), off unless its module is enabled | a parser hook, a spec section, a spelling decision, compliance text. `a&b` and `[a&&b]` already compile in PCRE2 with other meanings, so it needs an opt-in or a form PCRE2 rejects. `(?&(a)(b))`, `(*and:a)` and `(?~a)` are all errors in the installed libpcre2 | the representative patterns D212 add. 1 asks for, and bench cells, without waiting for the language |
| **The predicate front end** | the largest: a language front end, most of it not designed for build | the real programs, with labels and conditions, but last |

Leaning: the test-only entry for U7a-U7d, then the opt-in pattern syntax as the first real writer. Two records pull the
other way: D196 add. 2 says surface syntax is "possibly never", and D196's addendum wants the whole operator family's
spelling decided together. A syntax marked experimental would respect the second. The cost of choosing only the test entry
is that U7 lands and nobody can use it.

## Build units, in landing order

Every unit through U7d keeps the default corpus byte-identical. Each gets a code round before landing.

| unit | content | gate and tests | sabotage plants (each must go red) |
|---|---|---|---|
| **U7a** refactors, answer-identical | the list below | byte identity over the corpus, both arms of `-fno-long-lookaround-dfa`; product_check unchanged | the entry keyed by source alone, so two bodies collapse to one (a unit test that builds two) |
| **U7b** the kind, dark | `A_BOOL`, its kind row, an arm or a decline in every kind switch, the anchor resolver, the refusals | byte identity; a unit test per refusal; a resolver table test for the three outcomes; a dump of every switch that reaches `A_BOOL` with no arm | an anchor on some paths called "every path"; the discharge ignoring TEST (witness `(?>\d+) & /^\d$/` on `12`); a PATH reader treating the node as absent |
| **U7c** the span rows | `CHK_SPAN`, START/TEST, the `chk_resolve` line, span bodies in `checker_build`, all five machines | product_check's shape with a libpcre2 callout oracle, over the model's three families plus newline and UTF-8 subjects; state-count pin 2 for `/^a\|b/ & /./` SEARCHED; every span-only machine reads as unprimed with no distances | accept resolves early; the dead rows swapped; TEST not dropping its member; the reverse pair dropped; an erased checker accepted |
| **U7d** selection, size, facts | the `span` row in engine selection, VM refusals, the budget refusal, host-only fact arms, emitted code run end to end | emitted C against the callout oracle; D27 author cases written from core.md's printed lines and the U7 row's cells; one refusal test per reason | required run taken from a `~` operand; overflow falling to a VM artifact without the span; a refusal advising `--engine=vm` |
| **U7e** the first writer | the owner's choice, with its spec hunk | the writer's own oracle; default bytes still identical while its module is off | per writer |

Not scheduled, each with its trigger: anchors on some paths (PEEK), when a wanted program needs one; the VM route, when a
wanted program has a capture or backreference; lookarounds in operands, after `filter-reads-outside`; intersected facts,
when a reader asks.

**Finding for the unit's trigger.** The U7 row says it starts with its first writer. U7a-U7d ahead of a writer is building
early (D77), justified only by D212 add. 1's "proceed to intersection". The manager should confirm that reading.

**Architecture note.** Everything above stays inside checkers_arch.md's site map (S1-S3, S9, S12, S19-S21), with one
addition: the atomic discharge must know about TEST. No change of shape is needed.

### Answer-identical refactors (listed for the go's briefing, D191 add. 2)

1. `PcrecChk` holds its body and a source pointer instead of only the `A_LOOK`; `chk_find` keys on the body.
2. A START / TEST role on the `N_CHK` node; every existing node keeps today's crossing role.
3. Readers of "has checkers" ask about the side they mean (priming, distances, phase switch).
4. The product record (`Ctx.product`, `pcrec_look_is_product`) says "a checker source", not "a lookaround".
5. The overflow advice comes from the row, not from `dfa_way_out`'s two-way choice.

### The fail-fast census (before the go; about an hour, no pcrec change)

Population: every `&` / `~` line in core.md and library.md, plus a layered family of 2 to 6 operands composed from
library.md's value filters. Per program: does it resolve or is it refused, and why (anchor on some paths, cut, lookaround,
capture, unbounded count); its built cells against 16,384 with pcrec's own byte classes. Measured rates go beside
predblow1_report.md's shapes, not in place of them.

**Stop rule, frozen now:** if more than a quarter of core.md's `&` / `~` programs are refused for reasons other than
captures or labels, or any ordinary value-filter stack of 3 passes the budget, stop and reassess before U7b.

## What the neighbours reuse

**[LOOK-MERGE]** folds `(?=M)N` or `(?=M)(?!N)` into one body when lengths match, position by position. The span row is the
general form of the same operation: when both sides have the same fixed length, `M & N` is the class-by-class intersection
and `M & ~N` its difference. One fold can serve both spellings, and the span row is where a pair goes when the
fold does not apply. The model's definition arm can judge the fold.

**[POSTFACT]** (`$x ~ B` on a stretch already matched) is the same question asked after the match. It reuses the checker
DFA built from B, including the exactness conditions above. When its subject is a whole match it can become an `&` on that
match and share the product, except where rejection must not make the search try another path: `&` filters paths, a
post-match test judges the one reported.

**`h: S`**, a label test, is a span whose host is the label's own body: START at the label's open, TEST at its close, S as
the operand. If the label's text is only required to match S, that is this row unchanged. If the verdict is read later in
the program, it must be carried past TEST, which is checkers.md §7.5's unit. The predicate side owns what the test means;
this row supplies only the pair.

## Questions for the owner

- **first-writer**: what writes the first `&`? Table above. Leaning: a test-only entry for the mechanism, then an opt-in
  pattern syntax.
- **span-size-limit**: 16,384 cells was chosen for lookarounds as the point where the old artifact is the better one. `&` has
  no old artifact. Keep that one number, or give `&` only the general 32,000-state cap? Leaning: keep the one number. It is
  the ruled shape and the raise flag already exists; the census says if it bites.
- **filter-reads-outside** (carried, no answer needed for U7): the 2026-11-17 ruling makes any operand piece that might
  look outside the stretch a compile error; on 2026-12-05 you wondered whether that is still needed. The choices are (a) such a
  piece reads the real text around the stretch, or (b) the stretch is its whole world. Example: `/\w+/ & /cat\b/` inside `cats`,
  host stopping at `cat`: (a) says no, (b) says yes (worked by hand). U7 keeps the compile error, which either answer can relax.

## Standing questions (docs/design/CLAUDE.md)

1. **Measurement regime.** Relevant to the state counts only. They are model counts over small alphabets, used to compare shapes; no constant is set from them. No timing was taken.
2. **Independent control.** The definition arm never uses the anchor resolver: it judges `^`/`$` by position. libpcre2 shares no matching
   code with the machine; its host pattern does go through the resolver (it would read `^` as the subject's), its operands do not. Each driver prints its own program and
   case totals, and both plants went red. In the build, the oracle is libpcre2's callout, never the VM (it is refused) and never the product.
3. **What moves on regeneration.** Nothing: no table, stamp or pin is generated. The state-count pin in U7c is a test constant.
