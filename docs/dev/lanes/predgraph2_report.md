# Lane predgraph2 — capture tags through the graph form's operations, to a tagged DFA

The owner asked for this on 2026-11-30: "Design it with captures in dfa as a target. Then build/prove captures in
dfa is in fact buildable. My concern with not considering that now is it will be harder to retrofit considering
the operations may need to be defined with them in mind." His ruling: "graph-form-order: proceed with steps 1&2".
This is step 2: tags through the product, tested against libpcre2.

**Answer: yes, they are buildable.** Labels go through `&` from BOTH sides, through `~` (which cancels them),
through lookahead checkers inside an operand, and past operand anchors. The tagged product determinizes to a
tagged DFA. That DFA gives the same answers, labels included, as libpcre2 and as a direct run of the documents'
definition: 0 mismatches over 20,664 subjects of 504 built programs (the per-population counts are under WHAT WAS TESTED). Two operations
had to be defined with tags in mind, which is the owner's retrofit concern:

- **B's checker state must be its ordered tagged thread list, not a set**, and an `&` thread's identity must
  include that list.
- **A lookahead's obligation carries a shadow set and is decided by its FIRST path, not by any path.** Because of
  this, tags make operand-context stricter: a lookahead whose LABEL would reach past the stretch is refused, even
  where the same lookahead without the label builds.

One new design choice is worth naming. B's labels depend only on the stretch, so they can come from a second,
anchored pass instead of the product. On the worst measured family that turns 2^(k+1) states into about 3(k+1).
PROTOTYPE, NOT PRODUCT. Nothing here rules.

## STATE AT HANDOFF

- STATE: done. `ptags.py all` ends `RESULT: PASS` (docs/dev/lanes/predgraph2_evidence/ptags_tests.out).
- OWED: none. No box jobs, no `make` except the two lints.
- Rulings file `predgraph2_rulings.md`: empty at every re-read (before each commit, before every run over two
  minutes, and before this report). No R-n was applied.
- Nothing under docs/design/ was edited. Proposed edits are under OPEN.
- Time: about two and a half hours of the three-hour limit. The full model takes about 135 s, including 15
  sabotage subprocesses run in parallel.
- Premise, RUN: libpcre2 10.46 (2025-08-27, the system `libpcre2-8.so.0`) loads.
  - predgraph1's `pgraph.py quick` ends `RESULT: PASS`.
  - capspike's `cases.py` passes 70 of 70 cases. It ran at maxlen 4 by hand, and at maxlen 3 inside the model.
    Its pcrec-VM witness was skipped, because this lane runs no `make`.

## WHAT WAS BUILT

Everything is in `docs/dev/lanes/predgraph2_evidence/ptags.py`, one standalone python3 file. It is a fresh, small
construction. It re-writes predgraph1's `product` and capspike's closure and TDFA so that a thread can carry a
nested checker state. Neither file is imported; both are run as premises.

- **RxM, one rx operand.** A tagged priority NFA.
  - Loops are in PCRE's KET form. The empty-iteration rule rides the closure's visited key, as in capspike F3.
  - `^` means the stretch start, a flag of the start closure.
  - `$` means that nothing may be consumed after it.
  - A written lookahead `(?=X)` / `(?!X)` is a **tagged obligation** carried by the thread. It holds:
    - X's own ordered thread list, cut after its first accept: a lookahead is first-match and atomic.
    - The tentative accept is kept in place until every higher thread has died.
    - A **shadow set**: tags written later on the path (or reset, or written by a later obligation of the same
      lookahead). The obligation must not overwrite these when it resolves late.
  - An obligation that can write nothing (negative, untagged, or fully shadowed) is **pure**:
    - It is decided by ANY accept of X.
    - A pure obligation that duplicates another one's (lookahead, body state) is merged.
  - An obligation still pending where the operand accepts is the operand-context error.
- **AndM, `A & B`.** A thread is (A thread, B checker state). The B checker state is B's ORDERED thread list
  WITH B's tags, started at the stretch start.
  - Order: A first, then B, i.e. "P's first path with every path of Q, then P's next" (core/filters/and).
  - B's labels come from the first B thread that accepts where A's path ends. That is B's first whole path on
    the stretch.
  - The dedup key is (A key, B list keys).
  - `A & ~B` builds B untagged and accepts iff no B thread accepts.
  - Nesting works on either side: `(A & B) & C`, `A & (B & C)`, `A & ~(B & C)`, `(A & ~B) & C`.
- **Top, the driver.** Leftmost start; the first accepting thread wins and prunes everything below it, including
  the start loop. WHOLE mode is anchored and takes the first thread accepting at the end.
- **TDFA.** A subset construction over the driver's state. Every tag value is replaced by a canonical value class,
  and a class is a register. Transitions carry set and copy ops.
  - This is capspike's as-built Laurikari-style allocation. Its F4 copy removal and its dead-tag liveness pruning
    are NOT applied.
  - One code path serves the concrete reference run and the TDFA. The TDFA is complete over byte classes.
- **Two tag semantics.**
  - `capture`: PCRE's carried value.
  - `label` (core/labels/labels-vs-captures): "the last pass's own value, unset where that pass did not set it".
    Each pass resets the tags inside it.
- **Oracles.**
  - libpcre2 WHOLE, by the spelling `^(?:(?=(?:B)\z)(?:A))\z`, nested. Under `~` the spelling is `(?!(?:B)\z)`.
  - libpcre2 SEARCHED, for `A & B` / `A & ~B` with rx operands and no anchors. A callout enumerates A's ends in
    A's order, and PCRE2 runs `(?:B)\z` on each stretch alone.
  - BT: a CPS backtracker that runs the documents' definition directly. It handles every shape, both semantics
    and operand anchors, and shares only the parser.

## WHAT WAS TESTED

All counts are RUN, from `ptags_tests.out` (seeds 2026, 1130, 1131, 1132). Subjects are every string over `ab` up
to length 4, plus 10 random strings over `abc` of length 5 to 7, per program.

- **HAND** (20 programs: the witnesses below plus two printed document lines). Every line: reference = TDFA = BT,
  and libpcre2 where it can spell the program.
  - The documents' printed lines reproduce:
    - `/\d+/ & /^\d$/`: WHOLE `1` HOLDS, `12` FAILS; SEARCHED `a12 1` gives `1`@1.
    - `/\d+/ & ~/7\d*/`: WHOLE `123` HOLDS, `712` FAILS; SEARCHED `a7 12` gives `12`@3.
    - `/(?:(?<h>\d)?;)+/` on `3;;`: label h unset, PCRE capture `3` (0..1).
- **RX** (plain regex with lookaheads that capture, SEARCHED): 103 patterns built (47 refused as
  operand-context), 4,223 subjects. Mismatches against libpcre2: reference 0, TDFA 0, BT 0.
- **AND** (shapes and, andnot, and3l, and3r, andnot2, and3c; no anchors, no lookaheads):
  - 172 programs (8 over the work budget) and 7,052 subjects.
  - 1,351 held WHOLE; 476 of those report a right-side label.
  - WHOLE against libpcre2: reference 0, TDFA 0 mismatches.
  - SEARCHED against the callout oracle, 2,419 runs: 0 and 0.
  - BT, 28,208 runs (capture and label, WHOLE and SEARCHED): 0 mismatches.
  - Labels from under `~`: 0.
- **AND-LOOK** (lookaheads allowed):
  - 106 programs (74 operand-context refusals) and 4,346 subjects.
  - 670 held WHOLE, 79 of them with a lookahead-set label.
  - libpcre2 WHOLE 0/0; callout 1,599 runs 0/0; BT 17,384 runs 0; leaks 0.
- **AND-ANCH** (operand anchors and lookaheads):
  - 123 programs (57 refused) and 5,043 subjects.
  - 1,010 held WHOLE, 144 of them with a lookahead-set label.
  - libpcre2 WHOLE 0/0; callout 656 runs 0/0; BT 20,172 runs 0; leaks 0.
- **Label vs capture semantics differ** on 354, 124 and 161 SEARCHED answers in the three populations. Both
  semantics agree with BT.
- **SABOTAGE**: 15 plants, each running the whole model except this section in a subprocess. Every check family
  (54) was turned red by at least one plant; the coverage table is at the end of `ptags_tests.out`. The plants and
  what they reach:
  - `mlast` (last-wins at an accept): libpcre2 WHOLE and RX.
  - `bprefix` (B judged as a prefix of the stretch): the printed lines and every differential.
  - `compnoflip` (complement not inverted): every differential.
  - `compleak` (B tagged under `~`): NOLEAK.
  - `bdedup` (B's state dropped from the `&` key): the SEARCHED callout and BT.
  - `looklast` (resolve on any accept): libpcre2 in the LOOK populations.
  - `lookshadow` (no shadow set): the shadow witness.
  - `nonorm` (no merge of pure obligations): the shadow witness no longer builds.
  - `purestrict` (pure obligations wait for the first path): "the same lookahead, no label" no longer builds.
  - `noreset`: label mode.
  - `nocopy`: the TDFA.
  - `prio` (reversed alternatives, flipped greed): nearly everything.
  - `btprio`: the oracle BT itself.
  - `nopop` (operands that never hold): the population guards.
  - `premisebad`: both premises.
- **Exit status**: non-zero iff the last line reports a failure.
- **Serial control for the parallel sabotage pool**: each plant is its own process with fixed seeds, and the
  thread pool only overlaps them. The verdicts do not depend on order.

## FINDINGS

Classes, per construct: **exact** (built, 0 mismatches), **costly** (exact, with measured growth), **not built**,
**impossible**.

| construct | class | evidence (RUN) |
|---|---|---|
| A's labels through `A & B` | exact | AND, all populations |
| B's labels through `A & B` | exact, costly | predgraph1's lost label is back: `/(?<x>a+)(?<z>b?)/ & /(?<y>a)a*b?/` on `aab` reports x 0..2, z 2..3, y 0..1. GROWTH F1/F2 below |
| labels through nested `&` (either side) | exact | HAND "nested right/left"; and3l/and3r; checked by BT (libpcre2 WHOLE spells it too) |
| `~` cancels labels beneath it | exact | NOLEAK 0 in every population; `compleak` caught. B is built untagged, so `~` also costs no tag state (F6: tagged = untagged) |
| a label set inside a lookahead in an operand (A or B) | exact | 79 + 144 libpcre2-checked WHOLE answers; HAND lookahead in A, in B, in a loop, resolving late |
| a lookahead label reaching past the stretch | refused (operand-context); a language decision | `/(?=(?<x>a+))a/ & /a/` refused; `/(?=a+)a/ & /a/` builds (SEARCHED `aa` gives `a`@0) |
| labels beside operand anchors `^` `$` | exact | AND-ANCH; HAND `/(?<x>^a\|b)a/ & /(?<y>.)a$/` |
| label (reset per pass) vs capture (carried) | exact, both | 639 answers where they differ; costs nothing in the TDFA ("unset" is a constant of the state) |
| lookbehind with captures | not built | parser refuses `(?<=`; capspike holds one-character context assertions |
| `\b` `\B` (pending one-byte assertions) | not built | capspike has them; at an operand edge they are the operand-context error anyway (predgraph1) |
| anchors or lookarounds inside a lookahead body | not built | refused as Unsupported |
| label tests `(h: X)` inside the product | not built | predgraph1 also left them a box |
| a non-regular operand | impossible (no automaton) | as predgraph1 |

**F1. B's labels: the rule and why it is cheap to state.** B is judged whole on the stretch. The stretch is fixed
once A's path is fixed, so "P's first path with every path of Q, then P's next" collapses to this: A's first path
that B admits, plus B's first whole path on that stretch, in B's own order. The construction realises it with B as
a TAGGED checker. Its state is B's ORDERED thread list with B's tags. A plain set (predgraph1's DFA checker) loses
the order and so the labels.

The `&` thread's dedup key must include B's list. Threads from different start positions can reach the same A
state with different B states. Keeping the first one is then wrong, and the `bdedup` plant shows it: SEARCHED
mismatches against libpcre2's callout oracle.

**The choice, stated, with its alternatives (not ruled):**

| option | B's labels | note |
|---|---|---|
| (a) built | B's first whole path in B's order | matches PCRE `(?=(?:B)\z)` and [SS14]'s left-first preference |
| (b) | B's last path | `mlast` shows it differs from (a) |
| (c) | B's longest-leftmost (POSIX) parse | another order |
| (d) | no B labels when B is ambiguous on the stretch | a compile-time question with no general answer |

Option (a) is the only one with a one-line PCRE spelling.

**F2. Tags change two operations' definitions (the retrofit concern, answered).**

- **(i) Lookahead obligations.** Without tags, a lookahead obligation is a DFA state, decided when X can accept
  (predgraph1). With tags it must be:
  - X's ordered thread list, decided only when X's FIRST path is known (`looklast` shows the difference against
    libpcre2);
  - with its tentative accept kept in place (a bug of the first build, caught by HAND "lookahead in a loop"
    against libpcre2 and BT);
  - with a shadow set. Witness: `/(?:(?=(?<x>a|b.*?c))[ab])+c/ & /.*/` on `bac` gives x = 1..2, as libpcre2
    does; without the shadow set it gives 0..3;
  - and pure duplicates must be merged, or a lookahead that stays pending in a loop has no finite DFA (the
    `nonorm` plant: the shadow witness passes the work budget).
- **(ii) operand-context gets stricter.** A lookahead's LABEL can read past the stretch even when its yes/no answer
  does not. `/(?=(?<x>a+))a/ & /a/` on `aa`: x would be 0..2, past the stretch `a`. The prototype refuses it, and
  accepts the same pattern without the label. The labelled form is also accepted under `~`, where labels are
  cancelled: `/a/ & ~/(?=(?<x>a+))b/` builds. A new decision follows; see OPEN.

**F3. Growth (searched TDFA, as-built allocation).** Columns: tagged states / untagged states, registers, set ops,
copy ops, and the two-pass alternative (product with A's tags only, plus B's own anchored TDFA).

| family | n=1 | n=2 | n=3 | n=4 | n=5 |
|---|---|---|---|---|---|
| F1 `/(?<x>[ab]*)/ & /(?<y>[ab]*)a(?<z>[ab]{n})/` | 10/6, r4, s24, c18; 7+8 | 20/12, r5, c55; 13+16 | 40/24, r6, c154; 25+32 | 80/48, r7, c397; 49+64 | — |
| F2 `/[ab]*/ & /([ab]*)(a[ab]*){k}/` (k groups written out) | 4/2, r3; 2+4 | 8/3, r4; 3+6 | 16/4, r6; 4+8 | 32/5, r8; 5+10 | 64/6, r10, c301; 6+12 |
| F3 `/[a-e]*/ & /(a)?(b)?.../` (k optional groups) | 2/2 | 4/3 | 8/4 | 16/5 | 32/6 |
| F4 `/([ab]*)(a[ab]*){k}/ & /[ab]*b/` (tags on the left) | 7/5, r3 | 11/7 | 15/9 | 19/11 | 23/13, r7 |
| F5 lookahead labels in a loop `(?=(?<x>a{1,n}b?))` | 3/2 | 3/2 | 3/2 | 3/2 | — |
| F6 the F1 right side under `~` | 5/5 | 9/9 | 17/17 | 33/33 | — |

Reading:

- Tags on the LEFT (F4) grow linearly, about twice the untagged states.
- Tags on the RIGHT can grow exponentially in the one-pass product: F2 is 2^(k+1) against k+1 untagged.
- F3 is capspike F5's optional-group doubling, which here sits on B's side.
- The two-pass alternative removes the right-side blow-up: F2 becomes (k+1) + 2(k+1) states.
- `~` (F6) costs nothing for tags.
- Random populations: median 6 / 5 / 3 states, p90 31 / 31 / 17, max 365 / 264 / 254.
- The work budget refused 8 of 180 AND programs. 4 of them build untagged (7 to 365 states). These are the
  spike's own costs; liveness pruning and F4 colouring were not applied.

**F4. An unlock (not asked for, with a trigger).** B's labels are a function of the stretch alone. So an
implementation may find the match with B untagged in the product, then run B's tagged DFA ANCHORED on the stretch
in a second pass. That is RE2-like two-pass submatch extraction, applied to `&`'s right side only. A's labels
cannot move this way: which A path wins depends on B. Trigger: the first measured program whose right side
multiplies the product's states. F2 already shows the shape.

**F5. Literature agrees.** docs/dev/pred/literature.md's notes on [SS14] say: "Operation ¬ effectively cancels any
submatchings which arise below negation" and "∩ ... build[s] the composition of the associated matching
functions". Ambiguity is resolved left-first. The documents say the same: core/filters/complement ("its labels
never visible outside it") and core/filters/and ("`&` also joins B's labels"; the order decides which labels).
Both are RUN here: NOLEAK 0, and right-side labels exact.

## LIMITS AS DECISIONS

| limit | decision it forces | options | the spike's lean |
|---|---|---|---|
| a lookahead label that would reach past the stretch (F2 ii) | is it the operand-context error, though the lookahead's yes/no answer is decided inside the stretch? Proposed slug: `look-label-past-stretch` | (a) error (built); (b) allowed, reading the real subject (PCRE's value; the label then depends on text outside the stretch); (c) clip the label to the stretch | (a): it keeps "an operand's answer depends only on its stretch" for labels too |
| which of B's parses supplies B's labels | is option (a) of F1 stated in core/filters/and? It already reads "P's first path with every path of Q", but not "B's first whole path" in so many words | (a) to (d) of F1 | (a), stated explicitly |
| one-pass against two-pass labels for the right side | an implementation choice, not language; record it so the language does not forbid it | F4 | keep the language's definition stretch-local (it is) |
| capture against label semantics in a loop | already ruled (labels-vs-captures); costs the same in a TDFA | — | — |
| same label name on both sides of `&` | already ruled: ambiguous, a compile error (core/labels/export/caller-ambiguous); the prototype numbers the sides apart and never merges names | — | — |

The three unruled items in the brief (I was asked to report what tags imply for each, not to decide):

- **and-edge-mark** (whose case mark an intersected letter takes). Tags imply nothing: tags sit on epsilon edges
  and carry no case mark. One point does follow. predgraph1's rule (b) runs B as an NFA in the product. This
  lane's construction already runs B as an ordered thread list, the same structure rule (b) needs. So with tags,
  rule (b) costs nothing extra in the product shape.
- **widened-labels** (labels under an explicit `i` over a result). Tags imply that the form's answer is "the first
  path of the WIDENED graph on the text itself". A tagged product over widened edges reports exactly that with no
  extra machinery. predgraph1's alternative (b), the member reached by A's order, would need a search over
  re-casings, which the TDFA does not do. Not built here.
- **minus-i-over-result**: tags imply nothing; it is a set question.

## OPEN

- **New question for the manager to put** (not ruled): `look-label-past-stretch`, the first row above.
  Witness: `/(?=(?<x>a+))a/ & /a/` (refused) against `/(?=a+)a/ & /a/` (builds).
- **Proposed edits to docs/design/** (for a fold lane; not made):
  - core/filters/and: state B's labels as "B's first whole path on the stretch, in B's order", and cite this
    spike as RUN evidence (libpcre2 WHOLE spelling `(?=(?:B)\z)`).
  - core/filters/operand-context: a lookahead's label is part of what may not depend on text outside the stretch
    (if `look-label-past-stretch` is ruled (a)).
  - cond_family.md C3 (the one product): row 1's checker for B is an ORDERED TAGGED thread list when B carries
    labels, and a DFA otherwise. Row 2's obligation carries a shadow set and is decided by its first path, or by
    any accept when it can write no label.
  - docs/design/dfa_captures_research.md: the tagged construction extends to `&`, `~` and multi-character
    lookahead captures (this report). The two-pass option for the right side is F4.
- **Not built:**
  - lookbehind captures;
  - `\b`/`\B`;
  - nested lookarounds and anchors inside lookahead bodies;
  - label tests inside the product;
  - an `&` spliced inside a larger regex (a hole); the machine interface composes, but the splice was not
    written;
  - liveness pruning and capspike F4's copy removal for these machines;
  - range-set alphabets (bytes only here);
  - FIND-ALL.

## EVIDENCE AND COMMANDS

- `docs/dev/lanes/predgraph2_evidence/ptags.py`: the prototype and its tests (see that directory's CLAUDE.md).
- `docs/dev/lanes/predgraph2_evidence/ptags_tests.out`: the committed output of `ptags.py all`, ending
  `RESULT: PASS`.
- Run, from the worktree root: `timeout 900 python3 -I docs/dev/lanes/predgraph2_evidence/ptags.py all` (about
  135 s). `quick` skips premise, growth and sabotage; `nosab` skips sabotage.
- One plant: `PTAGS_SABOTAGE=<name> python3 -I .../ptags.py nosab` (names: `SABOTAGES` in the file).
- Oracles: libpcre2 10.46 at `/usr/lib/x86_64-linux-gnu/libpcre2-8.so.0` (override with `ANDSPIKE_PCRE2`),
  through `studies/andspike/p2cb.py`, imported read-only; BT, the definition run.
- Premises run by the model: `docs/dev/lanes/predgraph1_evidence/pgraph.py quick`, and
  `studies/dfacap_spike/cases.py` with its VM witness monkey-patched off (no `make`).
- PCRE2 source was not read (D181).
