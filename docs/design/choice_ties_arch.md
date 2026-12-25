# A choice depends on the data it needs, not on the method that made it: architecture note
STATUS: DRAFT, revision 1, 2026-12-25, lane tiearch. Not reviewed. No build go; nothing under `src/` was changed.
FORM: full   (trigger: 88 existing ties, 18 site-map rows; mechanisms added: none new in kind, see "The general form")
TREE: T = d44fb7398
REQUIREMENTS: D234 and its addendum 1, D233, D208 addenda 9 and 10 (decisions.md @T); [CHOICE-TIES] (plan.md @T); `docs/dev/lanes/choiceties_report.md` and `choiceties_evidence/ties.tsv` @T; `lane/findwhy:docs/dev/lanes/findwhy_report.md`
REGISTER READ: `docs/dev/guide/architecture.md` register @T, `docs/design/stream/roadmap.md` areas @T

**The question.** A "tie" is a place where the compiler decides one thing by looking at which method was chosen for another. There are 88.
What shape lets a choice depend on the data it needs, so that a new method that makes the same data is served without visiting every tie?

**The answer in short.**

1. **Half of the answer is already in the tree.** How a search start is found and how the match is finished are joined by data today: each way of finding
   a start states what it gives, each finisher states what it takes. Derived from those declarations, the window search in front of the VM is
   *already allowed* (J-1). It does not happen because one hand-written condition beside the table asks "does the DFA finish?".
2. **What is missing is mostly not positions.** Of the 41 conditions that ask for data, 10 ask only for a position, 28 only for a property of the match or of the engine
   ("may a call give up", "is one start tried", "who fills the groups"), 3 for both. The table has a type for positions. It has none for properties.
3. **The count.** The owner's option (pairs of methods, many-to-many) carries 64 of 88 as they stand, 22 with a value test beside the pair, and has nothing to say on 2.
   Joining by data carries 77, and 11 stay as named exceptions. A third form (keep the conditions, make each ask one named question) carries 41 and 10, and leaves the 37 route masks kept by hand.
4. **Tomorrow.** A DFA that fills moving groups: 17 places to revisit under pairs; under data one row that states 9 things (4 positions, 5 properties), plus 3 exceptions to re-read.
5. **Leaning:** join by data. The many-to-many list the owner describes is then the *printed result*, not the thing maintained, and a direct pair stays legal as an exception with its reason written on it.
6. **Four small steps first, no emitted byte moved.** The first step that moves a byte is a separate go and needs a price.

The counts are judgments by reading, one per tie, in `tiearch_evidence/forms.py`; the script only adds them up. `C-n` commands are in `tiearch_evidence/sites.sh`.

## Goals served

This note's goals, in priority order on conflict:

| # | goal | who benefits | measured by |
|---|---|---|---|
| G1 | a new method is added in one place | the owner, the next engine lane | places to revisit for a DFA with moving groups: 17 today, at most 5 |
| G2 | every tie that stays says why | whoever reads the code next | ties with no stated reason: 32 today, 0 |
| G3 | no pattern gets slower or changes its answer because a tie was *restated* | users | emitted bytes moved by the restating steps: 0 |
| G4 | a new method tie cannot come in unseen | main | the check fails on each of its planted ties |

Non-goals: a faster search (untying permits one, a later step writes it); a general cost model (D186, pricing deferred); one engine.

Tier-1 goals: clear module lines and "one question, one primitive" (served), small units of focus (served), notice siblings of a decision family (served). Traded against: nothing;
the ride-along rule is respected by the order in "The path".

## Requirements read

The owner's words, exact (D234): "Also, my concern with your description suggests deeper paths in the logic: A follows B follows C. So changing C means losing A.
Many of these components should be individually examined and not tied to some path."

Addendum 1: "For the tie work, I'd like to look for an architectural fix. I suspect a bunch of these are structured in procedural code. I don't want to specify method, but a data driven method might be better.
Even the ones that are ok today might not be good tomorrow. Also, the ones that depend on others should depend on that data, not that method. Dfa captures show it's not the method that produces the data (captured in this case)"

His option: "An option is to maintain a method tie but change it to many-to-many so if a new method satisfies, it can be added."

D233: "When timings show a loss for some method, study the artifact to learn exactly why the loss occurs." D208 addendum 9: captures step 4 is built switched off, then the search choice is mended for every pattern,
then the switching question; the mend has no build go. D208 addendum 10: only the backward pass's floor of the `^` design has a go.

Vocabulary. A **hand** is what a way of finding a start gives (`CT_*`: a lower bound, an upper bound, a candidate, a verdict, a hit of a needed word, a start, a set of ends). A **route** is
one of three hosts whose loop the text is written into (`DFA`, `ATTEMPT`, `VM`). A **finisher** is who confirms the match and reports it. A **row** is one method in a declared table.
"Property" is this note's word; the stream roadmap calls the same thing a field of the seam's card (`accepts`, `offers`, `demands`, `proves`). It has no type in the tree at T.

REQ-OPEN: whether a price is wanted before any search is untied (question `untie-price`).

Rulings crossed: none. Relied on: D124 (organize by the question; "the engine appears only as a ROW PREDICATE and a CONSUMER HOOK"; an engine-local copy of a shared decision is a defect),
D153 (remodel first), D156 (LOCATE x FINISH), D158 (an optimization never turns an answer into a give-up: the reason behind four ties), D185 (steps ride along), D186 (a choice change is a row with evidence; no regime loses),
D122 and D163 (one kit; a split is composed from parts). "Revisit when" triggers of D122, D124, D156, D163, D185 and D186 were read: none is met by this note. D156's (a result no typed hand can express) is not met: all 13 position items fit the hands that exist.

## 1. The data

**Positions.** All are typed today, as hands.

| datum | who gives it today | who needs it today | stated today? |
|---|---|---|---|
| no match starts before here | the first jump, the re-jump, a widened scan, the landmark walk | the search loop, `search-from` | yes, `LOWER` |
| a place where a match may start | every start search (NEXT) | the DFA's forward pass, the VM's attempt | yes, `CAND` |
| the exact start | window search, backward pass, the short ways back | the reporter, `verify-at` | yes, `START` |
| the exact end | the forward pass, the window search | `report`; the VM's window ceiling | **implied**: a "span" hand is the start bit alone |
| a set of possible ends | the backward search (`rev-end`) | the constant priority | yes, `ENDSET` |
| the place of a needed word | the presence test | the first jump, the landmark walk | yes, `HIT`; which word it is lies outside the hand |
| no match at all | presence, window, width, any search | the caller | yes, `VERDICT` |

**Properties.** None is typed. Some have an accessor, some are read off a method's name.

| datum | who can say it | who needs it (lines of forms.tsv) | stated today? |
|---|---|---|---|
| exact, or finds too much | the lowering (records what it erased) | 18, 27, 43, 44; also the hand's own degrade | accessor `pcrec_cand_lang_exact`; four readers ask the prefilter kind instead |
| a call may give up, and where | the VM's frames and budgets | 9, 13, 47, 49 | half: `.contract` on LOCATE and presence rows; the readers ask "is it the VM?" |
| one start or many | BOUND's row (`.one`) | 9, 19, 23, 29, 46, 49 | a field; 46 compares the row's *name* |
| can match nothing | the pattern | 6, 7, 20, 21 | accessor; what 6 wants is different: "would the scan narrow anything?" |
| which machine exists | the builds | 22, 32, 34, 39, 40 | flags (`anchored_ok`); 40 builds by *who finishes*, not by who asked |
| who fills the groups | today: the VM, or the fixed-place record | 1, 42 | **no**: read as "the engine is the VM" |
| what the search looks for, how common it is | the start search's row | 11, 12, 30, 35, 36, 50 | payload fields; 35 is a list of row *names* |
| code for this host is written | the row's text hooks | 24, 25 and 23 of the masks (7 more masks repeat a take cell) | **twice**: the hook and the route mask |

`.hands`, `.gives`, `.take` and `.needs` therefore state the positions and the machines. Missing: the exact end as its own bit, and every property as something a row *states*.

**What the route word hides.** `CAND_ROUTE_VM` answers four questions: whose loop hosts the text, which machine exists, who finishes, who fills the groups. A DFA that fills moving groups, and captures step 4, each separate two of the four.

## 2. Three forms

**(a) Pairs of methods, many-to-many (the owner's option).** Every tie is a declared list: "cover: DFA". A new method is added to each list where it satisfies.
Strength: the smallest change, since `.routes` is this already; any reason, a price included, can be a pair. Weakness: a pair does not say why. Of the 37 masks that exist, 15 had no reason anyone could find, and that is this form in use.
A reason column mends the reading, not the revisiting: each new method is still judged against every list.

**(b) Two lists joined by data.** A method states what it gives, a choice states what it needs, and the allowed pairs are derived and printed. A direct pair is legal only as an exception carrying its reason.
Strength: a new method is one row. Weakness: it needs the property vocabulary, and a property stated wrongly is wrong everywhere at once. It also permits more than anyone has shown to be fast, so it must be able to say "allowed, no price yet".
Items are of two kinds, hands (which exist) and properties (new). A property is a fixed, short list with one owner.

**(c) Conditions that each ask one named question.** Suggested by the code: four private tables of conditions exist (`cover_conj[]`, `lmwalk_conj[]`, `split_conj[]`, `revend_forms[]`) and [ROWCONJ] already plans one type for them.
Each condition names the datum it reads and its class (soundness, profit, fit). No relation is derived. Strength: it reaches readers outside the start table. Weakness: masks stay hand-kept, and no list of pairs exists to look at.

(b) and (c) are not rivals. (c) is how a condition with a computed value is written; (b) adds that the datum is stated by the giver and the pairs follow.

## 3. The count that decides

All 88 ties, `python3 -I docs/dev/lanes/tiearch_evidence/forms.py docs/dev/lanes/choiceties_evidence/ties.tsv`:

| form | carried, no exception | by an exception | not carried |
|---|---|---|---|
| (a) pairs of methods | 64 | 22 (the pair needs a value tested beside it) | 2 (no method in the condition) |
| (b) joined by data | 77 | 11 | 0 |
| (c) one named question | 41 | 10 | 37 (the masks) |

The 11 exceptions of (b), all with a reason:

| lines | reason |
|---|---|
| 2 | a step built and not turned on (fixed groups on the DFA); goes when captures step 4 switches |
| 3, 4 | the caller named an engine: a contract, permanent |
| 8 | a callout with a scan in front: a stage not built |
| 17, 28 | where a call gives up is a ruling, not a datum of the search; permanent until re-ruled |
| 57 | a stamp's spelling (`ceiling`, VM only); goes with the next stamp change |
| 10, 15, 45, 48 | only a preference is left and no price exists: "dominated", no jump after a lone-byte test, smaller tables for the DFA only, a split only when the backward search serves its second part |

Of the 47 ties choiceties judged needed for a right answer, (b) carries 43 as data and 4 as exceptions, none as a price. That is the test that (b) does not lose a safety reason.

**What the counts do not say.** (a)'s 64 is a weak pass: a pair can carry anything because it states no reason. In (b) 26 of the 77 are ties with no reason found, carried because the datum they would need is one the other side already gives; that shows they are *allowed*, not that they are fast.
36 of the 37 masks are carried by (b): 28 repeat what the row's text hook or take cell already says (`masks.py`), 2 differ from their hook, and 6 are the VM's retry rows, which follow from who takes a candidate. The 37th is `ceiling`.

**The test of tomorrow**, places to change or re-judge, on paper:

| new method | (a) | (b) | (c) |
|---|---|---|---|
| a DFA that fills moving groups | 17 (every line naming the finisher or engine) | 1 row stating 9 things; 3 exceptions re-read | 9 questions answered in 9 places; 3 exceptions |
| captures step 4 (search by one engine, finish by another) | the same 17 | 2 rows; 3 exceptions, one of which it deletes | 9 questions, each now asked of the right one of two engines; 3 |
| the window search in front of a VM | 2 pairs (31, 40) and the price | the price; and 40 must build the machine the search *reads* | as (b) |
| an engine nobody planned | 59 (17, plus the lines naming a loop, 42 of them) | 1 row; 4 exceptions; its text hooks | 12 questions; 37 masks; 3 exceptions |

(b) is not "1 against 17": the one row holds 9 answers and each needs a proof. The gain is that they sit together, a missing one can be refused, and none is a search through the tree.
A control that does not share this count's source: the accepted note on the moving-groups DFA (`dfa_engine/tdfa_arch.md`) listed at least 22 decision sites touched, from its own greps.

## 4. Prices

Restating a tie moves nothing. *Removing* one lets a search compete where it never did, and today many win by being first.

| kept apart today by | the choice that would need a price | what exists |
|---|---|---|
| who finishes | window search (`cover`) against the forward pass | none. findwhy: 435,199 matches over 96 patterns, all groups equal; fewer instructions on most, more on 8 to 16 |
| who finishes | landmark walk | a margin; its 10 bytes a hit are marked UNMEASURED |
| the loop | word, pair and byte searches in the VM's own loop | none; one old figure against (0.6 of the speed where 80 % of the text is the byte) |
| the loop | the VM's start table; the DFA's narrowed start set | none, both marked UNMEASURED |
| widened scan | the clamped retry | one figure, another machine, mixed |
| can match nothing | a scan in front of such a pattern | none for this shape; answers equal on 132 of 132 |
| the test in front | the first jump | none; the re-jump has one |
| the backward search | `rev-end` against anything | none; serves a VM already (`(ab)$`, probe) |
| the engine | the DFA over the VM | none; D208 addendum 9 owns the question |
| BOUND's row | `one-attempt`, no test in front | none |

Priced and calibrated: `adaptive-dense` and the kit's own window and presence choices. No figure is proposed here. Until one exists the condition stays, in class *profit*, with the words "no price yet".
The kit's loop is mended before `cover` is untied (findwhy): untied first, 18 more searches would take the slow loop.

## 5. Allowed is not written

Derived from `cand_rows[]` as it is (`join.py`, `join.tsv`; J-1): every hand of all 6 ways to locate has a row that takes it on the DFA **and on the VM**. None is refused by its data.

| pair allowed by data | written? |
|---|---|
| window search, then the VM | yes: its text is in the DFA-shaped scan the VM already calls; findwhy ran it. One condition stands in the way (31), and the machine its proof reads must be built (40) |
| backward search, then the VM | yes, used today |
| landmark walk, then the VM | **no**: its text asks the finisher to verify a seed in the middle of the walk |
| word and byte searches in the VM's own loop, no scan in front | **no**: of 14 NEXT rows one has VM text (C-6), the start table. The search loop there has no place to hold the others |
| the DFA's narrowed start set in the VM's loop | no, and it reads a DFA |
| a split with a VM part | no: the controller has no answer to a part that gives up |
| a callout with a scan in front | no: a stage not built |

So "allowed" and "written" are two columns. Written is the text hook, which already exists; the mask is the third, redundant one. The printed list must show *allowed, not written* as its own state, because that list is the inventory of work feature lanes can pick from.

## 6. The check that keeps new method ties out

**Reads:** (i) every line under `src/` that names an engine, a loop, a finisher or compares a row's name, 188 lines at T plus 2 name compares (C-1, C-3), outside a marked accessor block; each must be on a list with its reason, and the list may only shrink;
(ii) that every condition in a declared table names its datum and class; (iii) the derived list of pairs, pinned, so a change shows as a diff in review. Model: `tests/core/flag_access_check.py`, which does (i) for the option word.

**Cannot see:** an engine test behind an honest-looking name (`fills_groups()` that returns "is it the VM"); a fact stored earlier from an engine test (`product.dfa`); a wrong value; a reason that is untrue.
Partial answer to the first: over the test patterns, print each property that never differs from one engine's identity. Today "who fills the groups" would be on that print, correctly, until a pattern with fixed-place groups splits them. It is a report to read, not a pass or fail.

**Shown to fail** by planting, in a borrowed copy: an engine test in a condition; a row-name compare; a mask wider than its hooks; a condition with no datum; a removed exception. And a floor on the lines seen, so that a scan which read nothing fails (K35).

## Site map

Commands: `sh docs/dev/lanes/tiearch_evidence/sites.sh REPO`; output `sites.out`. Counts from a list of names are floors.

| # | site | command | today | class | rule |
|---|---|---|---|---|---|
| S1 | `cand_rows[]`, `cand_nodes[]`, emit_dfa.c | C-4, J-1 | positions and machines declared; properties not | WIDEN | a shape states the inputs it covers |
| S2 | `.routes` of 57 rows | `masks.py` | 20 all routes; 28 repeat a hook or take cell; 2 differ; 7 stand alone | SHARED | one question, one primitive |
| S3 | `pred-memchr`, `all` (the two that differ) | `masks.tsv` | text written by the loop, not through the row's hook | WIDEN | act through the row |
| S4 | `cover_conj[]` known.c | C-4, C-8 | 14 conditions, private type; one asks who finishes | SHARED | declared tables |
| S5 | `lmwalk_conj[]`, `lm_next_declines[]` lmwalk.c | C-3, C-4 | 10 conditions; a list of row names | SHARED | act through the row |
| S6 | `split_conj[]` compound.c | C-3, C-4 | private type; one compares a row's name | SHARED | act through the row |
| S7 | `revend_forms[]` emit_dfa.c | C-4 | private type | SHARED | declared tables |
| S8 | `cand_route_of`, `cand_finish_of`, `pcrec_cand_finisher_dfa` | C-1 | one word for four questions | ACCESSOR | an accessor answers a question the caller has |
| S9 | presence, first and next conditions, emit_dfa.c | forms.tsv 9-26 | hand-written functions, method names among them | ACCESSOR | one question, one primitive |
| S10 | retry conditions | forms.tsv 27-30 | the prefilter kind stands for "exact" | ACCESSOR | same |
| S11 | `analyses[]`, `pf_admits[]` select_engine.c | C-4 | tables already; `pf_admits` asks "nullable" for "would not narrow" | ROW | declared tables |
| S12 | the engine verdict's 39 readers | C-2 | `fit.chosen` read for its by-products | ACCESSOR | register row 2 |
| S13 | `build_anchored_dfa` compile.c | C-7 | built when a *finisher* needs it; two searches read it too | WIDEN | S1's `needs` covers finishers only |
| S14 | lowering picks, compile.c | forms.tsv 43-45 | "exact" asked as "is it the DFA" | ACCESSOR | one question, one primitive |
| S15 | `iter_retry_rows[]` emit_iter.c | C-2, C-4 | keyed on the engine; means "who fills the groups" | ACCESSOR | roadmap A-ENTRY, X15 |
| S16 | `site_kinds[]` emit_dfa.c | C-4 | a table; its keys are engine and loop | AS-IS: it translates into the kit's own words, which name consumers; changing them is a kit event |
| S17 | the table self-check (trace build) | by reading | checks hands, cycles, takes | ROW | a check for properties joins it |
| S18 | the memo keys of S4 and S5 | C-2 | keyed on the engine chosen | ACCESSOR | must key on what the conditions read; moves with captures step 4 |

## Register rows looked up

| row | why it matches | verdict |
|---|---|---|
| 1 rows carry their recover/finish act | S1 | NOT CARRIED: no new act here. WHERE has drifted: `cand_rows[]` :12205, `unanch_scan` :15951, `emit_rev_end` :17061, `emit_landmark_walk` :17272 |
| 2 engine identity asked one way | S8, S12, S6 | this note is its shape: "one way" becomes "the question it stands for". RIDES reader by reader. WHERE: the name compare is compound.c:274 |
| 12 the stream's areas | A-SEAM (S1), A-READS (S4-S7), A-ENTRY (S15), A-VERDICT (S12) | A-SEAM's agreed end state already gives the seam a card with `accepts`, `offers`, `demands`, `proves`: form (b) in other words. RIDES |
| 19 one first-row walker | S4-S7 | used, already satisfied |
| 30 NOTED: landmark-move emitters re-test through a predicate | beside S9 | NOT CARRIED: no text is touched |
| 46 reach from declared tables | S2, S17 | NOT CARRIED: the derived pair list would be one more table for it |
| 54 analyses' recorded-value column | S11 | built; the pattern for how a property is recorded |
| [ROWCONJ] | S4-S7 | RIDES FIRST; its trigger fired and it is carried on touch |

Rows PROPOSED (main writes them, if accepted):

| remodel | shape (rule) | where | event | size, gate | deletes |
|---|---|---|---|---|---|
| route masks derived from the text hooks and take cells | one question, one primitive | S2, S3 | on this note's go, or the next new start-table row | S, no-mover | 30 hand-kept masks |
| seam properties stated by the giver | a shape states the inputs it covers | S1, S8-S10, S14, S15 | captures step 4's search/finish split | M, no-mover | engine tests, reader by reader |
| a machine is built for whoever reads it | same | S13 | untying `cover` | S, moves artifacts on a VM | "built because the DFA finishes" |

Noted deviations proposed: none.

## Remodels that land first

Each is answer- and byte-identical, and lands without any feature. Gate for all four: byte identity over the corpus and the realistic list, both encodings, plus the start-table dump unchanged. No cell moves, so there is no timing gate.

| unit | changes shape | size | binds it | deletes |
|---|---|---|---|---|
| T1 masks from hooks | S2, S3 | S | the self-check, the axes listing, the stamp-absence rule, mech rows anchored on mask lines | 30 masks; the possibility of a mask with no text |
| T2 one condition type | S4-S7, with class and datum columns | M | mech anchors in the four tables; the `why` texts, which are observable | 3 of 4 private types; ratchet row R19 |
| T3 properties | S1, then S8-S10, S14, S15 one reader at a time | S each | the memo keys (S18); the writers of the engine verdict, which must set or derive the properties in one place | the engine test in each reader; `lm_next_declines[]`; the name compare |
| T4 the check | section 6 | S | `make test` cost: one source scan | nothing; it starts with T3's leftovers as its list |

T3's rule: a condition with a reason is restated as the property. One with none (31 and 33 among them) is restated as class *profit*, "no price yet", and stays in force. That is what keeps T3 byte-identical and separates it from untying.

## 7. The path, and what rides along

T1 and T2 are independent of each other and of feature work, but T2 touches the split's table.

- **Captures step 4** asks the same ~40 readers "search, finish or caller?". T3 asks them "which property?". Two passes over the same lines collide. T3 therefore rides step 4's unit that gives the search its own engine: each reader is moved once, to its property *of the right engine*.
  T3 before it would move each reader twice. If step 4 slips, T3 can still start with the readers step 4's design marks as asking about neither engine.
- **The `^` design:** its floor unit (which has a go) touches none of this. Its scan-choice table writes the same verdict record as T3: whichever comes second rebases. Its unit that makes the split's admission ask a property removes tie 46 and is an instance of T3; it lands before T2, or T2 absorbs it.
- **The moving-groups DFA** should not be built before T3: it is the method this note is for.
- **Untying** comes after, one choice at a time, each its own go under D186: first `cover` in front of a VM (after the kit's loop mend, with findwhy's timing and S13), then a scan in front of patterns that can match nothing, then a byte search in the VM's loop, which must first be written.

## The general form and its siblings

General form: *a giver states items; a taker states needs; the allowed pairs are the join; a pair forbidden or preferred for another reason is a row with its class and reason.* Family today: LOCATE to FINISH and to RECOVER (built this way), `reads`/`kfields` between slots (declared reads, no values), `cover_conj[]`,
`lmwalk_conj[]`, `split_conj[]`, `revend_forms[]`, `pf_admits[]`, `analyses[]`, `site_kinds[]`, `iter_retry_rows[]` (C-4). `src/` holds at least 170 declared tables (C-9); the others were not judged.

Planned rows shown to fit: captures step 4 (`fills groups` by the finisher, `exact` by the search: two givers); moving groups (one giver, `gives up: no`); a landmark walk before a VM (hand `HIT`, state *not written*); a predicate checker as finisher (takes a span, fills no groups). None needs a new kind of item.

Unlocks, each with its trigger: a printed list of allowed-but-unwritten pairs (trigger: T1 landed); refusing an engine row with an unstated property at build time (T3).

## Seams

| seam | writer | readers | facts down | facts up | new calls | text round trip |
|---|---|---|---|---|---|---|
| start search to finisher | the LOCATE row | FINISH, RECOVER, find-all | hand, and now properties | none | within gen/ | no |
| engine verdict to its readers | select_engine.c | lowering, gen/ | properties beside the verdict | none | opt/ and gen/ read core/'s record: the direction of today | no |
| pcrec to kit | `site_kinds[]` | the kit | unchanged | unchanged | none | no |

## What is deleted

T1: 30 masks. T2: 3 condition types. T3: engine tests in the readers it moves (17 of the 88 ties name the finisher or engine, 3 of them exceptions), one list of row names, one name compare. Untying: the conditions marked "no price yet", one at a time.

## Standing questions (docs/design/CLAUDE.md)

1. **Measurement regime.** This note reads no new timing. Its cited figures are other lanes', mostly instruction counts; prices would need match and no-match text, and first-match and find-all, since `cover` differs by them.
2. **Independent control.** The 88 lines come from another lane; the verdicts are this lane's alone, and that is the weak point: a second reader should judge at least the 26 "no reason, yet carried as data" lines. `masks.py` and `join.py` read the source text, not a list. The check's control is planted ties.
3. **What moves on regeneration.** Nothing emitted. The pinned pair list moves whenever a row is added; that is its purpose.

## What the design step must decide

1. S1: the closed list of properties, and whether a property is a bit, a value or a question asked of the giver. "Gives up" needs a *where*.
2. S1: whether the exact end becomes its own hand bit, or `report` keeps implying it.
3. S8: where the properties live so that lowering (before the start table) can ask them, and who recomputes them when the verdict is rewritten late.
4. S2: how a row says "no text, by design" (the "none" rows) apart from "text not written".
5. S13: whether the match-here machine is built for a search that only reads it for its proof, or the proof stops needing it (findwhy: its line C4 is evidence and could be dropped).
6. S4-S7: the order of conditions, since the first failing one is the reason printed.
7. Section 6: where the list of allowed engine reads lives, and which reads in emission code are not decisions at all.
8. S14: `45` and the other price lines: whether "no price yet" expires, and what makes someone look again.

## Open questions for the owner

- **tie-form.** Do we join by data, with your many-to-many list as the printed result and direct pairs as written exceptions? TODAY: about half by data, half by method name. EXAMPLE: a DFA that fills moving groups is 17 places to visit, or one row and three exceptions. LEANING: yes.
  What would change it: if the property list grows past about a dozen, or most properties turn out to equal "is it the VM" with no planned method that separates them, then pairs with a reason column are cheaper.
- **untie-price.** When a tie has no reason, may the search compete at once, or only with a measured price? TODAY: it is kept out. EXAMPLE: `(cat)` could use the window search tomorrow; on most texts it does less work, on 8 to 16 of 96 patterns more. LEANING: only with a price; until then the line says "no price yet".

## Commands and probes

- C-1 to C-9: `tiearch_evidence/sites.sh`, `sites.out`. Masks: `masks.py`, `masks.tsv`. J-1: `join.py`, `join.tsv`. Count: `forms.py`, `forms.tsv`, `forms.out`.
- Probe, run on a compiler built at T (`probe.sh`, `probe.out`): `cat` takes `cover`; `(cat)` takes the VM with a DFA scan `unanchored`; `(cat)` with `--no-captures` or `--engine=dfa` takes `cover` again; `\d+-\d+` takes the landmark walk, `(\d+)-(\d+)` does not; `(ab)$` is searched by `rev-end` in front of the VM.
- By reading only: every verdict in forms.tsv; S17; the "written?" column except its first two rows and the NEXT count.
