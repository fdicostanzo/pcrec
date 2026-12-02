# Review r117 — predconsist: a whole-definition consistency audit of the predicate language

Date: 2026-11-30. Mode: design (pcrec-critic §3-8, adapted to a whole-definition audit). Launcher: the predicate-language
manager (session pcrec-predicate). Coordinator: opus. Status: FILED by lane predfold1201 (2026-12-01) from the draft
(scratch crit-predconsist/review.md); dispositions RULED by the manager, section "Dispositions RULED" below (the
PROPOSED lines are kept as drafted). Critic files: `2026-11-30-r117-predconsist/` beside this file (COMMON.md and one
file per lens; the text cites them as `review/<LENS>.md`). It is a list for his judgement, never fixes.

## Subject

- The predicate language's current definition on lane/pred-rev28 at FREEZE = `3c12244324ad2d2aa0302dff4a09c8b942fc6d76`
  (the predicate documents identical to `cf2c854a4`, the merge of predfold1132; the record gained only the 2026-11-30
  request entry): docs/design/predicates/{core,library,parked}.md + `_details.md`, the record
  docs/design/plan_row_bodies/COND-FAMILY.md, docs/dev/pred/doc_format.md. Main (decisions/plan) at `85610ad5d`.
- The owner's request (record, "2026-11-30 OWNER, a REQUEST for a consistency review ..."): "do we have any other
  inconsistencies in the definitions. my goal is rule consistency and general behavior appying throughout. ... point
  out any more items like that where there is a special one-off, or rule that is not consistent with the general
  semantics it "should have been". i understand this is a judgement call."
- The round's one question: where does the definition hold a SPECIAL ONE-OFF (a rule for one construct, position, flag,
  operator or name kind that departs from the general semantics the rest implies), and what general rule "should it
  have been"?
- Evidence at the freeze (coordinator re-run): `predfold1132_model: 9 checks, 0 failed` (LIGHT), `predfold1132_model:
  10 checks, 0 failed` (full; SUCCESSOR1132's 3 predecessor reds all as declared).

## FREEZE DRIFT (hand mapping; the subject documents did not move)

After the freeze the record gained "2026-11-30 MANAGER — review r116 (predfold1132): the dispositions, ruled; no owner
words" (no owner words, so nothing is ruled for him by it). Its effect on this list:
- r116 F-13 ("the general form "resolve where written, then insert by position"") is ROUTED TO THIS REVIEW: it is
  item 1 below (`one-scope-rule`), found independently by the PRINCIPLES lens.
- r116 F-12 `case-split-by-spelling` (HELD until this list returns) is item 2 below (`case-flag-by-spelling`): the same
  question; this review adds three siblings to it (an in-text `&`, the `!^` operator, a mixed expression).
- r116 F-5 (the evidence prefilter removed) is this review's FLAGS-C1: already being fixed by predfix116; listed only.
- r116 F-6 (ii) `no-flag-nonregular-and` touches item 22 (`case-over-backreference`): ask them together.
- r116 F-20 `widened-labels` touches a PRINCIPLES "other lenses" note (a label's text vs the condition's casing under a
  widened result); no separate item here.
- r116 F-23 `bound-and-environment` ("a binding of an `&` resolves where it is WRITTEN", a reading) is an instance of
  item 1's rule; asking item 1 first would settle it by derivation.

## Lenses as run

| lens | model | its one question | why chosen | time | findings |
|---|---|---|---|---|---|
| PRINCIPLES | opus | for each principle in core/principles, which pieces depart from it; siblings among the principles; general form + unlocks | the brief's (a) + the standing questions | 8.3 min | 8 + 1 C |
| POSITIONS | opus | one operator/form in different positions (hole cells, argument, filter side, condition, program level, loop, FIND-ALL places) behaving unlike its general meaning | brief's (b) | 10.6 min | 7 + 2 C |
| FLAGS | opus | (a) every PCRE-forced special rule, run; (b) every flag/option rule not forced | brief's (c) | 10.6 min | 10 + 4 C |
| NAMES | opus | a name kind or read kind reaching settings by a rule of its own; which core/labels/rule/* pieces are consequences vs one-offs | brief's (d) | 7.7 min | 4 + 2 C |
| OUTCOMES | opus | (a) one edge, different outcome tiers (nothing / error / for-now / under construction / warning); (b) the value model's one-offs, natives | the brief's (e) split by root concept: the edge outcomes and the value model, which no other lens owned | 7.5 min | 8 + 1 C |
| VERIFY | opus | every run re-run, every RULED claim word for word against the record, subject quotes spot-checked | §6 verifier; also the RULING lens's job | 11.3 min | 45 findings over 15 items: 38 HOLDS, 7 PARTLY, 0 REFUTED |

Runs: about 300 engine/libpcre2 calls across the critics, about 100 by the verifier. No run claim failed to reproduce.
Run kit: `R/run/predrun.py` (the frozen evidence engines E and RESOLVE1132 in-process) and `R/run/pcre2run.py`
(libpcre2-8 via ctypes).

## Findings, ranked by how much the unified rule would simplify

Each item: the one-off (quoted), the general rule it departs from, the unified rule, what moves (run), forced?, ruled?,
PROPOSED disposition, and the plain-words question with its slug. Full texts and runs: `review/<LENS>.md`; verification:
`review/VERIFY.md` (section V<n>).

### 1. `one-scope-rule` — five scope principles are one rule (PRINCIPLES-5, with PRINCIPLES-2; r116 F-13) — HIGH
- One-off: five principle pieces each state one face, each with its own caveats: composed-at-point ("Its scope is one
  definition", core.md:62-63), namespace-at-reference (core.md:67), operand-world (core.md:70), binding-fixed
  (core.md:132, with its open five-item "list to check", core.md:135-137), and core/holes/resolve ("each resolve to one
  pattern in their own environment", core.md:2281; his "The rules I'm talking about are true for macros as well as
  holes", core.md:2285).
- General rule: core/principles/general-rules, "a consistent, general rule about it and not something specific".
- Unified rule: everything written in a definition (a read, `0`, a number, a backreference, a flag default, an
  argument's expression) is settled where it is WRITTEN; a use receives one finished pattern and its exported labels; the
  only things that cross into it are regex at its edges and an explicit case flag.
- What moves: nothing (every printed line of the five pieces is an instance; spot-run). It unlocks, as derivations:
  items 9 (`spelling-by-scope`), 14 (`zero-bound-alone`), 24 (`call-is-body`), binding-fixed's list closed to one named
  crossing (PRINCIPLES-2), the readings "an argument is the caller's text and reads the caller's labels" (core.md:2602)
  and r116's `bound-and-environment`. It also bears on item 6 (`bound-argument-in-loop`), which it would decide.
- Forced: NOT FORCED. Ruled: each face RULED; the unifying sentence is not his (his nearest: "A is a single regex when it
  gets to Bs scope", macros "more like functions with local scope"). Note (VERIFY V15): his binding-fixed position ends
  "I'm sure there are exceptions" (core_details.md:297); the explicit `i` reaching in is such an exception, foreseen.
- Trigger to adopt: the next principles pass, or the first new construct whose scope would otherwise be ruled case by case
  (macro types, label variables).
- PROPOSED: OWNER-QUESTION. "Is it one rule that everything written in a definition is settled where it is written, and a
  use only receives the finished pattern and its labels (plus regex at the edges and an explicit case flag)?"

### 2. `case-flag-by-spelling` — one explicit `i`, two meanings, chosen by how the set is spelled (FLAGS-1, FLAGS-9, POSITIONS-1, POSITIONS-3; r116 F-12) — MED
- One-off: core/holes/resolve, "Regex text keeps PCRE's rule under the explicit `i`, lookarounds included" (core.md:2287)
  beside "The result of `&` or `~` is widened by case" (core.md:2288); restated at library.md:277-278, core.md:1905-1907.
- General rule: core/principles/meaning-not-spelling, "the semantic rules should not not depend on the spelling of the
  regex but on the resulting (graph, behavior, semantics, string set)" (core.md:30); resolve's own model: one resolved
  pattern, then placed.
- What moves (RUN, VERIFY V1): one string set, two spellings, one `(?i)`: `/(?i)${/[abAB]{2}/ & ~/ab/}/` WHOLE `ab`
  HOLDS (printed core.md:2292) vs `/(?i)${/(?!ab)[abAB]{2}/}/` WHOLE `ab` FAILS (libpcre2 agrees); without the flag both
  agree. A no-op `&` flips an answer: `/(?i)${/x(?!ab)../}/` refuses `xab` (printed core.md:2294) while
  `/(?i)${/x(?!ab)../ & /x../}/` by the stated widening holds on `xab` (hand-worked over re-casings; the engine's FAILS is
  the prefilter defect FLAGS-C1 = r116 F-5). Under a unified rule either the printed "Regex text" line or the
  complement rows he chose (core.md:2292, library.md:287/292) move.
- Three siblings the ruling does not cover (each unstated; READING by silence):
  - (a) `flag-over-text-and` (POSITIONS-1): with the `&`-in-regex switch on, `/(?i)[a-z]x&[A-Z]x/`: PCRE scope would give
    each side the flag (`ax` matches, the rule just retired), the hole rule gives nothing. No sentence decides it
    (VERIFY: grep of all six files). VERIFY note: the critic's PCRE witness did not show `(?i)` crossing `|`; `(?i)ax|BY`
    on `by` does.
  - (b) `flag-over-not-ahead` (POSITIONS-3): the `!^A` operator is neither regex text nor `&`/`~`. `x !^/ab/ ..` as regex
    text refuses `xAb`; as a widened complement accepts it (the manager's own 781-text run: the 4-text split is exactly
    the negative lookahead).
  - (c) `case-flag-mixed` (FLAGS-9): `(/[ab]{2}/ & /a./) | /x(?!ab)../` under `(?i)`: per branch or the whole?
- Forced: the regex-text side is FORCED-BY-PCRE; keeping both his chosen complement answers and PCRE's text rule forces
  the split. Ruled: RULED (resolve-then-insert line 2, record 13551-13552, "resolve-then-insert: yes."). VERIFY V1
  correction to FLAGS-1: he WAS told the lookahead consequence (13556-13557) and the 4-of-781 split with its correction
  (13588, 13595-13597); what he was not shown is the meaning-not-spelling framing and a same-set witness.
- PROPOSED: OWNER-QUESTION (already HELD by the manager as case-split-by-spelling; ask with (a)-(c) as its consequences).
  "Under one `(?i)`, the same set written as plain regex and written with `&` or `~` can answer differently (a lookahead
  becomes caseless, an exclusion does not); keep that as a named exception to 'meaning, not spelling', or make one rule
  general?"

### 3. `underscore-everywhere` — `_` is "the part not written" in three positions and "an error for now" in five (POSITIONS-4 = OUTCOMES-4) — MED
- One-off: the overlay, "a pattern position, a set and a comparison bound are compile errors for now, until an example
  argues a form in. It is not that the rule gives none: `/${a}${b}/` without `a` is `/${b}/`" (core.md:3067-3069); the
  `_` cells of core/holes/insert (core.md:2247, 2250, 2252, 2255-2256); braces "`_` inside the braces is a compile error
  for now (a reading)" (core.md:358-359) beside "The four forms are ... `repeat(x, _, b)`" (core.md:351-352).
- General rule: unspecified-rule (record 9818), "yes and elegant": "the body then means what the construct at that
  position already means without that part. Where the construct has no form without the part, the call is a compile
  error."
- What moves (RUN): printed "A pattern" (core.md:3080), `P2(_, /b/)`: error -> `/b/` (WHOLE `b` HOLDS, `ab` FAILS);
  `C(_)` with `/a[${c}q]/`: error -> `/a[q]/`; `rx.digit{_,5}` refused while `rx.repeat(rx.digit, _, 5)` and
  `rx.digit{,5}` both legal and identical (ruled to be one construct).
- Forced: NOT FORCED. Ruled: READING (every cell "(a reading)"; the overlay "the manager's reading"). VERIFY V5 context
  the owner should see: the pattern-position play-out line was WITHDRAWN in answer to the risk he named (record
  9729-9733, 9830-9832), so the overlay is examined, not accidental. The engine's refusal message names the ruled rule,
  which the piece says is not the reason (an evidence wording defect, see Contradictions).
- PROPOSED: OWNER-QUESTION. "Should the underscore mean 'this part is not written' in a pattern, a class and the braces
  too (so `P2(_, /b/)` is just `/b/` and `x{_,5}` is `x{,5}`), or stay an error there until an example asks for it?"

### 4. `zero-from-several` — zero values: five sub-pieces and two wordings for one derivable rule (OUTCOMES-3) — MED
- One-off: core/holes/zero-values, "one meaning per position, each stated by its own sub-piece" (core.md:2408) with five
  sub-pieces (core.md:2422, 2427, 2432, 2437, 2442) and the value hole's third wording "fails at the hole" (core.md:2449).
- General rule: core/arrays/lift (an array is an alternation) and each position's several-values rule.
- Unified rule: zero values are the position's several-values rule with no members (alternation -> never matches;
  copies -> no copies; exactly one -> an error).
- What moves: nothing (RUN: `/a${[]}|b/`, `/a(?!)|b/`, `/a${3 - 5}|b/` identical in all modes).
- Forced: NOT FORCED. Ruled: READING (four of five sub-pieces `reading`; the option row ruled as the option hole's own).
- PROPOSED: DOC (answer-free). Question if wanted: "Can the empty-array case at every hole simply be 'whatever several
  values do there, with none of them'?"

### 5. `known-nothing-warning` — "known never to match": warned at four sites, silent at three, under three names (OUTCOMES-5) — MED
- One-off: warned: count copies (core.md:2309, 2427), map search (core.md:3153), `pcrec.arith.nothing` (core.md:3374),
  `pcrec.dead.branch` (core.md:3364); silent: pattern hole `(?!)` (core.md:2422), class (core.md:2437), range end all
  removed (core.md:2387). The map's empty result is DEFINED as the pattern-hole case yet warns where that case does not.
- General rule: structural-warnings (core.md:79) + meaning-not-spelling: `m["zz"]`, `${[]}` and `/${[] + 1}/` are one set.
- What moves: no answer (a warning moves none); three silent sites gain the warning, three rows merge into one.
- Forced: NOT FORCED. Ruled: ALREADY PARKED as parked/ideas/known-nothing (parked.md:377-379), "Trigger: ... or a fourth
  such case"; four sites exist. VERIFY V13 correction: the map warning is a manager's READING (not ruled 2026-11-25), as
  are the count's and `pcrec.match.never`'s; the trigger's being met is the critic's judgement.
- PROPOSED: DOC (the parked trigger read as met: the manager's call) or OWNER-QUESTION. "Should every place the compiler
  knows a piece can never match draw the same one warning, instead of some warning and some staying silent?"

### 6. `bound-argument-in-loop` — a pattern argument in a looping body: named, it starts fresh each pass; written in place, it carries (POSITIONS-7) — MED, answers move
- One-off: lib/search/occurrences, "one BEFORE the group reads the previous hit's value (it carries)" (library.md:442),
  with "An argument ... is written and resolved in the caller's definition (a reading ...)" (core.md:2752-2753), against
  binding-fixed (core.md:132) and nested-scope's "a user's loop around a piece makes each pass a fresh use" (core.md:2602).
- General rule: resolve-then-insert line 1 ("A macro's pattern argument ... resolve[s] to one pattern ... and that
  pattern is sent") and meaning-not-spelling: one pattern sent, two spellings at the call.
- What moves (RUN, VERIFY V7): `rx.repeat(B, min = 2, max = 2)`, B := `/${!(c: >= 5)}(?<c>\d);/`: WHOLE `7;3;` HOLDS;
  the same text written in the call: WHOLE `7;3;` FAILS, SEARCHED `x7;3;` FAILS. Under one rule either occurrences'
  "carries" (library.md:442) or the printed "A user's loop" (core.md:2617) moves.
- Forced: NOT FORCED. Ruled: both halves RULED separately (hit-carry 2026-11-18, his "they are expecting carries
  behavior"; binding-fixed 2026-11-23); the meeting point (a BOUND argument in a body's loop) was never put to him
  (VERIFY V7: hit-carry predates binding-fixed; the split arises from the later ruling).
- PROPOSED: OWNER-QUESTION. "If a pattern is sent to a looping macro like `occurrences`, should a test before its own
  group carry from the previous hit the same way whether the caller wrote the pattern in the call or passed it by a name?"
  (Item 1's rule, if adopted, answers it: fresh per pass for both, and hit-carry would need re-asking.)

### 7. `direct-first` — "the direct one is read" vs "the last placement" when the direct setting comes FIRST (NAMES-2, NAMES-C1) — MED, answers move
- One-off: one-path/body-own-name, "a target directly under the step is read and those reached by a skip beside it are not
  counted" (core.md:514); gate-beside-optional, "a direct setting always beside it is read" (core.md:543).
- General rule: core/labels/flow's last placement, "every plain read of a name ... reads the setting written last before
  the read" (core.md:1049-1053; VERIFY V3: that sentence is the manager's assembly of last-placement, same-path-last,
  reference-placed-twice, settings-counted-where-set; his principle words: "so there is one rule for a read whichever way
  it is spelled").
- What moves (RUN, VERIFY V3): every printed case has the direct setting LAST, where the rules agree. Direct FIRST they
  part: `[n = (/(?<d>\d)/ SEQ /-/ SEQ P)] & (n.d: <5)`: the ruled sentence reads the direct `d` (`3-7` HOLDS), the engine
  reads P's (`3-7` FAILS); a gate on a body's place (`${[p = rx]}`) flips the answer where a list or nothing does not;
  wrapping the second `d` in a named group would change a bare read under body-own-name + group-node.
- Forced: NOT FORCED. Ruled: RULED both ways (body-own-name 12376, gate-beside-optional 13413, reference-placed-twice
  13039); no entry decides the direct-first order (VERIFY V3 grep).
- PROPOSED: OWNER-QUESTION. "When a binding's own `d` comes BEFORE a `d` behind a gate or a skipped label, does `n.d`
  read its own (earlier) one, or the last one written, as every other read does?"

### 8. `list-under-label` — a list under a label does nothing; a list over a label opens the level (NAMES-1, NAMES-C2) — MED
- One-off: list-over-label, "Under a label (`[p = [(=) = rx]]`) the label is the gate again, his answer:
  "${[p=[(=) = rx]]} as if just [p=rx]"" (core.md:814-815); used by `hits`/`occurrences` (library.md:39).
- General rule: "A list is the door: the step it makes has no name and is passed" (core.md:490); list-opens-one-step's
  "each label level is a path and a list provides [no] path element" (record 12964-12968).
- What moves (RUN): `B3.h` (B3(rx) := `/${[p = [(=) = rx]]}xx/`) error -> legal; `hits.g` error -> legal (same answers as
  `hits.hit.g`); or, if the row stands, the list inside `hits`/`occurrences` is dead text and can go.
- Forced: NOT FORCED. Ruled: VERIFY V4 correction: record 12926 is "OWNER, on list-over-label" classed "his ANSWER for that
  row (as the lean)", not a ruling; that row WAS line 4 of the list-opens-one-step question he answered by slug, so it is
  ruled only by the fold's reading that a slug answer rules every asked line (core.md:808-809). His own words in that
  ruling speak to the other order only.
- PROPOSED: OWNER-QUESTION. "When a label sits above a list (`[p = [(=) = rx]]`), does the list still open the level
  under it, or does the label cancel the list (then the list inside `hits` does nothing and could go)?"

### 9. `spelling-by-scope` — meaning-not-spelling carries three "exception / tension" notes that are one consequence (PRINCIPLES-4) — MED, nothing moves
- One-off: core.md:33-34 ("composed and one-literal spellings part (a reading ...)"), core.md:1068 ("The exception
  (ruled): what a separately defined piece reads INSIDE itself is its own settings only"), core.md:2597 ("the exception
  to "a compose and a literal rx have the same label behavior""), core.md:1233 ("in tension with
  core/principles/meaning-not-spelling").
- General rule: his asterisked wording "two patterns that match the same subjects and set their labels the same way answer
  every condition alike" (*) (core.md:30-32).
- Unified rule: a separately bound piece is a scope and its labels are named by their path, so composing from bindings is
  a difference in meaning (new paths), not spelling. RUN: composed with `A.h` answers as the one literal does.
- Ruled: RULED-BY-DERIVATION (binding-fixed, binding-as-label); his asterisk ("Put an asterisk next to it in case it needs
  adjustment") anticipates this.
- PROPOSED: OWNER-QUESTION (his asterisked words), best asked with item 1. "Should 'meaning, not spelling' say that a
  separately bound piece is a scope of its own whose labels are named by their path, so it is not a spelling exception?"

### 10. `value-hole-flags` — the value hole still takes "the options in force at the hole" (FLAGS-2 = POSITIONS-2) — LOW text, closes a live disagreement
- One-off: core/holes/value, "under the options in force at the hole" (core.md:2447).
- General rule: core/holes/flags (only an explicit `i`/`-i` reaches in; "A weak value does not propagate", core.md:2469,
  2481), core/holes/resolve, lib/builtin/options' string line (library.md:202-203, printed library.md:214); the rejected
  "plain text" kind (core_details.md:3049, "under one type there is no "plain text" kind").
- What moves (RUN): the printed library line (a library string `"ab"` at `/x${c}/` under a program `@options(i)`: `XAB`
  FAILS) contradicts the value hole's sentence read literally (`XAB` HOLDS); `/(?<y>\d)x${$y | c}/` flips the constant's
  case behaviour by adding `$y |` (hand-worked with python `re`).
- Ruled: VERIFY V2: the phrase was IN the 2026-11-18 value-hole question he answered "yes but" (record 3844-3848), then
  hole-flags 2026-11-22 "yes to all" narrowed holes generally; the value-hole sentence was not narrowed with it.
  RULED-BY-DERIVATION for the unified rule. (POSITIONS-2's "none rules it" is refuted; the library line is itself a
  manager's reading applied under ruled hole-flags part 1.)
- PROPOSED: DOC (the derivation is direct), telling him. If asked: "A hole holding a read or a constant still says it takes
  the options in force at the hole; should it follow the rule every other hole now follows?"

### 11. `flag-reach-criterion` / `restrict-with-i` — which flags reach in is a list, not his criterion; `r` is split from `i` (PRINCIPLES-3, FLAGS-3) — MED
- One-off: rx-owns-flags "what an rx built up inside another inherits is an explicit `i` only" (core.md:57); core/patterns/
  flags "`r` and the `a`-family are not inherited at a hole: only an explicit `i` or `-i` is" (core.md:299).
- General rule: his criterion for refusing `m`/`s`, "they change semantics in confusing ways if you don't control them"
  (core.md:55); `r` (PCRE2 caseless restrict) only qualifies how caseless `i` is.
- What moves (RUN, libpcre2, VERIFY V9): `/(?ir)x${/k/}/` places `k` under `i` without `r`: `(*UTF)(?ir)x(?:(?-r)k)`
  HOLDS on `x`+U+212A (Kelvin sign), while the one literal `(*UTF)(?ir)xk` FAILS. No printed line moves.
- Ruled: `i`/`m`/`s` RULED (hole-flags); `r`/`a`-family a MANAGER'S RULING of review r84's disposition from part 2's
  literal words (core_details.md:470, 3055), never put to him; the criterion never asked.
- PROPOSED: OWNER-QUESTION. "Which flags reach into a placed pattern: should it be one test, 'only the case setting, whole'
  (so the restricted-caseless variant travels with case-insensitivity), rather than a list?"

### 12. `boundary-in-filter` — in a filter operand `^`/`$` read the stretch as its whole world; an edge `\b` is refused (FLAGS-7) — MED
- One-off: core/filters/operand-context, "any piece that might look outside the matched text is a compile error"
  (core.md:1885), his "word boundaries \b cannot be at pattern edges for the filter side. That's a limitation" (record
  13520-13527); restated core.md:1924, 2169, 2676-2677.
- General rule: operand-world, "There is no outside subject (unless we allow context, etc). That's its whole world."
  (core.md:70); core/filters/and, "`^`, `$`, `\A`, `\z`, `\Z` in an operand mean the stretch's ends" (core.md:1874).
- What moves (hand-worked + libpcre2): `/[0-9a-z]+/ & /\b\d+/`: today an error; whole-world: WHOLE `12` HOLDS,
  SEARCHED `a12 34` -> `12`@1 (the real-subject reading would give `34`@4). Printed lines: none move.
- Ruled: RULED, consciously, on one day (2026-11-17: "operand-context: ^ $ should be redundant as the filter is anchored
  ... any piece that might look outside is a compiler error. Then if we discover later we can relax it we can review";
  VERIFY V10). Conservative-first: relaxing it moves no existing answer. His "(unless we allow context, etc)" is the one
  stated reason an edge `\b` might need the outside.
- PROPOSED: OWNER-QUESTION (low urgency; relax-later). "Inside the right side of `&`, `^` already means the start of the
  matched stretch; should `\b` (and lookarounds) at the edge likewise see only the stretch, instead of being an error?"

### 13. `count-member-edge` — a non-count member in a count hole is a compile error; every other number position removes it (OUTCOMES-1) — MED
- One-off: core/holes/count, "A member that is not a count (text, a negative number) is a compile error (a reading of
  "must")" (core.md:2302).
- General rule: core/values/number-domain, "ONE domain for every number operation: the comparisons, `+ - * %`, the
  counts" and "A member outside the domain is removed at compile time" (core.md:2066, 2068); nothing-outside-domain; and
  the count hole's own removal of an illegal combination (core.md:2307).
- What moves (hand-worked; E does not model count copies): `/\d{${n}}/`, n := ["2", "x"]: error -> `\d{2}`; and a
  negative count from arithmetic (`${n - 5}`, n := 3) is zero values (the literal never matches) while the same negative
  written as a member is the compile error: one edge, two tiers.
- Ruled: his words RULED "a count whole must have values that produce counts (and not convert to rx)"; "a COMPILE
  ERROR" is THE MANAGER'S READING of "must" (record 3238; VERIFY V8), predating number-domain's "the counts".
- PROPOSED: OWNER-QUESTION. "A count hole given a member that is not a count: should it be removed like every other
  out-of-range number (and like an out-of-order min/max pair), rather than a compile error?"

### 14. `zero-bound-alone` — `c := (0: 5)` is an error; `c := /${(0: 5)}/` is a legal never-holds (PRINCIPLES-1) — MED
- One-off: core/holes/bare-condition/zero-binding, "A condition naming only `0`, bound alone (`c := (0: 5)`), is a compile
  error, at its binding (a reading), for now" (core.md:2655).
- General rule: binding-fixed, "What a binding's conditions read (its labels, its `0`, its arrays) never depends on where
  the binding is used" (core.md:132); bare-condition's "At the very start of a definition it tests the empty match so far
  (`/${(0: rx.digit)}/` never holds)" (core.md:2556).
- What moves (RUN, VERIFY V6): the printed "Bound alone" (core.md:2667) error -> never holds, with the fixed-outcome
  warning; today `c := (0: 5)` and `c := /${(0: 5)}/` part.
- Ruled: RULED as a for-now error (record 8143, "I think it's better to say it's an error and reconsider later"; his
  doubt was the use-site reading "(0: 5) could be applied to any pattern"); binding-fixed (9270) came the next day; no
  reconsideration recorded (VERIFY V6). The answer is the critic's derivation, unasked.
- PROPOSED: OWNER-QUESTION (it is his own "reconsider later"). "Now that a binding's `0` is always its own, should
  `c := (0: 5)` simply never hold (with the warning), like `/${(0: 5)}/` already does, instead of being an error?"

### 15. `count-copy-scope` — the count hole copies the WHOLE literal; every other several-values position alternates locally (PRINCIPLES-7, POSITIONS-5(a), OUTCOMES' noted paragraph) — ruled knowingly, cost listed
- One-off: core/holes/count, "one copy of the literal per combination ... an illegal copy removed whole" (core.md:2298,
  2304, 2307) vs the pattern hole's "one alternation, no copies" (core.md:2247) and the class's "no copies, so it never
  reorders the rest of the pattern".
- Cost (RUN): inside an atomic group the copy and the local alternation part (`/(?>a{${n}})b/`, n := [1, 2], on `aab`:
  copy HOLDS, atom alternation FAILS, libpcre2); zero or all-illegal values kill sibling alternatives of the same literal
  (`/a|\d{${m},${M}}/`, m := [5], M := [2]: never matches, not even `a`).
- Ruled: RULED KNOWINGLY: product-order (record 3161, "the ruling was for counting holes which duplicate the pattern. It
  doesn't apply for rx holes. Idk for others") and removal (3228), asked on exactly the sibling-alternative witness.
  The positions-own-rules second line "No rule of one hole position carries to another by default" (core.md:76) is the
  manager's, wider than his words (it is folded into item 1).
- PROPOSED: NOTED-FORCED (ruled; listed with its cost). Only if he wants it re-opened: `count-copy-scope`, "When a count
  hole gets several values, should it copy the whole literal or only the counted part? They differ inside an atomic group
  and when values are removed."

### 16. `shorthand-is-default-name` — the "shorthand" and its four conditions are now the gate's default name (NAMES-3) — MED wording, nothing moves
- One-off: core/labels/rule line 3, "A binding's name may stand in a path for a skipped label, under your four
  conditions" (core.md:427, 431-434), its vocabulary in about six pieces and shorthand-outside as its own piece.
- General rule: gates, "named by the label written on it, else by its own name" (core.md:482); "A gate named only by the
  thing's own name is named inside the text that writes it; from outside it is a wall" (core.md:489); the piece itself:
  "a binding's name is its gate's own name where no label is written on the use" (core.md:453).
- What moves: nothing (6 runs). Ruled: RULED-BY-DERIVATION (label-names-gate 2, argument-level-names; the shorthand-outside
  lean "An implicit name ... behaves one way: named inside, invisible outside").
- PROPOSED: DOC. Tell him: the word 'shorthand' goes; a binding's name on its use is that use's default name.

### 17. `settings-natives` — `some` and the `occurs` members stay native though a ruled equivalence gives each a body, as `every` has (OUTCOMES-6) — LOW-MED, answer-free
- One-off: library.md:588, 631 (`defined: native`, "no expression of the language walks/counts the array") beside
  `every(@d, S) := occurs.none(@d, ~S)` (library.md:647).
- General rule: library.md:4-5 (native only where no body exists); group-truth "`!some(@d, S)` and `occurs.none(@d, S)` are
  one question" (core.md:182); `count` exists.
- What moves: nothing (RUN: `some` = `!occurs.none` = `(count ...: >=1)`, and `occurs.exactly(2)` = `(count ...: ==2)`, all
  modes identical). `occurs` via `count` would inherit `count`'s budget refusal (cost, not answer).
- Ruled: READING (the lane's `defined:` line).
- PROPOSED: DOC for `some := !occurs.none` (answer-free); `occurs` via `count` only with a note on the budget edge.

### 18. `infinite-operand-tier` — an infinite or over-budget operand: a compile error at `enumerate`, under construction at every function built on it (OUTCOMES-2) — LOW-MED
- One-off/general: lib/builtin/enumerate "an infinite or over-budget rx is a compile error" (library.md:78) vs
  core/values/functions "an infinite or over-budget rx (...): under construction" (core.md:2170), map keys (core.md:3132);
  his construction-line ruling "`left(A, n)` works exactly where `enumerate(A)` works" (record 4243-4246).
- What moves: no answer (both refusals); the diagnostic class.
- Ruled: the split is a MANAGER'S CALL (record 4407-4409, "told to the owner the same night"). VERIFY V13 nuance: the
  ruling's own gloss pairs "COMPILE ERROR" with "(UNDER CONSTRUCTION)", so the split is of class/wording.
- PROPOSED: OWNER-QUESTION (low). "When an operand is infinite or too big to list, `enumerate` gives a plain compile error
  but `left`, arithmetic and map keys give the under-construction sign: should they all give the same one?"

### 19. `quantified-test` — a quantifier on a condition is an error (a "formal punt"); on `^A`/`!^A` it silently follows regex (POSITIONS-6) — LOW
- One-off: core.md:1776 / 342 (condition only); nothing states the lookahead operators.
- General rule: his ground, "a formal punt because we may find a better meaning for it in the future" (core_details.md:
  2169), is about a zero-width TEST; `^c` is c (core.md:406), so `(^c)?` is already the error while `(^/x/)?` is not.
- What moves (RUN): `"a" SEQ (!^/x/)? SEQ /\w/` today holds on `ax` (the test dropped, as PCRE `a(?!x)?\w`); unified: a
  compile error.
- Ruled: RULED for conditions; READING by silence for `^A`/`!^A`.
- PROPOSED: OWNER-QUESTION (low). "Should a quantifier on the lookahead operators `^A` and `!^A` (outside regex text) be
  the same error as on a condition, rather than silently dropping the test?"

### 20. `pattern-reuse-flags` — `pattern($x)` brings its group's flags over an explicit flag at the hole, even a file default (FLAGS-4) — LOW
- One-off: lib/builtin/pattern, "the flags in force where the group is written come along, over an explicit flag at the
  hole (a reading ...)" (library.md:149-150), status `reading 2026-11-19` (before hole-flags drew explicit vs default).
- General rule: core/holes/flags and resolve ("A flag the pattern writes for itself still wins"; a file default is
  replaced by the explicit flag).
- What moves (libpcre2): `/(?<x>ab),(?i)${pattern($x)}/`, WHOLE `ab,AB`: as the reading FAILS, unified HOLDS. The printed
  "Under another flag" (library.md:154) does not move (its group writes `(?i)`). VERIFY: that "flags in force" includes
  a file default is the critic's (plausible) reading of the sentence.
- PROPOSED: DOC (align the reading with the placed-pattern rule), telling him.

### 21. `class-member-case` and `case-flag-in-condition` — two positions with no flag rule at all (FLAGS-5, FLAGS-6) — LOW
- `class-member-case`: no flag sentence in core/holes/class, negated-class, range-end; `/a[${c}]/` under a program's weak
  `i` with a library `c := "x"`: a class member (`aX` HOLDS) or its own file's default (`aX` FAILS), while `${c}` in a
  pattern hole is the printed "keeps its own case". positions-own-rules means no rule carries by default, so the position
  has none.
- `case-flag-in-condition`: does an explicit `(?i)` reach a condition's set in a hole? `/(?i)(?<h>[a-z]+)${(h: "abc")}/`
  on `ABC`: HOLDS or FAILS, undecided (libpcre2 stand-ins run both).
- Both unstated (VERIFY V12). The general form FLAGS proposes: a "flags" column in core/holes/insert's position table,
  stating every position's flag rule once.
- PROPOSED: OWNER-QUESTION for each (low), or one question about the column. "A library value placed in a class of a
  weakly case-insensitive pattern: does it keep its own case rule as in a plain hole?"; "Inside `(?i)`, is a condition
  written in a hole compared case-insensitively?"

### 22. `case-over-backreference` — an `&` with a backreference side is legal with no flag, a compile error under an explicit `i` (FLAGS-10; r116 F-6 (ii)) — LOW
- One-off: core.md:2290 (line 4's error; "regular" and "only under an explicit flag" the manager's readings, record
  13590-13593). The not-regular error itself was told to him with the ruling (13557-13558).
- What moves (RUN): `/(?i)${/([a-z])\1/ & /[a-z]{2}/}/` refused; by the widening definition `aA` HOLDS, `ab` FAILS
  (libpcre2's caseless backreference agrees); legal without the flag.
- Ruled: RULED in principle (line 4); the reach of "regular" a reading.
- PROPOSED: OWNER-QUESTION (low), asked with r116's `no-flag-nonregular-and`. "Under `(?i)`, an `&` with a backreference
  side is refused as a limitation although its meaning is defined (and works without the flag); keep it refused for now?"

### 23. `default-is-alternation` — a default of several strings is a compile error; several values are an alternation everywhere else (OUTCOMES-7) — LOW
- core/conditions/defaults "a default of several strings is a compile error" (core.md:1858) vs core/arrays/lift. Hand-
  worked: `(h = ["x", "3"]: <5)` would hold on `x` via `"3"`. ALREADY PARKED (parked/ideas/default-set, its `some(...)`
  spelling; the lift needs no new form).
- PROPOSED: leave parked; mention when its trigger fires.

### 24. `call-is-body` — stated-behaviour (a reading) is now a consequence of resolve-then-insert (PRINCIPLES-6) — LOW
- core/principles/stated-behaviour (`reading`, core.md:102); under resolve line 1 and line 5 a call is its body applied
  to the resolved argument. Nothing moves (padded(/^5/) run on libpcre2 as printed).
- PROPOSED: DOC (retire the reading-principle into a one-line consequence under core/holes/resolve).

### 25. NOTED-FORCED or ruled knowingly (no question)
- `settings-array-type` (OUTCOMES-8): a label's settings array is its own type beside "one type": FORCED by counting
  (RUN: `count(@d, "7") == 2` tells `7,7,` from `7,`; an alternation `7|7` cannot). DOC: state the reason (multiplicity)
  in core/arrays/lift, which says only "(a reading)".
- `empty-pass-label` (FLAGS-8): a label after a nullable loop is unset by PCRE's trailing empty pass while PCRE's capture
  keeps `7` (libpcre2 run); it is the general "branchings reset" rule on PCRE's real path, stated knowingly
  (core.md:941). NOTED.
- `placed-path-name` (NAMES-4): a placed path makes no implicit label; RULED "for now" (part-of-argument, record 12794)
  and parked. NOTED.
- PRINCIPLES-8: `m`/`s` not reaching through a hole, find-all as a noted exception, left-decides: each ruled as a one-off
  in his words. NOTED (REJECTED as findings).
- POSITIONS-5(b)(c): `_` in a whole count (ruled "exact-count-unspecified: agree error"); a bound name vs the same text in
  place (ruled nested-scope, bound-condition). NOTED.

### ALREADY OPEN (one line each)
- `minus-i-over-result` (asked 2026-11-30, unanswered). `condition-group`, `number-in-loop`, `optional-entry-edges`,
  `optional-label-general`, `default-imports`, `tuple-parts` (open pieces, untouched). `.index` of an untaken
  alternative ("left for later", record 11295).

## Contradictions and evidence defects (separate from the owner's list)

Subject (two sentences that disagree):
- NAMES-C2 (VERIFY V4 HOLDS as wording): "A list is no step of a path" (core.md:806) vs "a list's alias" as a node/step
  (core.md:467, 513, 752, kinds row 890). The printed lines follow "step". PROPOSED: DOC (reword: "a nameless step that is
  always passed and never ends a path"); settles with item 8.
- FLAGS-2 / item 10: core.md:2447 ("options in force at the hole") vs library.md:202-203/214. PROPOSED: DOC with item 10.
- NAMES-C1 / item 7: the ruled sentence "the direct one is read" vs the in-force engine on direct-first shapes (no printed
  line; an untested cell). PROPOSED: settle by item 7's question, then add a printed direct-first line.

Evidence (the subject's sentences agree; the evidence engine does not reproduce or does not cover):
- FLAGS-C1 (VERIFY V1, HOLDS, stronger than stated): RESOLVE1132's case prefilter refuses `xaB`, a literal member, under
  `/(?i)${/x(?!ab)../ & /x../}/`. Same as r116 F-5, already being fixed by predfix116. No printed line depends on it.
- FLAGS-C3 (VERIFY V14): the printed "A loop that can match empty" (core.md:1702): WHOLE certified by libpcre2 (predfix86
  NULLPASS); its SEARCHED `7x`@0 and FIND-ALL [`7x`@0, `3x`@3, `x`@6] found certified by NO engine. PROPOSED: DOC/evidence
  (a libpcre2 per-pass run of the row's searched and find-all answers in the next fold's model).
- PRINCIPLES-C1, FLAGS-C2, FLAGS-C4 (VERIFY V14): the in-force engine E has no `^`/`\b`, inherits `s` into a hole and carries
  an unscoped leading `(?i)` into a program-level condition. The printed lines at core.md:1882 and 2493 ARE certified by
  other engines (preddoc3a's python `re`; predspot/predfix84's flag engine), and 1882's E disagreement is already a
  declared inherited DIFF. Recorded so no later lane uses E as evidence for anchors, boundaries or flags across a hole.
  Also: predfold1132's census reader refuses `/(?s)a${dot}b/` where the run kit's E path answers (cause not investigated).
- POSITIONS-C1 = OUTCOMES-C1 (VERIFY V8: PARTLY): E keeps `b` in `/a{${n}}|b/`, n := `[]`, where the READING
  core/holes/zero-values/count says the literal never matches; E models zero values in a count as a local `(?!)` and cannot
  bind non-empty count arrays. An engine gap against a reading on an unprinted program; the printed row uses two literals.
  PROPOSED: DOC (a one-literal printed row when item 15 or 4 is next touched).
- Item 3's evidence wording: E's refusal of `P2(_, /b/)` cites unspecified-rule ("has no form without the part") where the
  piece says the overlay is the reason. PROPOSED: DOC (evidence message).

## PROBED-AND-HELD (consolidated)

Consistent on probing (runs in each lens's file): core/holes/resolve, flags, flags/in-filter, and-in-hole and the
any_case rows (resolve-then-place, ~20 runs on R with the sides control); lib/builtin/options (one lexical rule for a
literal's defaults); option hole; `m s x xx n U J` not inherited and "parsed alone"; `\Q..\E`/backreference-name no-hole
(forced by PCRE); core/conditions/match-so-far's per-position `0` (operand-world beside `&`, composed-at-point
otherwise); class, negated-class, range-end alternation; name and option holes (exactly one); conservative-first vs
regex-default (a temporal overlay); left-decides vs operand-world (one fact); match-and-filter (a complement in a pattern
position is the same KIND error at hole and argument); the core/labels/rule/* pieces sent-label-wall, skip-past-wall,
equivalence-inside, alone-as-middle, group-node, argument-place, argument-door, caller-label, stacked-chain,
sent-over-body-label, forwarded-place (each a CONSEQUENCE of gates + level names + rule 2: their texts could say "worked
example"); symbol vs reference (differ by direction only, consistently); binding-prefix / one-use-read / warning-count /
call-prefix / closed-argument / argument-default / two-sources (one counting rule); arithmetic, comparisons, computed
values (one "nothing" tier, except the counts: item 13); every other `defined: native` in library.md (each with a
stated reason). The full held lists, with counts: `review/<LENS>.md`.

## By-id completeness

- PRINCIPLES: 1 -> 14, 2 -> 1, 3 -> 11, 4 -> 9, 5 -> 1, 6 -> 24, 7 -> 15, 8 -> 25, C1 -> Contradictions (evidence).
- POSITIONS: 1 -> 2(a), 2 -> 10, 3 -> 2(b), 4 -> 3, 5 -> 15 and 25, 6 -> 19, 7 -> 6, C1 -> Contradictions (evidence),
  C2 -> 10.
- FLAGS: 1 -> 2, 2 -> 10, 3 -> 11, 4 -> 20, 5 -> 21, 6 -> 21, 7 -> 12, 8 -> 25, 9 -> 2(c), 10 -> 22, C1..C4 ->
  Contradictions (evidence).
- NAMES: 1 -> 8, 2 -> 7, 3 -> 16, 4 -> 25, C1 -> 7 and Contradictions, C2 -> 8 and Contradictions.
- OUTCOMES: 1 -> 13, 2 -> 18, 3 -> 4, 4 -> 3, 5 -> 5, 6 -> 17, 7 -> 23, 8 -> 25, the ruled paragraph -> 15, C1 ->
  Contradictions (evidence).
- Every critic id is mapped; none dropped.

Overlaps (each found by more than one lens, from different sides): item 2 (FLAGS, POSITIONS x2; also r116), item 3
(POSITIONS, OUTCOMES), item 10 (FLAGS, POSITIONS), item 11 (PRINCIPLES, FLAGS), item 15 (PRINCIPLES, POSITIONS,
OUTCOMES), the count zero-values engine gap (POSITIONS, OUTCOMES).

## Proposed disposition summary

- OWNER-QUESTION (ask in this order; 1 first, it decides several by derivation): 1 `one-scope-rule`, 2
  `case-flag-by-spelling` (with (a)-(c)), 6 `bound-argument-in-loop`, 7 `direct-first`, 8 `list-under-label`, 3
  `underscore-everywhere`, 9 `spelling-by-scope`, 11 `flag-reach-criterion`, 13 `count-member-edge`, 14
  `zero-bound-alone`, 12 `boundary-in-filter`; low: 18, 19, 21, 22.
- DOC: 4 `zero-from-several`, 5 `known-nothing-warning` (or a question), 10 `value-hole-flags`, 16
  `shorthand-is-default-name`, 17 `settings-natives`, 20 `pattern-reuse-flags`, 24 `call-is-body`, OUTCOMES-8's reason,
  NAMES-C2's wording, the evidence items.
- NOTED-FORCED / ruled knowingly: 15 `count-copy-scope`, 25's list. Parked: 23.
- REJECTED: none outright (PRINCIPLES-8 as findings).

## Dispositions RULED

The manager ruled every proposed disposition in the record entry quoted whole below (no owner words). The owner
questions it orders were then asked one per turn; their answers are later record entries (one-scope-rule and
case-flag-by-spelling RULED 2026-11-30, folded by lane predfold1201 with this review's DOC items).

> ### 2026-11-30 MANAGER — review r117 (predconsist, the consistency audit he asked for): the dispositions, ruled; no owner words
> tags: core/principles core/holes/resolve core/holes/flags core/holes/insert core/holes/zero-values core/holes/count core/holes/value core/labels/rule/gates core/labels/flow lib/search/occurrences lib/builtin/pattern
> The manager's dispositions of review r117 (draft at scratch crit-predconsist/review.md; 25 ranked items, 45 critic
> findings, verifier 38 HOLDS / 7 PARTLY / 0 REFUTED). Accepted as drafted: OWNER-QUESTION, asked one per turn in the
> draft's order: one-scope-rule (first; with r116's F-13 general form and bound-and-environment), case-flag-by-spelling
> (with r116's flag-inside-and-side, case-split-by-spelling, minus-i-over-result and r117's (a)-(c)),
> bound-argument-in-loop, direct-first, list-under-label, underscore-everywhere, spelling-by-scope,
> flag-reach-criterion, count-member-edge, zero-bound-alone, boundary-in-filter; low: infinite-operand-tier,
> quantified-test, class-member-case / case-flag-in-condition, case-over-backreference (with no-flag-nonregular-and).
> DOC (to the next fold lane, answer-free): zero-from-several, value-hole-flags, shorthand-is-default-name,
> settings-natives (`some` only; `occurs` with its budget note), pattern-reuse-flags, call-is-body, the settings
> array's reason, NAMES-C2's wording, the evidence items (FLAGS-C3's searched/find-all certification; E's documented
> gaps). known-nothing-warning: the parked trigger read as MET (the manager's call), DOC. NOTED-FORCED: count-copy-scope
> and item 25's list. Parked: default-is-alternation. The review is filed with the next fold lane.
> The manager's reading to test with one-scope-rule: whether "settled where written" decides only WHICH setting a name
> reaches (resolution) or also run-time carry in a loop (item 6 claims it decides bound-argument-in-loop; hit-carry,
> ruled 2026-11-18, is PCRE's carry for a pattern written in place).

## Lessons for the guide

- A whole-definition audit staffed by ROOT CONCEPT (principles / positions / flags / names / outcomes) gave 37 findings
  with 6 overlaps, each overlap from a different side (useful corroboration, little waste); every opus critic finished
  in 7.5-10.6 minutes on a ~3,450-line base file read in parts.
- The OUTCOMES lens (edge outcome tiers + the value model), which the brief's split did not name, found 8 items no other
  lens reached: keep "outcome tiers" as a root concept for consistency audits.
- COMMON overclaimed the run kit ("Both reproduce printed rows"): true for the 5 rows checked, false for three others
  (core.md:1702, 1882, 2493). Before saying a kit reproduces printed rows, run it over a sample per SECTION and list
  the constructs it does not model; critics then spend no time rediscovering engine gaps (four C-items here were that).
- The verifier's record checks corrected four "ruled" fields (FLAGS-1 "not told", POSITIONS-2 "none rules", NAMES-1's
  class, OUTCOMES-5's map warning): on a consistency audit, the ruled/told field is where critics err most.
