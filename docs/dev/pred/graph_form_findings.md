# A graph form shared by pcrec and the predicate language: findings for main

Lane predfind1 (opus), 2026-11-30, branch `lane/predfind1` cut from `lane/pred-rev28`. Step 1 of the owner's
ruling graph-form-order. FINDINGS, NOT DESIGN.

Revised the same day by lane predfix118 to apply review r118 (`docs/dev/reviews/2026-11-30-r118-predfind1.md`;
dispositions ruled in the record, "2026-11-30 MANAGER — review r118 (predfind1, the graph-form findings document):
the dispositions, ruled; no owner words"). The revision adds D196, D23 and the ruled principles to section 3,
today's code (section 4.5), the reverse direction and the remodel overlap (section 8.2), the family's siblings
and unlocks (section 8.3) and the missing owner cells (section 8.1), and corrects or labels the numbers and
readings the review named. Readings added by the revision are marked "predfix118's reading".

## 1. Purpose and status

This document is the input to main's architecture step for a graph form that sits between pattern text and the
final automaton. The form is meant to be SHARED: pcrec uses it for its own work, and the predicate language uses
it for its operators. It is not a predicate-only form. The owner's words (record
`docs/design/plan_row_bodies/COND-FAMILY.md`, "2026-11-30 OWNER RULING — graph-form-order"):

> "graph-form-order: proceed with steps 1&2. i want a good finding doc for main to start from."

What this document is:

- the owner's requirements, quoted word for word (section 2);
- the rulings the form must honour, and the rulings it crosses (section 3);
- what three prototype spikes built and proved, and where each part of the form already has a site in today's
  code (sections 4 and 5);
- measured costs, including one new measurement made for this document (section 6);
- where prior art agrees and departs (section 7);
- the decisions still open, split by who decides them, and the family's siblings and unlocks (section 8);
- defects, gaps and contradictions between sources (section 9).

What this document is not:

- It is not a design. It proposes no layout under `src/`, no schedule, and no algorithm where the evidence does
  not force one.
- It is not an architecture note (the `pcrec-architect` skill's product). Main writes that next.
- It rules nothing. Everything called "the form" below means "a form that works": one the spikes built and
  tested. The final design may differ. The owner said so of the first spike: "Fully a spike and the final design
  may be different" (record, "2026-11-30 OWNER RULING — case-flag-by-spelling").

Who decides what:

- **The owner** rules semantics: what a program matches and reports, and which language choices are made. The
  questions marked OWNER in section 8 are his.
- **Main** owns the architecture and the build: where the form lives, how it meets today's IR and the stream, and
  which algorithm builds it. The questions marked MAIN in section 8 are main's. Any build needs the owner's go
  (manifesto principle 8). The record says the same of this form: "any build of it goes through main
  (architecture note first)" (record, "2026-11-30 OWNER PROPOSAL — a graph form between the text and the final
  automaton").

Readings marked "the manager's reading" are the predicate manager's, taken from the record or journal. Readings
marked "this lane's reading" are predfind1's. Readings marked "predfix118's reading" were added by the r118 revision.
Readings marked "the critic's reading" are review r118's critics'. None is a ruling.

## 2. The owner's requirements, verbatim

### 2.1 The six properties

From the record, "2026-11-30 OWNER PROPOSAL — a graph form between the text and the final automaton (said on
case-flag-by-spelling; NOT an answer to it)":

> "case-flag-by-spelling: consider: we are going to need a graph form that perhaps we don't have today. It's
> something between the text and the final dfa/nfa.
> 1. It's what all literals are converted into
> 2. it preserves holes and other syntactic values.
> 3. it notes i flag settings.
> 4. it is set up to perform intersections et al
> 5. it can be converted back to text patterns for examination
> 6. it can be converted forward to dfa/nfa forms for compilation"

The record classes this as a PROPOSAL, not a ruling.

### 2.2 Shared with main, with captures in the DFA as a design target

From the record, "2026-11-30 OWNER PROPOSAL — the graph form as a shared form with main, designed with captures in
the DFA as a target; and a QUESTION on partial evaluation":

> "We've been planning a capture marked dfa idea and I'm wondering if main should look into it now. We'd been
> presuming such a capability was important for this work. If so, the ordering might be to figure out this graph
> form with main as main can use it for its own work and its not a special form for just predicate work. Design
> it with captures in dfa as a target. Then build/prove captures in dfa is in fact buildable. My concern with not
> considering that now is it will be harder to retrofit considering the operations may need to be defined with
> them in mind.
> So the graph form designed contains partially evaluated sections because of the case insensitivity rules as
> well as the lookarounds?"

The spikes' answer to his closing question is yes. The form holds evaluated automaton regions beside unevaluated
syntax. A lookaround inside regex text stays unevaluated until the pattern is placed (section 4).

### 2.3 "All DFA unless specified by user"

From the record, "2026-11-25 OWNER, a GOAL amended: "goal is all dfa unless specified by user. I don't want
"when" to force vm"":

> "Amended: goal is all dfa unless specified by user. I don't want "when" to force vm"

The record classes this as a stated goal, not a ruling. It is the candidate principle core/principles/all-dfa in
`docs/design/predicates/core.md` ("STATED, NOT RULED"). The mechanism the documents already carry (the manager's
reading there): an element that needs more than the capability level asked for is a compile error that names
it, never a silent lift (lib/builtin/import).

### 2.4 Regular intersections are the main form

From the record, "2026-11-30 OWNER, an OBSERVATION and a QUESTION on state growth":

> ""Several & filters or lookaheads together: 2^k": this is the main form. I expect regular intersections.
> Look at jsonl which I expect is a typical medium complexity predicate example. Where is that at?"

### 2.5 The growth question

From the record, "2026-11-30 OWNER RULING — graph-form-order":

> "One question i have is how far we can get before the combinatorial trap hits. Does even the most basic set of
> instructions get too many states too fast? What are the forms that cause the most trouble and how can the
> language be used to steer away from them? Eg Someone might type a+ when a bound of 3 is acceptable"

Section 6 answers it with measurements.

### 2.6 An earlier remark to main

From the record, "2026-11-20 OWNER, to main (relayed as M-2)":

> "Looking forward, we are probably going to have to build a bunch of rx and graph manipulation stuff for the
> predicate language. I don't know how you planned to implement rx intersection or subtraction but this sounds an
> awful lot like that. Perhaps we save both this and match start for then when it can be proper manipulation
> rather than one offs"

The record classes this as a LEAN. "this" means main's proved-bytes pruning, and "match start" is the parked
[MATCH-KNOWN] (both main's items, recorded in `docs/design/plan_row_bodies/REQ-LOOKAROUND.md`). The graph form is
where that "proper manipulation" would live. That last sentence is this lane's reading.

## 3. The rulings the form must honour

Each ruling is quoted from the record under its title. Only the parts that bind the form are given.

| ruling (record title, abbreviated) | his words | what it asks of the form |
|---|---|---|
| "2026-11-28 OWNER RULING — resolve-then-insert: "yes"" | "resolve-then-insert: yes." The five lines put to him include: "1. A macro's pattern argument and a hole's expression each resolve to one pattern in their own environment, and that pattern is sent or placed." "2. An explicit `i` around the place applies to that pattern: PCRE's rule where it is regex text, and widening by case where it is the result of `&` or `~`. A flag the pattern writes for itself still wins." "4. Where an operation cannot yield a pattern, it is a compile error naming the limitation." | a hole holds ONE resolved pattern; a flag at a place reaches into the placed pattern; an operation with no automaton is a named compile error |
| (his principle with it) "2026-11-28 OWNER, a STATEMENT OF PRINCIPLE on resolve-then-insert" | "If the pattern can't be placed in the hole (eg a complement pattern) then that's an error." "For instance I know word boundaries \b cannot be at pattern edges for the filter side. That's a limitation and should be a compile issue." | "cannot be placed" and "cannot be formed" are compile-time facts the form must be able to state |
| "2026-11-30 OWNER RULING — one-scope-rule: "yes"" | "one-scope-rule: yes", said to: "everything written in a definition (a read, `0`, a number, a backreference, a flag default, an argument's expression) is settled where it is written. A use receives one finished pattern plus its exported labels. The only things that cross into it are regex at its edges and an explicit case flag." That is the first form put to him. The record takes his yes on the form restated after his two checks: "Reading of the bare "yes" taken: yes to the rule as restated after both checks." The restated form is "a literal takes the options of the file it is written in, as they stand where it is written. A binding, an argument, or a hole only moves the finished pattern. The one thing that reaches in from the use is an explicit case flag." | the form for a definition is finished where written; a use only places it; labels travel with it |
| "2026-11-30 OWNER RULING — case-flag-by-spelling: "yes"" | "case-flag-by-spelling: yes. But we need to divert to a spike to design and test this graph form because i want to make sure it's possible and/or see its limits as those may become language design decisions." He said yes to: "Every literal becomes this graph. Each letter edge carries how its case was decided. `&` and `~` are evaluated where written. Lookarounds inside regex text stay unevaluated until placed. An explicit `i` at a place widens only the open edges." | per-edge case marks; `&`/`~` evaluated at their spelling; lookarounds in regex text kept as syntax until placed; widening touches only open edges; a pattern's own flags survive |
| "2026-11-30 OWNER RULING — graph-form-order" | "proceed with steps 1&2" | this document (step 1) and predgraph2 (step 2). Steps 3 and 4 are NOT ruled by this answer (the record says so) |
| "the left side decides" (core/principles/left-decides, ruled 2026-11-17) | "join-order: left side decides. That's always how I thought of it. In concedes the logical purity that you seemed to be going for for the reality that regex is not pure." (`docs/design/predicates/core.md`) | `A & B` keeps A's preference order; B judges the stretch |

Decisions from main's own record also frame the work. D196 and D23 were added by the r118 revision (READER-1,
READER-3).

- **D196 and its addendum 2** (`docs/dev/decisions.md`, Frank, 2026-11-12). D196 is the semantics the predicate
  record later names "the left side decides": "The left operand keeps PCRE's priority order ...; the right operand
  only FILTERS which of its ends are admitted", and "intersection binds tighter than alternation". Addendum 2 is
  the owner's EARLIER ruling on this document's central question, whether the operators belong to pcrec as well as
  to the predicate language: "MECHANISM AND SYNTAX ARE UNTETHERED. "The & for instance, mechanism should be present
  so that we can optimize lookarounds even if the syntax isn't used. EOR should be available similarly so that it
  can be used as a tool if not a syntax (might have some option).""; "The Boolean operators (intersection,
  difference `&!`, symmetric difference/XOR) are INTERNAL IR operators with the semantics above". It names two
  first clients that need no syntax: "(1) regular lookarounds lowered to intersection-family nodes so they leave
  the VM (declared variants of ONE mechanism: exact span, lookahead's prefix form, lookbehind's backward form,
  each oracle-tested); (2) XOR as the pattern-EQUIVALENCE tool (a CLI option, e.g. `--compare X Y`: X^Y never
  matches iff equivalent, via the never-match fact), also usable to prove an optimizer rewrite". So the
  2026-11-30 proposal that the form be shared (section 2.2) restates a direction already ruled for the operators,
  with pcrec-only clients (section 8.2). XOR is one of the "et al" operators property 4 must carry (predfix118's
  reading).
- **D23** (`docs/dev/decisions.md`, 2026-08-09): case FOLDS at parse time. "Every literal and class is already a
  256-bit bitmap, so caselessness is `bitmap |= swapcase(bitmap)` at parse time (`cls_casefold` in src/parse). NFA
  construction, subset construction, byte equivalence classes, minimization and emission are unchanged and
  unaware"; "**case is not an axis**". The form CROSSES this ruling: property 3 and the case-flag-by-spelling
  ruling need each letter edge to keep its case mark (`own`/`file`/`open`) and, for a product edge, the left
  side's case-sensitive spelling (section 4.1) until the pattern is placed, which is information today's parse
  folds away. D23 also measured that folding wins against a run-time-checked engine and limits its own claim to
  "the CLASS-BASED tier". Where the mark lives against D23's fold is a MAIN question (section 8.2).
- **D193** answers 1 and 2 (`docs/dev/decisions.md`). Answer 1: "Speed leads ... The shared checker-product piece
  comes first, for capture-free lookarounds ([ENG-LOOK])". Answer 2: "The family's named core is one checker
  product with (start, read) rows".
- **D185** (`docs/dev/decisions.md`): "one stream, with dfa/vm as derived stamps". The graph form has to be placed
  against that end state (section 8.2).
- **D77** (build under measurement), through `docs/design/cond_family.md` section 5: the checker product's
  trigger is "a re-count, on the corpus plus bench, of patterns whose ONLY DFA-blocking construct is a capture-free
  bounded lookaround wider than one character, with a bench cell among them". Its gates there are D153 (remodel
  first) and D119/D137 (section 8.2, the reverse direction).

Ruled principles of the predicate documents frame the form's open cells and the scope of a first build
(`docs/design/predicates/core.md`; added by the r118 revision, READER-7):

| principle (tag, status) | his words | what it bears on |
|---|---|---|
| core/principles/conservative-first, ruled 2026-11-17 | "any piece that might look outside is a compiler error. Then if we discover later we can relax it we can review." | the refusal options of look-label-past-stretch and no-flag-nonregular-and are CONFIRM candidates under it (section 8.1). The piece's own line: "A refused form can be allowed later without changing any existing answer." |
| core/principles/build-later, ruled 2026-11-18 | "I'd like to consider that unbuilt territory however and the error is an "under construction" sign." | the ruled way to scope a first build: a meaning acknowledged and its build deferred is refused with the under-construction error (the unbuilt lists of sections 5.2 and 9.2) |
| core/principles/meaning-not-spelling, ruled 2026-11-16 | "the semantic rules should not not depend on the spelling of the regex but on the resulting (graph, behavior, semantics, string set)" | case-flag-by-spelling keeps its split as "a named exception to meaning-not-spelling" (record, the case-flag-by-spelling entry); the form's per-edge spelling data exists by that exception |
| core/principles/all-dfa, STATED, NOT RULED (2026-11-25) | his standing request with it: "So the three categories are yes dfa, no not dfa under any circumstances, and maybe under certain circumstances with a weight between the two ends for the maybe." | each construct the form carries owes its DFA category |

## 4. The form as the spikes built it

What follows is **a form that works**. Two Python prototypes built it:

- `docs/dev/lanes/predgraph1_evidence/pgraph.py`: the form, `&`, `~` and lookarounds;
- `docs/dev/lanes/predgraph2_evidence/ptags.py`: the same operations carrying capture tags to a tagged DFA.

The reports are `docs/dev/lanes/predgraph1_report.md` ("THE FORM", "WHAT WAS BUILT") and
`docs/dev/lanes/predgraph2_report.md` ("WHAT WAS BUILT", "FINDINGS").

### 4.1 Shape

The form is a syntax graph whose leaves are character edges. An `&` or a `~` is evaluated where it is written and
replaced by an **automaton region**: a priority NFA built from the same character edges. One region can hold
syntax and automaton parts side by side. That is the "partially evaluated sections" the owner asked about.

| part | contents (predgraph1 "THE FORM") |
|---|---|
| leaf: character edge | the set as written (class, negated class, `.`); whether case is folded; a CASE MARK: `own` (an explicit flag decided it, written in the literal or applied at a place), `file` (the file's weak `i` option), `open` (no flag decided it). An edge made by a product also keeps the left side's case-sensitive spelling (used by `-i`). |
| syntax nodes | sequence; ordered alternation (order is preference); repeat (lo, hi, greedy or lazy); group (number and name, which become the label); assertion (`^ $ \A \z \Z \b \B`) |
| boxes (not evaluated in the syntax graph) | lookaround (unevaluated until placed); backreference (opaque, no automaton); hole (its expression plus the explicit case flag in force where it stands); unevaluated `&` (a side has no automaton, or the right side is a label test; judged on the stretch, cond_family.md C4) |
| automaton region (result of `&`/`~`) | a priority NFA with character edges with marks, ordered epsilon edges, group-open and group-close TAG edges, and loop entry/exit edges carrying PCRE's empty-iteration rule |

How the form meets each of the six properties (predgraph1's own mapping, quoted in short):

| property | in the form |
|---|---|
| 1 what literals become | every `/../` literal is parsed into regions under its own file's options |
| 2 holes and syntactic values kept | hole, group, lookaround, backreference, quantifier and unevaluated `&` are nodes; nothing is pasted as text |
| 3 notes `i` | every character edge carries its case mark |
| 4 set up for intersections | `&`, `~`, lookarounds and operand anchors are ONE construction: A's priority NFA in product with checkers (cond_family.md C3) |
| 5 back to text | the predicate spelling (exact) and PCRE text by ordered state elimination |
| 6 forward | Thompson priority NFA; a backtracking matcher; subset construction to a DFA, then minimization |

### 4.2 The operations

- **resolve**: fill each hole with its expression's one resolved pattern (resolve-then-insert). A binding resolves
  in its own file (one-scope-rule).
- **evaluate `A & B`**: the product of A's priority NFA with a checker for B. The checker starts where the stretch
  starts and is read where it ends. The product's paths are A's paths, in A's order, whose stretch B admits.
  `A & ~B` is the same product with the checker's accept inverted. Inside an operand, the same product carries the
  other constructs (C3's (start, read) rows):
  - a lookahead is an obligation started at its point (the spike's mechanism: forward only. [ENG-LOOK] charters
    a different mechanism for the same construct, with a reverse pass; section 8.2, "Which direction");
  - a lookbehind is a checker started at the stretch start;
  - anchors are checkers fixed to the stretch ends;
  - a path whose answer would depend on text outside the stretch is the operand-context error, decided per path
    by the automaton.
- **place**: an explicit flag at a place visits every `open` or `file` edge of the placed pattern, including
  edges inside unevaluated lookarounds and inside automaton regions, and makes each one `own`. Under `i`, a
  product edge's set becomes its case closure: "a text holds iff some re-casing of it is a member".

predgraph1 reports that this one walk reproduces case-flag-by-spelling. Its example: `/(?i)${/x(?!ab)../}/`
refuses `xab`, and `/(?i)${/x(?!ab)../ & /x.*/}/` holds on it. The difference comes only from WHEN the lookahead
is evaluated. No rule names it.

### 4.3 The one checker product, and the two operations that tags changed

Without tags (predgraph1), B's checker is a DFA. A lookahead obligation is a DFA state, decided when its body can
accept.

With tags (predgraph2, "F2. Tags change two operations' definitions (the retrofit concern, answered)"), two
definitions change. This is the evidence for the owner's retrofit concern.

1. **B's checker is B's ORDERED TAGGED THREAD LIST, not a set.** The `&` thread's identity (its dedup key)
   includes that list. B's labels are B's first whole path on the stretch, in B's order. The `bdedup` plant
   (B's state dropped from the key) gives SEARCHED mismatches against libpcre2's callout oracle.
2. **A lookahead obligation is decided by its FIRST path, not by any accept.** It also keeps its tentative accept
   in place until every higher thread has died, and it carries a **shadow set** (tags written later on the path,
   which a late resolution must not overwrite). Obligations that can write nothing are "pure", may be decided by
   any accept, and must be merged when duplicated. Without that merge, a lookahead pending in a loop has no
   finite DFA (plant `nonorm`). This first-path rule is the spike's mechanism for a lookahead evaluated forward
   in the product. It is not the only mechanism on the record (section 8.2, "Which direction").

One consequence follows. Tags make operand-context stricter. `/(?=(?<x>a+))a/ & /a/` is refused, because the label
`x` would reach past the stretch. `/(?=a+)a/ & /a/` builds (predgraph2 "F2 (ii)"; open question
look-label-past-stretch, section 8.1).

The product with tags determinizes to a tagged DFA: capspike's Laurikari-style register allocation over value
classes, with transitions carrying set and copy operations (predgraph2 "TDFA"). capspike (2026-11-12,
`docs/dev/lanes/capspike_report.md` F4) found that this allocator is poor. It recommends fixed-offset classes plus
union-find colouring instead. predgraph2 did not apply that allocator ("Its F4 copy removal and its dead-tag
liveness pruning are NOT applied").

### 4.4 What the spikes' form leaves as boxes

These are judged by the VM on the stretch (cond_family.md C4), not inside the product:

- backreferences;
- label tests `(h: X)`, which C3 row 1 describes as a checker started at the group's open; not built in either
  spike;
- an `&` whose side has no automaton.

### 4.5 Today's code: where each part already has a site

Added by the r118 revision (READER-2). A MAPPING, read at main 85610ad5d: which existing `src/` site holds the
same kind of thing as each part of sections 4.1 and 4.2. It proposes no layout and says nothing about which site
the form would use. Commands run from the repository root.

The pipeline today, in `src/ir/CLAUDE.md` (`sed -n 3p src/ir/CLAUDE.md`): "AST -> priority Thompson NFA (nfa.c) ->
DFA via priority subset construction (dfa.c)". APPROACH.md section 1 draws "pattern ──► [Parser] ──► AST ──►
[Lowering] ──► IR".

| part of the form | today's site | how to see it |
|---|---|---|
| leaf: character edge (set as written) | `A_CLASS` ("byte class (literals normalized to singleton classes)"); `A_WCLASS` (a lowered class over non-ASCII characters) | `grep -n '^ *A_[A-Z_]*,' src/core/internal.h` |
| the leaf's CASE MARK and kept spelling | none: case is folded into the set at parse time by `cls_casefold` (D23, section 3), so no edge records how its case was decided | `grep -n 'cls_casefold' src/parse/parse.c` |
| syntax: sequence, ordered alternation, repeat, group | `A_CAT`; `A_ALT` ("l is preferred branch"); `A_REP` (rmin, rmax, greedy flag); `A_CAP` | the same grep |
| syntax: assertions `^ $ \A \z \Z \b \B` | `A_CTX` (one zero-width kind for `\b`, `\B`, `^`, `\A`, `\z` and every lookaround whose body is a set of single characters); `A_EOL` (`$`, `\Z`); `A_GSTART` (`\G`) | `sed -n 1047,1083p src/core/internal.h` |
| box: lookaround | `A_LOOK`. Its comment: "The general DFA construction is CHARTERED as `[ENG-LOOK]`, not built" | `grep -n 'CHARTERED as' src/core/internal.h` |
| box: backreference | `A_BREF` (and `A_VAR`, a run-time variable's text, which its comment calls "`A_BREF` WITH THE SPAN SOURCE SWAPPED") | the kind grep |
| box: hole; unevaluated `&` | no AST kind | the kind grep |
| resolve: a definition settled in its own file, placed by a use, with its labels | the composer, `src/parse/rxt_compose.c` ([DD-13b] W1.3, D89): a definition's text is "SUB-PARSED on the SAME `Ctx` with the numbering scope swapped out, so it is numbered from 1 in its own space and means exactly what it means in its own file"; its groups take three label tiers, DELIVERED (named, seen by the caller by name), HIDDEN, ERASED | `sed -n 1,70p src/parse/rxt_compose.c` |
| automaton region: priority NFA, ordered epsilon edges, PCRE's empty-iteration rule | the priority Thompson NFA (`pcrec_build_nfa`, which takes a `reverse` flag); the rule "lives in the closure walk" (`src/ir/CLAUDE.md`) | `grep -n '^void pcrec_build_nfa' src/ir/nfa.c` |
| automaton region: group-open/close TAG edges | none in the DFA: `A_CAP` is "INVISIBLE in nfa.c via `ast_bare`" (`src/ir/CLAUDE.md`); captures run on the VM; [ENG-TDFA] is not started | `grep -n 'INVISIBLE' src/ir/CLAUDE.md` |
| forward (property 6): subset construction, minimization | the priority subset DFA (`pcrec_build_dfa`, `src/ir/dfa.c`) | `grep -n '^void pcrec_build_dfa' src/ir/dfa.c` |
| the checker product (C3) | its width-1 instance only: `A_CTX` read on the DFA's class axis (`cond_family.md` M4: "the width-1 instance exists") | `cond_family.md` section 3, M4 row |
| emptiness of a product (XOR equivalence, [NEVER-MATCH]) | `pcrec_dfa_pair_matches_nothing` in `src/ir/dfa.c` | `grep -n 'pcrec_dfa_pair_matches_nothing' src/ir/dfa.c` |
| back to text (property 5) | planned only: `--emit-composed`, which the composer's header calls one of "§1.5's pattern-level extensions and are W1.4's, not W1.3's — none of them is spellable today" | `grep -n 'emit-composed' src/parse/rxt_compose.c` |
| AST kinds with no named part in section 4.1 | `A_ATOMIC`, `A_CALL`, `A_KRESET`, `A_EMPTY` | the kind grep |

The placement question of section 8.2 is restated against this table.

## 5. What is proved, and what is not

### 5.1 Proved (RUN, with oracles and mismatch counts)

| claim | program / evidence | subjects and oracles | mismatches |
|---|---|---|---|
| The form reproduces every printed ruled line it was given | predgraph1 RULED, 32 programs, WHOLE/SEARCHED/FIND-ALL (`pgraph_tests.out`) | the documents' printed answers | 0 (32 of 32) |
| Plain regex through the form matches PCRE | predgraph1 DIFFERENTIAL 1, 316 patterns | 30,652 runs vs libpcre2 10.46; 30,070 vs python `re`; 28,906 DFA-vs-backtracker | 0, 0, 0 |
| `P & Q`, `P & ~Q` evaluated as a product | predgraph1 DIFFERENTIAL 2, 83 programs built of 157 generated (74 refused: 68 operand-context, 6 nested lookaround), 7,553 subjects | WHOLE vs python `re`; SEARCHED vs andspike's libpcre2 callout oracle (2,548 runs with operand anchors or lookarounds excluded: the oracle cannot judge them) | 0 |
| Widening a result under `i` = "some re-casing is a member" | predgraph1 DIFFERENTIAL 3, 87 programs built of 154 generated (67 refused: 65 operand-context, 2 nested lookaround), 7,743 subjects | brute force over re-casings with python `re` | 0 |
| The evaluated form prints as PCRE text with the same answers | predgraph1 ROUND TRIP 2, 91 programs built of 155 generated (64 refused: 60 operand-context, 4 nested lookaround), 8,281 subjects | libpcre2 runs the printed text | set 0, preference 0 |
| Labels through `&` from BOTH sides, through `~` (cancelled), through tagged lookahead obligations and beside operand anchors, to a tagged DFA | predgraph2: 504 programs built of 690 generated (186 refused: RX 47, AND-LOOK 74 and AND-ANCH 57 operand-context; AND 8 too big), 20,664 subjects (`ptags_tests.out`) | libpcre2 WHOLE by `^(?:(?=(?:B)\z)(?:A))\z`; libpcre2 SEARCHED callout oracle; BT, a backtracker that runs the documents' definition | 0 in every population; label leaks from under `~`: 0 |
| Leftmost-first tagged DFA = PCRE2 captures on the captures-only class | capspike: 730 of 815 patterns admitted, 751,945 subjects (`studies/dfacap_spike/results/population_summary.txt`) | libpcre2, five ways incl. pcrec `--engine=vm` | 0 |
| Copies are an artifact of register naming; anchored machines need none | capspike F4: anchored copy-free 730 of 730; unanchored 695 of 730; registers after fixed offsets max 6 anchored, max 19 unanchored | `verify_fixed` and a colouring check, with plants | 0 violations (plants: 53-309) |
| Growth classes of 37 families; minimal counts checked two ways | predblow1 `growth.py` (`growth.out`, `RESULT: PASS`) | Brzozowski count vs pgraph's minimizer (265 DFAs, 0 differ); python `re` exhaustive to length 6 (26 patterns) | 0 |
| k-fold `&`: one product = k DFAs in lockstep = a lazy product = a python `re` lookahead spelling | this lane, `lockstep.py` (`lockstep.out`, `RESULT: PASS`) | 6,400 (k, line) runs on 2 x 400 seeded lines; this file's product + its own Moore minimization vs pgraph's `&` + its minimizer (14 pairs) | 0; 14 of 14 equal |

The refusal counts (added by the r118 revision, CLAIMSNUM-4; `pgraph_tests.out` lines DIFF2, DIFF3, ROUNDTRIP2;
`ptags_tests.out` lines RX, AND, AND-LOOK, AND-ANCH) mean that "0 mismatches" covers the BUILT programs only:
53 %, 56 % and 59 % of predgraph1's three generated `&` populations above (83 of 157, 87 of 154, 91 of 155) and 73 % of predgraph2's (504 of 690). The refused programs
are mostly the random generator putting an anchor or a lookaround at an operand edge (predgraph1 report,
DIFFERENTIAL 2); they are refused, not tested.

Every check above has plants, with two exceptions: predblow1's PREMISE is a re-run with no plant
(`predblow1_report.md`, its plant cell "— (a re-run)"), and lockstep's REACH is an observation, not a check
(`lockstep.out`: "REACH (observation, not a check)"). Section 8.2 builds a reading on REACH. The plants:

- predgraph1: 14 plants turn all 16 check families red;
- predgraph2: 15 plants, 54 families;
- predblow1: 7 of 7 plants caught;
- lockstep.py: 5 of 5 plants caught (section 6.4 says which two plants of a first version missed, and why).

**Premise re-runs on this box, today:**

- `pgraph.py quick` ends `RESULT: PASS` (1 s);
- `ptags.py quick` ends `RESULT: PASS` (16 s);
- predblow1's `growth.py quick` ends `RESULT: PASS` (186 s).

Logs are in scratch `predfind1/premise/`, not committed. The committed outputs named above are the record.

### 5.2 Not proved

- **Captures into a DFA through the whole family.** These were not built:
  - lookbehind with captures (ptags refuses `(?<=`);
  - `\b`/`\B` with tags (capspike has one-character context assertions; ptags does not);
  - anchors or lookarounds inside a lookahead body (both spikes);
  - label tests inside the product (both spikes);
  - FIND-ALL with tags (ptags);
  - an `&` spliced into a hole inside a larger regex. ptags: "the machine interface composes, but the splice was
    not written".
- **Emitted C.** All three spikes are interpreters. capspike's C cost is an ESTIMATE (its OPINIONS 4).
- **Alphabets.** The prototypes run over ASCII plus four code points plus one OTHER symbol (pgraph), or over bytes
  (ptags). There is no range-set alphabet and no UTF-8 byte level. Unicode growth numbers are pcrec's own
  (predblow1 "pcrec's own machines and caps").
- **Case beyond ASCII under widening.** It is built for three relations (`ascii`, `ucp`, `restrict`), but which
  relation a place uses is not ruled (predgraph1 limits table, "case beyond ASCII").
- **The worst theoretical growth.** The double-exponential lookahead witness and the non-elementary tower (a
  complement placed through an `&` hole and complemented again) were not constructed (predblow1 OPEN).
- **The size estimator** that predblow1 proposes is not built.
- **The cause of pcrec's `a.{n,}` refusal** is not read in code (section 6.5).

## 6. Costs and growth

### 6.1 The trouble forms, ranked

Ranked by measured growth (`docs/dev/lanes/predblow1_report.md` "THE TROUBLE FORMS"; numbers from `growth.out`; each count is the prototype's unless a row names pcrec's machine, as rows 1 and 8 do since the r118 revision, CLAIMSNUM-3):

| rank | shape | witness | growth |
|---|---|---|---|
| 1 | a counted stretch after an overlapping unbounded loop ("n-th from the end") | `a.{n}`, `x\w{n}`, `(a\|b)*a(a\|b){n}` | 2^(n+1) (the prototype's minimal search DFA for `a.{n}`: 32,768 states at n = 14); pcrec's cap is hit at n=14-15 (pcrec stays DFA for `a.{n}` at n = 14 and goes to the VM at n = 15, `growth.out` PCREC; the prototype's count at n = 14 is already over 32,000, so pcrec's machine is not the prototype's: why is not read in code, as for `a.{n,}` in section 6.5) |
| 2 | complement of an AMBIGUOUS pattern | `[ab]* & ~[ab]*a[ab]{n}`: 9, 33, 513, 32769 | 2^(n+1): the cost of determinizing B; complementing a DFA is free |
| 3 | many operands: k-fold `&` of filters, k stacked lookaheads | `(?s:.)*a(?s:.)* & ...`: 4, 16, 256 at k = 2, 4, 8 | 2^k in the NUMBER of operands |
| 4 | lookarounds whose bodies carry an overlap tail | `.*(?=a.{n}b).*` 2^(n+1)+1; `(?<=a.{n})b` 3 x 2^n | exponential |
| 5 | exponential on the construction path only | `a.{n,}`: minimal 18 at n=16, built 262,145; numeric hole `<N`: built linear in N's value, minimal logarithmic | the algorithm's, not the language's |
| 6 | polynomial | independent counts `&`: n(n+1); nested counts `(a{n}){n}`: n^2 | |
| 7 | linear | any single count (the prototype's minimal DFA, whole or search: `a{n}` and `a{n,}` searched are 5, 9, 17, 33, 65 states at n = 4..64), disjoint tails, windows `{0,n}`, anchored tails, literal alternations, holes with n values | |
| 8 | constant | loops; in the prototype's minimal search DFA, a count whose end nothing checks: `a{0,n}` 1 state and `a{1,n}` 2 at every n. pcrec's own forward machine is constant for `a{n}` as well (2 states up to n = 5000, `growth.out` PCREC), a different machine from the prototype's | |

predblow1's answer to the owner's example: "in a search, `a{1,3}` and `a+` cost the same 2 states". Anchored, the
cost is `a{1,100}` 102 states against `a+` 3. "Neither is the trap."

Its steering proposals (not rulings) are listed in section 8.1 under the size policy.

### 6.2 Captures' cost

| source | measurement | reading |
|---|---|---|
| capspike F5 | anchored tagged/untagged states: median ratio 1.00, p90 2.00, exactly 1.0 for 454 of 730; unanchored p90 2.25; worst `(a)(b)?(c)?...(j)?` 513 tagged vs 11 untagged ("unset" is a constant in the state, so each optional group doubles) | linear forms carry captures almost free; optional groups double |
| predblow1 CAPTURES (`growth.out`) | `(a\|b)*(a)(a\|b){n}`: untagged 12, 48, 768; tagged 28, 112, 1792; copies 68, 437, 11684. `(a{0,n})(a{0,n})` and `((\w+)\s){n}`: tagged = untagged, 0 copies | captures leave linear forms alone and multiply exponential ones (about x2.3) |
| predgraph2 F3 | tags on the LEFT of `&` (F4 family): linear; tagged/untagged 7/5, 11/7, 15/9, 19/11, 23/13 at k = 1..5 (x1.40 to x1.77, tending to 2; `ptags_tests.out` GROWTH F4). Tags on the RIGHT (F2 family): 2^(k+1) tagged against k+1 untagged; two-pass: (k+1) + 2(k+1). `~` (F6): tagged = untagged | the right side's labels are the one place where the product itself multiplies; a second, anchored pass removes it |

### 6.3 k-fold `&`: the JSONL table

The manager's measurement (journal `docs/dev/pred/journal.md`, 2026-11-30 entry). These are re-run identically by
this lane's check PREMISE in `lockstep.out`.

- The rows are the frozen draft's §12.1 E-JSONL rows (`json.row(...)`) written as regex.
- The date range is approximated by `2024-0[1-3]-(0[1-9]|[12]\d|3[01])`.
- Each value is the minimal DFA of `/row1/ & ... & /rowk/`, judged whole.

| k (rows) | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| minimal states | 63 | 150 | 350 | 786 | 1,714 | 3,618 |

E-JSONL itself is k = 3: 350 states.

The manager's hand-worked argument (the manager's reading; its only source is the journal, and it is NOT measured here: nothing in `lockstep.out` counts the classes per subset): the 2^k factor is the LANGUAGE's own, not the
construction's. Every subset of satisfied rows is a distinct Myhill-Nerode class, because which rows still hold
changes which suffixes complete the line.

This lane adds one fact that agrees with that argument. In all 16 measured (family, k) cases, the reachable product
of the k minimal operand DFAs is already minimal, with every tuple holding a dead operand state merged into one dead
state (`lockstep.out`, line "REACH", an observation, not a check). So no smaller SINGLE DFA exists for these
languages. That is not a bound on every form: the lockstep set of section 6.4 (b) holds the same JSONL language at
k = 8 in 461 states (11,224 table entries) against the product's 17,474. The reading that follows is this lane's,
from 16 cases in two families: an escape must change WHAT is materialized (one machine or several), not how it is
minimized.

### 6.4 The lockstep measurement (new)

`docs/dev/lanes/predfind1_evidence/lockstep.py`, output `lockstep.out` (`RESULT: PASS`).

Setup:

- Two families, k = 1..8, judged WHOLE (the line is the stretch).
- JSONL: rows 1-6 are the manager's. Rows 7-8 were ADDED by this lane (`svc` in `"auth"|"billing"`, `lat` >= 100)
  to reach k = 8; they are not the draft's.
- CONTAINS: predblow1's k-fold family, written with `.` (no `s`), so a newline makes a dead state. Hence 2^k + 1
  here against predblow1's 2^k with `(?s:.)` (section 9).
- Line sets: 400 seeded lines each.
  - JSONL: seed 20261130, 58,109 bytes, longest line 198.
  - CONTAINS: seed 1130, 9,007 bytes, longest line 40.
- "Classes" are symbol classes over the prototype's alphabet, merged where every state agrees. "Table" is
  states x classes. A UTF-8 byte table is not measured.

**JSONL** (`lockstep.out`, first FAMILY block):

| k | (a) product: minimal states x classes = table | (b) lockstep: sum of states, sum of tables | (c) lazy: states visited of reachable (transitions built) | lines holding | steps per byte (a) / (b) |
|---|---|---|---|---|---|
| 1 | 63 x 26 = 1,638 | 63, 1,638 | 52 of 63 (170) | 294 / 400 | 1 / 1 |
| 2 | 150 x 28 = 4,200 | 122, 2,995 | 128 of 150 (387) | 221 | 1 / 2 |
| 3 | 350 x 31 = 10,850 | 181, 4,470 | 297 of 350 (916) | 152 | 1 / 3 |
| 4 | 786 x 34 = 26,724 | 238, 5,895 | 649 of 786 (1,993) | 114 | 1 / 4 |
| 5 | 1,714 x 37 = 63,418 | 293, 7,270 | 1,378 of 1,714 (4,166) | 85 | 1 / 5 |
| 6 | 3,618 x 37 = 133,866 | 345, 8,362 | 2,815 of 3,618 (7,374) | 68 | 1 / 6 |
| 7 | 8,258 x 37 = 305,546 | 407, 10,036 | 6,295 of 8,258 (12,843) | 47 | 1 / 7 |
| 8 | 17,474 x 37 = 646,538 | 461, 11,224 | 11,540 of 17,474 (20,045) | 33 | 1 / 8 |

**CONTAINS** (`lockstep.out`, second FAMILY block):

| k | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| (a) minimal states / table | 3 / 9 | 5 / 20 | 9 / 45 | 17 / 102 | 33 / 231 | 65 / 520 | 129 / 1,161 | 257 / 2,570 |
| (b) lockstep states / table | 3 / 9 | 6 / 18 | 9 / 27 | 12 / 36 | 15 / 45 | 18 / 54 | 21 / 63 | 24 / 72 |
| (c) lazy visited of reachable | 2 / 3 | 4 / 5 | 8 / 9 | 16 / 17 | 32 / 33 | 64 / 65 | 128 / 129 | 256 / 257 |

Answers:

- (a), (b), (c) and the python `re` spelling `\A(?=(?:row1)\Z)(?=(?:row2)\Z)...` agree on every line: 0
  mismatches over 6,400 (k, line) runs (check ANSWERS).
- The population check confirms that every (family, k) has holding and failing lines and, for k >= 2, lines that
  fail ONLY on operand k. For JSONL that is 73, 69, 38, 29, 17, 21 and 14 lines for k = 2..8. So every operand
  is exercised.

What it shows. These readings are this lane's, from the numbers above.

- **Table size.** The product's states grow about x2.1-2.4 per JSONL row, and its table about x2.1-2.6 (ratios
  2.56, 2.58, 2.46, 2.37, 2.11, 2.28, 2.12): 646,538 entries at k = 8. The lockstep
  tables grow by one operand's table per row: 11,224 at k = 8, 58 times smaller. On CONTAINS the gap is 2,570
  against 72.
- **Per-byte work.** It is the price of lockstep: k table steps per byte against 1. Neither form stopped early
  on these seeded lines (steps per byte print as 1.00 and k.00, to two decimals). The cause, a reading of this
  lane's and not measured: JSONL lines rarely die before their end, because every row admits any member until the
  closing brace. On these lines early exit saved nothing countable.
- **Lazy product.** On 58,109 bytes of JSONL it visited 11,540 of the 17,474 states at k = 8 (66%) and built
  20,045 transitions. On
  CONTAINS the lazy product visited every state but one (the dead state, unreachable on lines without `\n`).
  On these 400 seeded lines (generator-made, not a real log) the lazy cache did not stay small; this lane's reading
  is that it would not wherever every subset of rows can occur. A lazy cache is bounded by the input, not by the
  language.
- **The two-level choice main faces** (MAIN question, section 8.2): one table of 2^k-ish states and 1 step per
  byte, or k small tables and k steps per byte, or a cache in between. The measurement gives the sizes. It does
  not give speeds: no C was emitted or timed.

The check design:

- MIN-INDEP compares this file's own product + Moore minimization with pgraph's `&` + its minimizer (14 pairs,
  all equal).
- LAZY compares the lazy cache's visited set with a replay through the explicit product.
- PREMISE re-runs the manager's six numbers.
- Each check has one plant, run as a `quick` subprocess.

A first version planted "product not minimized" and "ts month range 0[1-6]". Both MISSED:

- The dead-collapsed reachable product is already minimal (the REACH finding above), so skipping minimization
  changed nothing.
- The month range does not change the state count.

The plants were replaced: no dead-collapse and no minimization; and the ts day written `\d\d`. Both now turn their
checks red. The `nominprod` plant also turns PREMISE and LAZY red, because those read the same counts.

### 6.5 Where pcrec's cap binds today

From `docs/dev/lanes/predblow1_report.md` "pcrec's own machines and caps" (main tree `build/pcrec`, read-only;
caps read from `src/core/limits.def`):

- **The caps:**
  - table DFA 32,000 states (not raisable);
  - table entries (states x classes) 2,000,000 (`PCREC_MAX_TABLE_ENTRIES`; added by the r118 revision,
    CLAIMSNUM-7: the cap a table figure such as section 6.4's is compared with);
  - computed-goto DFA 10,000 (raisable);
  - subset elements 48,000,000;
  - the auto route's attempt budget 30,000,000 elements;
  - context atoms 16 per machine.
- **What happens over a cap:** `--engine=auto` falls back to the VM with an `engine_why` stamp, and
  `--engine=dfa` refuses.
- **Where it binds:**
  - `a.{n}`: DFA through n=14, VM from n=15 (`growth.out`: "dfa overflowed: >32000 states");
  - `(?:a|b)*a(?:a|b){n}`: VM at n=14.
- **For comparison, the JSONL product:** at k = 7 it is 8,258 states; at k = 8 it is 17,474 (section 6.4, over
  the prototype alphabet). Both are under 32,000; only k = 8 is over the computed-goto 10,000. The k = 8 table,
  646,538 entries over 37 classes, is under the 2,000,000 table-entry cap. This comparison is this lane's reading. The prototype's alphabet is not pcrec's byte alphabet.
- **An observation for main to read in code:** pcrec refuses `a.{n,}` at n = 16 (`growth.out`: `a.{n,} byte
  n=16 engine=vm ... why="dfa overflowed: >32000 states"`). Its minimal match-end DFA has 18 states, and pcrec
  itself builds a 10-state forward machine at n = 8. predblow1's inference, "consistent with every number, not
  read in the code": the cap binds on the construction BEFORE minimization, which for pgraph is 262,145 subsets at
  n = 16. UNCONFIRMED. Main reads `src/` to confirm.

## 7. Literature: where the form agrees and departs

Sources are cited by their keys in `REFERENCES.md`. Notes are from `docs/dev/pred/literature.md` (lane predlit1).

| prior art | what it does | the form agrees | the form departs |
|---|---|---|---|
| RE# [Var25a+] (with [Var23+], [Zhu24+], [Zhu25+]) | the only shipped engine with `&`, `~` and lookarounds; symbolic derivatives; lookarounds restricted to the outer edges (normal form `(?<=B)·E·(?=A)`); negative lookaround as complement; LEFTMOST-LONGEST | `&`/`~` evaluated where written and nesting anywhere; edge lookarounds of an operand are a stretch question in both | the PCRE base: RE# chose POSIX to keep Boolean laws. Its §7: "It is unclear how to support extended Boolean operators in backtracking in the first place and what their intended semantics would be". The form has a definite answer ("the left side decides"; B judges the stretch) and must NOT apply distributive/ACI rewrites to preference-carrying operands (literature synthesis). RE# lets an edge lookaround see outside the span; the form refuses such a path (operand-context) |
| .NET NonBacktracking [Mos23+] | PCRE preference compiled into a DFA-cacheable derivative matcher: ordered alternation, "high-nullability", pruning; anchors as location context | PCRE preference survives determinization: the form's priority NFA plus ordered subset construction is the same claim (and capspike's 0 mismatches) | no `&`/`~` in its PCRE mode: INFERRED, not sourced (from literature.md's "the only shipped engine with `&`, `~` and lookarounds" for RE#, which is about the three together; literature.md's [Saa19+] entry says its predecessor had an "experimental intersection encoded via conditionals that clashed with conditional semantics and was never evaluated"). [Mos23+] §3.7 notes unrestricted lookarounds would lose input-linearity. The form keeps lookarounds as checkers in a product (a DFA, at a state cost) |
| Mamouras-Chattopadhyay [MC24] | unrestricted lookaround by evaluating each lookaround bottom-up into per-position ORACLE tables consulted by oracle-NFAs; O(m·n); a single whole-pattern DFA needs doubly-exponential size in the worst case | the per-component view: a lookaround is its own small automaton (the form's checker; cond_family.md C3 rows) | the form folds checkers INTO one product DFA by default; [MC24]'s oracle tables are the lockstep/lazy alternative of section 6.4 for lookarounds, not built. [BP24] is the same architecture for JavaScript |
| Sulzmann-van Steenhoven [SS14] | `&`, `~` and named submatches under a greedy left-most policy: "Operation ¬ effectively cancels any submatchings which arise below negation"; `&` composes both operands' captures; duplicates keep-leftmost | `~` cancels labels (predgraph2 NOLEAK 0); `&` joins B's labels; B's first parse (predgraph2 F1 option (a)) | none found on labels; [SS14] is a lexer (whole-token), so the SEARCHED and operand-context questions are not in it |
| TDFA [BT22] (with [Lau00], [Tro19]) | tags to registers with set/copy ops; for leftmost-greedy, the state carries an ORDER over NFA configurations | ordered thread lists as state identity (capspike, predgraph2); tags on epsilon edges | the form needs two definitions TDFA does not carry: B's ordered tagged checker inside `&`, and first-path obligations with a shadow set for lookaheads (section 4.3). capspike F4's fixed-offset classes and colouring may or may not equal [BT22]'s own optimizations (not compared, capspike OWED) |

Two more literature points bear on main's choices:

- **The text direction (property 5) is exponential in general.** [GN12]: `~r` written as a plain regex needs
  double-exponential size, and `r1 & r2` exponential. [GH14]: automaton to regex is exponential, and
  state-elimination order dominates. predgraph1 measured it: PCRE text of `/[ab]*/ & ~/[ab]*a[ab]{n}/` is 254
  characters at n=1 and 817 at n=2, and n=3 did not finish within minutes in Python. [RShir] (Rust's HIR) says the
  same of its own printer: the output "may look very different (and potentially not practically readable by a
  human)".
- **Big alphabets.** Symbolic automata and minterms ([DV17], [Owe09+] derivative classes, [Sta21+]) are the
  standard answer to Unicode classes in products. [RAdfa] refuses Unicode word boundaries in its full DFA
  for state cost. [Cox10] records RE2's choice to keep `(?i)` as a flag bit rather than expanding classes.

## 8. Open decisions

None of these is ruled. Each OWNER question has a witness the owner can be shown, except ahead-placement (section
8.1, added by the r118 revision). Each MAIN question is
architecture.

### 8.1 OWNER questions (semantics; NOT RULED)

**and-edge-mark: whose case mark does a letter made by `&` carry?**

- Witness (predgraph1 limits table). Under rule (a), the left side's mark:
  - `/(?i)${/[a-z]x/ & /(?-i)[a-z]x/}/` WHOLE `AX` HOLDS;
  - swapped, `/(?i)${/(?-i)[a-z]x/ & /[a-z]x/}/` FAILS.
  - That breaks core/filters/and's "`&` is symmetric for whether a program holds" under an explicit flag.
- Under rule (b) (`own` if own on either side's path, B run as an NFA in the product), both orders FAIL. Both
  rules keep RULED 32 of 32 and every differential (`pgraph_tests_markeither.out`).
- Options: (a) the left side's; (b) own on either side; (c) a compile error or warning when the marks differ.
- predgraph1 leans (b). predgraph2 adds: its construction already runs B as an ordered thread list, so with tags
  rule (b) "costs nothing extra in the product shape".
- NOT RULED.

**widened-labels: what labels does an explicit `i` over a result report?**

- Witness (predgraph1): `/(?i)${/(?<c>a*)(?<e>A*)/ & /.{3}/}/` on `aAA`. The form reports `c` = `aAA`, `e` empty
  (the first path of the WIDENED graph). The member `aAA` itself has `c` = `a`. So the form's labels can match no
  member's.
- Options: (a) the widened graph's first path (built; a tagged product reports it with no extra machinery,
  predgraph2); (b) the labels of the member reached by A's order (needs a search over re-casings; costly; not
  built).
- NOT RULED.

**look-label-past-stretch: may a lookahead's label reach past the operand's stretch?**

- Witness (predgraph2): `/(?=(?<x>a+))a/ & /a/` on `aa`. `x` would be 0..2, past the stretch `a`. Refused.
  `/(?=a+)a/ & /a/` builds.
- Options: (a) the operand-context error (built; keeps "an operand's answer depends only on its stretch" for
  labels too); (b) allowed, reading the real subject (PCRE's value); (c) clip the label to the stretch.
- predgraph2 leans (a). core/principles/conservative-first (ruled, section 3) bears on it: option (a) is the
  conservative route, so the cell is a CONFIRM candidate under that principle rather than an open choice
  (predfix118's reading, from review r118 READER-7).
- NOT RULED.

**minus-i-over-result: what does an explicit `-i` at a place do to a result of `&`/`~`?**

- Asked of the owner and not answered (record, "2026-11-30 OWNER, a REQUEST for a consistency review ...
  (minus-i-over-result asked, NOT answered)").
- Witness (predgraph1): C := `/[a-z]x/ & /ax/` in a file `@options(i)`. `/${C}/` holds on `AX`; `/(?-i)${C}/`
  holds on `ax` only.
- With C := `/[a-z]x/ & /Ax/`, the answer follows the and-edge-mark rule. Rule (a) keeps `ax`, and swapped keeps
  `Ax`. Rule (b), with both spellings, keeps nothing either way.
- Options: (a) narrow to the spelling the mark rule keeps (built); (b) a no-op (a result is a set); (c) a compile
  error.
- NOT RULED.

**right-labels-pass: are the right side's labels found in the product, or in a second pass?**

- Witness (predgraph2 F3/F4): F2 family `/[ab]*/ & /([ab]*)(a[ab]*){k}/`. One-pass tagged states are 2^(k+1)
  (64 at k=5). Two-pass is (k+1) + 2(k+1) (6 + 12 at k=5).
- predgraph2 classes this as "an implementation choice, not language". What the owner is asked is only that the
  language's definition stays stretch-local, so that it does not forbid the second pass. B's labels are "B's
  first whole path on the stretch, in B's order" (predgraph2 F1 option (a)). predgraph2 proposes stating that
  rule in core/filters/and in so many words.
- Options for the rule: (a) B's first whole path (built; the only one with a one-line PCRE spelling, `(?=(?:B)\z)`);
  (b) B's last path; (c) POSIX parse; (d) no B labels when B is ambiguous.
- NOT RULED.

**size-policy: what does the language do when a piece is large?**

The owner's goal "all dfa unless specified by user" plus his growth question make this a language question as well
as a build one. predblow1 "STEERING" proposes six things (proposals, not rulings):

1. a compile-time size ESTIMATE per piece from shape alone (the overlap test, counts multiply, k operands add k
   bits; not built);
2. a WARNING naming the piece, its cost, the cap and the ways out;
3. a DECLARED BUDGET per file or per piece, with a compile error past it;
4. a LAZY DFA as the declared alternative to the VM (keeps "all DFA" semantics; bounds states by the subject);
5. automatic VM fallback only when the user allows it;
6. fix the construction path first (`a.{n,}`, numeric holes) so small languages never warn.

This lane adds a seventh, from section 6.4:

7. LOCKSTEP: k operand automata run side by side instead of one product. Same answers, k steps per byte, tables
   summed instead of multiplied.

Witnesses: section 6. Answer-preserving rewrites exist only for the overlap family (unbound the tail, or move it
into a checker). Possessive and atomic forms change the answers (predblow1 STEERING table, checked on python `re`
and libpcre2).

The language-side question is which of 1-7 are part of the LANGUAGE (a user-visible estimate, warning or budget,
or a user's opt-in to lazy, lockstep or VM) and which are the build's silent choice. NOT RULED.

**Also carried, from the spikes, for the owner's queue** (predgraph1 "OPEN"):

- no-flag-nonregular-and (is line 4 about forming a pattern or about matching?); a CONFIRM candidate under
  core/principles/conservative-first if the refusal is the conservative reading (predfix118's reading, READER-7);
- finite backreferences (judge "regular" by syntax or by language);
- the case relation an `i` at a place uses beyond ASCII (the place's, or each literal's);
- whether "back to text" is a contract or a view.

The last one bears on property 5. predgraph1 states no lean on it: its limits table lists "(a) a view only: may be
large, printed on request" as the first of three options (`predgraph1_report.md`, row "evaluated text size"). The
owner's own words for property 5 are "it can be converted back to text patterns for examination" (section 2.1). So
the cell can be put to him as a CONFIRM of a view, with the reason that exact text can be exponential (section 7)
(predfix118's reading, from review r118 CLAIMSREC-1 and READER-9). A sibling on pcrec's side: the planned
`--emit-composed`, a text printer for a composed tree (section 4.5).

**Three siblings of case-flag-by-spelling, and the lookahead operator's placement** (added by the r118 revision,
READER-6). The case-flag-by-spelling ruling says of them: "NOT ruled with it: minus-i-over-result; r117 item 2's
(a) an `&` inside regex text, (b) the `!^` operator, (c) a mixed `|` expression (each to be derived from
"evaluated where written / where placed", the manager's reading, and told)" (record, "2026-11-30 OWNER RULING —
case-flag-by-spelling"). Each decides whether a node of the form is evaluated where written or kept as syntax until
placed. The witnesses are review r117's (draft `crit-predconsist/review.md` in scratch, item 2; that review is filed
with the next fold lane); no run was made for this document.

- **flag-over-text-and** (r117 item 2 (a)): "with the `&`-in-regex switch on, `/(?i)[a-z]x&[A-Z]x/`: PCRE scope
  would give each side the flag (`ax` matches, the rule just retired), the hole rule gives nothing. No sentence
  decides it". NOT RULED.
- **flag-over-not-ahead** (r117 item 2 (b)): "the `!^A` operator is neither regex text nor `&`/`~`. `x !^/ab/ ..`
  as regex text refuses `xAb`; as a widened complement accepts it". Moved here from section 9.2, where the first
  version filed it as a build gap. NOT RULED.
- **case-flag-mixed** (r117 item 2 (c)): "`(/[ab]{2}/ & /a./) | /x(?!ab)../` under `(?i)`: per branch or the
  whole?" NOT RULED.
- **ahead-placement**: the ruled lookahead operator (core/patterns/lookaround/ahead, ruled 2026-11-27: "`^A` looks
  ahead, A matching from here and consuming nothing; `!^A` is its negative") is evaluated where written, as `&` and
  `~` are, or kept as syntax until placed, as a lookaround inside regex text is? flag-over-not-ahead is its case
  consequence for `!^A`. No witness run. NOT RULED.

**The owner's "what level" question is main's to answer.** His words (record, "2026-11-30 OWNER, a REQUEST for a
consistency review and a QUESTION on implementation"): "could i please have a summary level description on how some
of these operators are planned to be implemented and what the output would look like? what level are they going to
be performed over? ast, graph, textual, or other?" The record classes it as "a QUESTION to the manager", not a
ruling. It is not an owner cell: main's architecture note is its natural answer (section 8.2, the placement
question), and the record of the r118 dispositions says so: "His "what level" question (2026-11-30) is recorded as
one main's architecture note answers."

### 8.2 MAIN questions (architecture; main's to decide)

**Where does the form sit against the stream manifesto and today's IR?**

- Today: APPROACH.md section 2 describes "a single program form (an NFA-with-instructions graph ...)" with `char`,
  `class`, `split`, `jump`, `save`, `assert`, `backref`, `repeat` nodes. Both engines lower from it.
- The agreed end state (D185; `docs/design/stream/manifesto.md` section 2) is one instruction stream with a front
  end ("parse, IR, the analysis passes, the facts"), a planner and a back end. Automaton records there have
  declared exits: "commit to one end, enumerate ends in preference order, act as a gate, test existence, or report
  a tagged end".
- The graph form as built is a front-end object. It holds syntax, boxes and evaluated automaton regions, and
  "forward" (property 6) is lowering into the IR or stream.
- Today's code (section 4.5, added by the r118 revision, READER-2): the parse already yields an AST between the text
  and the NFA, and most of the form's syntax nodes and boxes are AST kinds today. What the AST has no place for is
  the case mark and kept spelling (folded at parse, D23), the hole, the unevaluated `&`, and an evaluated automaton
  region inside the tree. The composer (`src/parse/rxt_compose.c`) already settles a definition in its own file and
  places it with label tiers, the existing sibling of resolve-then-insert and one-scope-rule; its planned
  `--emit-composed` is a sibling of property 5.
- Things main must place:
  - the form's relation to today's code, restated against the AST and the composer rather than APPROACH.md's IR
    alone: is the form today's AST with new kinds and a widened leaf, a separate tree between the text and the AST,
    or something between the AST and the NFA? (The three shapes are this revision's restatement of the first
    version's "replace the IR, precede it, or extend it", unranked; READER-2's own reading is the first: "new AST
    kinds (hole, evaluated region) + a WIDENed leaf (case mark) + the composer's hole path", the critic's reading.)
  - where the case mark lives against D23's parse-time fold (READER-3): does the form keep marks only until a
    pattern is placed and then fold as today, and do pcrec-side patterns (no predicate syntax) keep folding at
    parse as D23 rules?
  - which part owns `&`/`~` evaluation: the front end, or the planner (as an automaton-record choice)?
  - whether a checker is a stream record of its own (a "gate" exit) or is only ever folded into a product.
- Manifesto principle 9 ("every seam is a document") applies to property 5: the form's text forms are a natural
  serialization of a seam. Principle 6 ("General mechanisms, not special cases") applies to the shared/predicate
  split the owner named.
- D196 addendum 2 (section 3) names the form's pcrec-only clients, which need no predicate syntax: (1) regular
  lookarounds lowered to intersection-family nodes so they leave the VM, in "declared variants of ONE mechanism:
  exact span, lookahead's prefix form, lookbehind's backward form"; (2) XOR as the pattern-equivalence tool
  (`--compare X Y`, "via the never-match fact"), also usable to prove an optimizer rewrite. These are the
  pcrec-side reasons the form is shared, ruled before the 2026-11-30 proposal.
- The placement sentences above are this lane's reading, not a proposal.

**Which direction does a lookaround run in the product?** (added by the r118 revision, READER-4)

- The spikes evaluate every lookaround FORWARD: a lookahead is an obligation started at its point and decided by
  its first path (sections 4.2 and 4.3). That is the spike's mechanism.
- The chartered row [ENG-LOOK] (STATE:not-started) names a different MECHANISM for the same construct: "the PRODUCT
  of the main automaton with each assertion body's recognizer (Σ*·L forward; reverse(L)·Σ* in the reverse machine),
  folded in during determinization so an assertion is a predicate on the product state; bounded lookahead in the
  forward pass as a k-byte delayed acceptance; unbounded lookahead in the forward pass DROPPED (superset — sound for
  end-finding) and resolved in the reverse pass or by the VM". `cond_family.md` C3's second row is the same
  ("[ENG-LOOK]'s delayed acceptance"), and C4 runs "backwards for lookbehind (A-REV)" on the VM side.
- D196 addendum 2 names "lookbehind's backward form" among its declared variants.
- [VLOOKBEHIND] is STATE:started: stage 1 landed (D189, bounded variable-width lookbehind on the VM); stage 2 waits
  on "the re-check critic round on the stage 2 design" (its row). `cond_family.md` M6 (the reverse run hosted in a
  VM body, `docs/design/stream/arev.md`) is "its DFA-checked successor" (`cond_family.md` section 6, the D189 row).
- The remodel overlap: `cond_family.md` section 5 gates the checker product on "D153 (remodel first: the product
  touches `src/ir/` DFA construction, which [STREAM] A-REV's record also touches, so the remodel-overlap column is
  NOT empty)", and section 6 lists "D153 (remodel first) | the product's DFA-construction site overlaps [STREAM]'s
  A-REV". An architecture note on the form registers that overlap.
- MAIN's question: which direction, and which mechanism, does each lookaround take when it is folded into a
  product: the spike's forward first-path obligation, [ENG-LOOK]'s delayed acceptance with a reverse pass, A-REV's
  reverse run, or declared variants of one mechanism as D196 addendum 2 puts it? The spikes measured only the
  first.

**One merged product, or lockstep?**

- Section 6.4 measures the sizes: at k = 8 JSONL, one table of 646,538 entries against eight tables totalling
  11,224, at 1 step per byte against 8.
- cond_family.md C3 describes ONE product; [MC24]/[BP24] describe per-component oracles.
- This lane's reading: choosing between them is an admission/planner question in the stream's vocabulary (one
  automaton record, or k gate records over one stretch). That places the choice in the planner; whether it belongs
  there is itself main's. Main also decides whether the choice is per program and priced (M10, "size
  ladder and pricing") or fixed.
- Not measured: emitted C and run time.

**A lazy DFA?**

- pcrec has none today (predblow1 STEERING item 4).
- Measured visits: predblow1 `a.{12}` visited 4,524 of 8,193 states on a 20,000-character subject. This lane's
  JSONL k = 8 visited 11,540 of 17,474 on 58,109 bytes.
- A lazy DFA is a run-time cache in the generated artifact. pcrec emits self-contained C with "no runtime
  interpreter" (root CLAUDE.md). Whether a cache-building matcher fits that promise is main's question (this
  lane's reading).

**The cap before minimization.**

- Confirm or refute predblow1's inference that pcrec's 32,000-state cap binds on the subset construction before
  minimization (section 6.5, `a.{16,}`).
- If confirmed, predblow1's steering item 6 (minimize as you go, or build counts as counters: APPROACH.md's
  bounded-repeat item; the plan row that is home to "counts as counters" is [ENG-COUNT], section 8.3) is a pcrec
  fix on its own, with a measured need.
- The products of section 6.4 are minimal as reached (REACH, an observation with no plant, section 5.1). A build that minimizes the OPERANDS first and keeps
  dead-collapse is therefore already minimal on these families (this lane's reading, measured on 16 cases).

**Unicode alphabets as range sets.**

- Both spikes use small alphabets. Two routes are on the record for a product over Unicode, and choosing is main's:
  - range-set (minterm) alphabets, the literature's standard answer ([DV17], [Owe09+]);
  - pcrec's own route today: byte equivalence classes over UTF-8 bytes ("Byte equivalence classes are computed
    first so DFA tables are ncls-wide", `src/ir/CLAUDE.md`), and ISLAND machines in which "a non-ASCII CHARACTER is
    one symbol (`N_WCHAR`, the character atoms ...)" where a context set is not byte-expressible.
  The first version said a product over Unicode "needs" the first route; that was this lane's reading, and the
  second route was not weighed (review r118 READER-8).
- pcrec's Unicode classes bind on EMITTED SIZE before states: `\p{L}{n}` utf8 is refused at n=4 and 16 for 1.37 MB
  and 5.7 MB of C, over the 1 MB limit (predblow1).
- How the form's character edges carry sets (code-point ranges, then UTF-8 at lowering?) and how the case mark
  meets a range set are main's.

**Tags as a seam now, or later?**

- `docs/design/dfa_engine/dfa_captures_research.md` section 0 recommended: "keep [ENG-TDFA] unscheduled. Let [COND-FAMILY]'s
  checker product go first ... but design the product's state identity so a per-thread tag map can be added later
  (a seam, not a build)".
- The owner's 2026-11-30 proposal asks for the form to be "designed with captures in dfa as a target".
- predgraph2's two changed definitions (section 4.3) are what the SPIKE'S MECHANISM needed for that seam; the
  first-path obligation is a forward mechanism, and the direction question above may replace it. Main decides how
  much of the tagged identity the first build carries. The ordered thread list for B and the obligation's first-path
  rule change the product's state key even when no tag is present: the `purestrict` and `bdedup` plants show each
  matters.

### 8.3 The family: siblings, the general form, unlocks

Added by the r118 revision (READER-5). The general form, as the record already states it: ONE checker product
(`cond_family.md` C3, a declared (start, read) table), with complement as the same product with the checker's accept
inverted, and its VM-side twin C4 using "the same checker automaton, so one checker serves both engines". The form's
operators are one client of that product. The rows below share the form or the product. Each is given with its own
row's trigger or next step, quoted; the list is unranked and schedules nothing.

| row or ruling (state) | what it shares with the form | its own trigger or next step |
|---|---|---|
| [ENG-LOOK] (not-started) | the first (start, read) row: capture-free lookarounds (D193 answer 1); the direction question of section 8.2 | D77's re-count (`cond_family.md` section 5, section 3 above); the row: "selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded" |
| [POSTFACT] (not-started) | "It shares ONE product construction with [ENG-LOOK] (build it once for both) and its operator vocabulary with [CLASS-SETOPS]" (2026-11-06, Frank "Yes") | the row: "discussion with Frank: syntax/module (a non-PCRE extension, D26), placement semantics, the three tiers below" |
| [CLASS-SETOPS] (not-started) | sets of CHARACTERS "evaluated in the parser into one class node"; "Shares its OPERATOR VOCABULARY and semantics (intersect, subtract, nest) with [POSTFACT]'s string-level `~`/`!~` ...; the implementations stay separate" | the row: "starts on Frank's word" |
| [NEVER-MATCH] (not-started; a first piece built by lane nevermatch) | an empty product is a never-matching pattern (`cond_family.md` section 5: "[NEVER-MATCH] (empty product)"); `pcrec_dfa_pair_matches_nothing` is the existing emptiness test (section 4.5), which D196 addendum 2's XOR equivalence reads ("via the never-match fact") | the row: "(D77) a corpus count of provably dead patterns/branches that shows in size or compile time, or span_arms L1's landing"; its 2026-11-19 note: "the L1 half of this trigger FIRED with L1's build" |
| XOR / `--compare X Y` (D196 addendum 2; no plan row of its own) | a Boolean operator of the form with a pcrec-only client: pattern equivalence, "also usable to prove an optimizer rewrite" | none recorded; [AUTOMATON-KIT]'s sampling unlock names a "D196 --compare counterexample" as one use |
| [ENG-COUNT] (not-started) | the home of "counts as counters" (section 6.1 rank 5, steering item 6): "a hybrid COUNTING form — a DFA for the body plus a counter" is its option (b) | the row: "selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded"; "MEASURE FIRST (D77)" |
| [ENG-TDFA] (not-started) | the form's tag edges have a second use beyond captures: "(1) START tags recover a match's start inside the forward scan with no reverse pass" | the row: "Opens only on Frank's word." |
| [AUTOMATON-KIT] (not-started; found by this revision, not named by the review) | "a plain automaton toolkit layer: generic graph algorithms over one simple automaton", its next step listing "generic reachability, SCC, product, complement, reversal, Hopcroft"; its survey: "no product/intersection/complement/dominators/graph reversal" today | the row: "filed, NOT SCHEDULED: attached to the [COND-FAMILY] body of work ...; PREREQUISITE of the [COND-FAMILY] predicate base; first client [DFA-MIN-FAST]" |
| manifesto F2, a second front end | F2's beneficiaries include "a second syntax": the predicate language is one, and the form is front-end material (section 8.2). Manifesto section 4 HOLDS "the per-part oracles (a stream interpreter for the planner and back end, an IR-level executor for the front end)"; the spikes' interpreters (pgraph, predgraph2's BT) are prototypes of such an executor (the critic's reading, READER-5) | "HELD until a measured need, each with its trigger in the roadmap" (manifesto section 4); no trigger for the per-part oracles was found in `roadmap.md` by grep (predfix118) |

Unlocks named on the record, each by its source: lookarounds leaving the VM and XOR equivalence (D196 addendum 2);
`~`/`!~` over strings ([POSTFACT]); start tags with no reverse pass ([ENG-TDFA]); uniform sampling of matchable
strings ([AUTOMATON-KIT], "Trigger: the kit exists AND the equivalence tool or a coverage push wants it").

## 9. Prototype defects, gaps and contradictions between sources

### 9.1 Defects

- **pgraph `DFA.minimize` IndexError on a single accept bit.**
  - When every state has the same accept bit, Moore's loop stops on round one and writes past a one-row table.
  - Found by predblow1 (its STATE AT HANDOFF). Re-run today by this lane: `(?s:.)*`, 2 states, all accepting,
    raises `IndexError list assignment index out of range`.
  - predblow1's `growth.py` wraps it, and `lockstep.py` uses its own minimizer.
- **The manager's built-vs-minimal slip.** The manager's first growth script printed BUILT counts as minimal: it
  discarded `minimize()`'s returned DFA. Recorded and corrected in the journal (2026-11-30; the journal's words,
  "minimal a+ is 3, .*a.{12} 8,193; conclusions unchanged", have the journal as their only source). The numbers
  are in `growth.out` PREMISE: `a+ mgr=4 built=4 minimal=3` and `.*a.{12} mgr=8194 built=8194 minimal=8193`
  (spacing condensed). predblow1's report (its PREMISE bullet): "Every conclusion the manager drew survives (the
  exponential rows stay exponential; minimal is built minus one there)". It is a hazard of pgraph's API (minimize returns a new DFA)
  that any reuse inherits.
- **predgraph1's process slip.** It used `pgrep -f` once (predgraph1 STATE AT HANDOFF), already told to main
  (journal).

### 9.2 Gaps (not built; from the spikes' own lists)

- lookbehind captures;
- `\b`/`\B` with tags;
- label tests `(h: X)` inside the product;
- an `&` spliced into a hole inside a larger regex;
- nested lookarounds and anchors inside lookahead bodies;
- range-set alphabets;
- FIND-ALL with tags;
- liveness pruning and capspike's F4 allocator applied to the product's TDFA;
- minimization before printing text.

(The first version listed r117 item 2 (b), the `!^` operator, here. It is an unruled semantic cell, not a build
gap, and is now in section 8.1 as flag-over-not-ahead.)

### 9.3 Contradictions and tensions between sources

These are findings, not reasons to stop.

1. **"A small deterministic CHECKER" (cond_family.md C3, M4) against the tagged and rule-(b) products.**
   - C3 and D193 answer 2 describe B's side of `&` as a deterministic checker.
   - predgraph2 shows that once B carries labels, B's checker must be an ORDERED TAGGED THREAD LIST.
   - predgraph1's rule (b) for and-edge-mark runs B as an NFA in the product.
   - C3's "deterministic" holds only for untagged B under rule (a). predgraph2 proposes the edit to C3 (its
     OPEN).
2. **predgraph1 "B's labels lost" against predgraph2 "B's labels exact".**
   - predgraph1's limits table classes B's labels through a product as "costly" with `y` lost.
   - predgraph2 builds them: the same witness reports `y` 0..1.
   - The later spike supersedes; predgraph1's row is the untagged construction's limit.
3. **k-fold "contains" counts.**
   - predblow1: 4, 16, 256 at k = 2, 4, 8.
   - This lane: 5, 17, 257.
   - Not a contradiction. predblow1 writes `(?s:.)` and this lane writes `.`, which excludes the newline and adds
     a dead state. Both are 2^k plus a constant.
4. **The all-DFA goal against APPROACH.md's safety valve.**
   - APPROACH.md section 2: "On blowup, the fragment will fall back to the VM engine". `--engine=auto` does this
     silently today.
   - The owner's goal: "all dfa unless specified by user".
   - lib/builtin/import's mechanism: an element needing more than the level asked for is a compile error.
   - These differ for the predicate language's default level. predblow1's steering item 5 names it. A decision
     for the owner (semantics) and main (the engine contract).
5. **D193's order against the owner's 2026-11-30 ordering.**
   - D193 answer 1: the checker product comes first "for capture-free lookarounds ([ENG-LOOK])", and
     `dfa_captures_research.md` keeps [ENG-TDFA] unscheduled.
   - The owner's 2026-11-30 proposal puts captures in the design target now. His ruling covers steps 1 and 2
     only.
   - Not a conflict on the record (D193 orders builds, the proposal orders design), but main's architecture step
     meets both. The plan rows still read [ENG-TDFA] "unscheduled, a BIG FISH" and [ENG-LOOK] "selected by
     measurement" (`scripts/entry ENG-TDFA -l 1`, `ENG-LOOK -l 1`).
6. **E-JSONL is approximate.** The manager's rows write the draft's `dates.isodate & between(..)` as a fixed
   three-month regex. The `json` module's bodies were never written (record, "2026-11-22 MANAGER — the JSONL
   capture exercise"). The 63..3,618 numbers measure a stand-in. Rows 7-8 of section 6.4 are this lane's
   additions.
7. **The spikes' lookahead mechanism against [ENG-LOOK]'s charter** (added by the r118 revision, READER-4).
   - The spikes decide a lookahead forward, by its first path, inside the product (section 4.3).
   - [ENG-LOOK] charters delayed acceptance for bounded lookahead and a reverse pass (or the VM) for unbounded
     lookahead; A-REV and [VLOOKBEHIND] carry the reverse direction (section 8.2).
   - Not a conflict on the record (the spikes are spikes), but the first version called the spike's rule "the
     concrete content" of the tag seam. It is one mechanism of several; the choice is main's (section 8.2).

## 10. Pointers

Record and documents:

- the owner's words: `docs/design/plan_row_bodies/COND-FAMILY.md` (entries titled in sections 2-3);
- the predicate documents: `docs/design/predicates/core.md` (core/principles/all-dfa, core/principles/left-decides);
- the conditions family: `docs/design/cond_family.md` (section 3 M4/M10, section 4 C3/C4);
- the stream: `docs/design/stream/manifesto.md` (sections 2, 3), `docs/design/stream/roadmap.md`;
- APPROACH.md section 2;
- `docs/design/dfa_engine/dfa_captures_research.md` (section 0);
- decisions D193, D185, D196 (and its addendum 2), D23, D77, D153, D189 (`docs/dev/decisions.md`; `scripts/entry
  D-n` reports the decisions profile dormant on this branch, so read the file by its `## D-n` heading);
- plan rows: `scripts/entry ENG-LOOK -l 1`, `scripts/entry ENG-TDFA -l 1`, `scripts/entry COND-FAMILY -l 1`, and
  for section 8.3 `scripts/entry <TAG> -l 2` for POSTFACT, CLASS-SETOPS, NEVER-MATCH, ENG-COUNT, AUTOMATON-KIT,
  VLOOKBEHIND;
- the predicate principles of section 3: `scripts/entry core/principles/conservative-first` (and build-later,
  meaning-not-spelling, all-dfa), `scripts/entry core/patterns/lookaround/ahead`;
- today's code (section 4.5): `src/core/internal.h` (the AST kinds), `src/ir/CLAUDE.md`, `src/ir/nfa.c`,
  `src/ir/dfa.c`, `src/parse/parse.c` (`cls_casefold`), `src/parse/rxt_compose.c` (the composer), APPROACH.md
  section 1;
- the reverse direction: `docs/design/stream/arev.md`, `docs/design/stream/roadmap.md` (A-REV);
- review r118: `docs/dev/reviews/2026-11-30-r118-predfind1.md`;
- the literature: `docs/dev/pred/literature.md` (keys in `REFERENCES.md`);
- the journal: `docs/dev/pred/journal.md` (2026-11-30: E-JSONL, the built/minimal correction).

Spike evidence (each directory has a CLAUDE.md):

- `docs/dev/lanes/predgraph1_report.md`; `predgraph1_evidence/pgraph.py`, `pgraph_tests.out`,
  `pgraph_tests_markeither.out`. Run: `timeout 2400 python3 -I docs/dev/lanes/predgraph1_evidence/pgraph.py all`
  (about 35 s; `quick` 1 s).
- `docs/dev/lanes/predgraph2_report.md`; `predgraph2_evidence/ptags.py`, `ptags_tests.out`. Run:
  `timeout 900 python3 -I docs/dev/lanes/predgraph2_evidence/ptags.py all` (about 135 s; `quick` 16 s).
- `docs/dev/lanes/predblow1_report.md`; `predblow1_evidence/growth.py`, `growth.out`, `realcensus.py`,
  `realcensus.out`. Run: `python3 -I -B docs/dev/lanes/predblow1_evidence/growth.py` (188 s).
- `docs/dev/lanes/capspike_report.md`; `studies/dfacap_spike/` (`tdfa.py`, `cases.py`, `results/`).
- This lane: `docs/dev/lanes/predfind1_evidence/lockstep.py`, `lockstep.out`. Run from the worktree root:
  `timeout 1800 python3 -I -B docs/dev/lanes/predfind1_evidence/lockstep.py` (about 1 min; last line
  `RESULT: PASS`). Plants: `LOCKSTEP_SABOTAGE=dropop|easylines|nominprod|tsday|lazyskip ... lockstep.py quick`.

Oracles used across the spikes: libpcre2 10.46 (the system `libpcre2-8.so.0`, through `studies/andspike/p2cb.py`),
python3 `re`, brute force over re-casings, and BT (predgraph2's definition run). PCRE2 source was not read by any
of these lanes (D181).
