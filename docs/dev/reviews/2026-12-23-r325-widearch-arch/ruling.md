# r325 widearch: ruling critic

## Read

COMMON.md; the note (whole); D227; D134 + addendum 1; decisions.md rows, with their addenda: D46 D50 D53 D103 D109 D111 D119 D124 D129 D130 D131 D135 D138 D139 D158 D159 D174 D185 D186 D195 D203 D206 D207 D210 D212 D213 D214 D218 D219 D220 (whole or their decision text); D26 D76 D80 D94 D151 D155 D164 D178 D193 by heading and grep only; architecture.md tiers 1-2 and register rows 6a-6c, 15, 54; ucp_design.md section 0.1 and 3.7; cls_tree_design.md 3.4; eng_compose_arch.md by grep plus its owner questions; plan rows WIDE-CLASS-STEP, DFA-TABLE-DIAL, UCP-LOOKBUDGET, SIZE-ISLANDS, ENG-COMPOSE, DFA-WIDE-STATES, UCP; wclass_timing.py; K67, K200. 7 compiles.
Paths below are under the tree T. "dec" = docs/dev/decisions.md.

## Findings

### RULING-1 CONFIRMED. The note treats the default choice over the VM hybrid as open; for `\p{L}` the ruling was given on exactly that case
Severity: design. Effort: S (text). Blast: design item 2, S5, the D134 bullet, PROBE 3.
- Note, design item 2: "Where today's answer is a VM hybrid (PROBE 3), D227's words about the byte DFA do not settle it."
- D227 "What he was answering" (dec:10665) names PROBE 3's own pattern: "`\p{L}{2,30}@` 1.7 s and 233 KB, ending as a VM with a DFA pre-check", and the cost "1.35 to 2.8 times slower than the VM with its pre-check on mixed and CJK text". RULING (dec:10666): "The character-stepped form becomes the choice for `\p{L}`, and matching slower than today does not stop it." "Today" for that pattern IS the hybrid. The note quotes neither the account nor the hybrid figure.
- What does stay open: D227 lifts D134 item 1 only, so item 2's measured row is still formally owed; and what `--tune=2` gives such a pattern (RULING-2).
- Fix: say the DEFAULT over the hybrid is ruled for `\p{L}` (with the 1.35-2.8 he was shown); the measured row remains owed as evidence and for the classes the ruling does not name.

### RULING-2 CONFIRMED. The ruling's condition "where it is slower" is dropped, and `--tune=2` gives some patterns no byte DFA at all
Severity: design. Effort: S. Blast: the question, answer 3, S8, "The way back is one key", "What is deleted", both owner questions.
- Ruled: "Where it is slower, the byte DFA is kept for `--tune=2`" (dec:10666; his words: "If it is slower, then ..."). The note states it unconditionally ("the byte DFA for it only at `--tune=2`") and builds it as one blanket dial cell. No sentence says what `max-speed` does where the form is NOT slower.
- Run: `pc.sh tree a5.c '\p{L}{2,30}@' -e utf8 --features all --tune=2`: ENGINE "vm", ENGINE_SEL "collapsed-prefilter", 768,949 bytes. With the key set at `--tune=2` this pattern gets that VM hybrid, not "the byte DFA" the ruling keeps. Item 5 sees only the `--engine=dfa` refusal half.
- Fix: carry the condition; add to item 5 (or as an owner question) what `--tune=2` gives (a) where stepped is not slower, (b) where today's form is a hybrid.

### RULING-3 CONFIRMED. D131/D138/D139 "no consequence" is wrong: they and D129 item 4 already rule the walk's set test (S12, P-1)
Severity: design. Effort: S. Blast: rulings table, S12, P-1, item 7.
- D139 item 2 (dec:8936 ff.), for the DFA's other class test: "The scan edge has NO class decision and NO mapping of its own ... It asks the general class table (ROWS) for the class's form at the artifact's position, and emits that form through the SAME emitter the VM uses." D129 item 4 on this very form: "decode, kit test — binary search / page table / bitmap as the dial picks". T6 (`kit`) was accepted under D130.
- So `_isl_seg` as a private binary search is a known departure from a ruled shape, not a fresh "proposed" idea. D131's table also fixes which form each dial position gives, including "+1 does NOT take page2w on \p{L}/Xan".
- The note quotes D129 item 4 but not that clause.
- Fix: move the three rows to "crossed"; P-1 cites D129 item 4 and D139 item 2 as its source; item 7 says the shape is ruled and only its timing is open.

### RULING-4 CONFIRMED. D119 "no consequence found" is wrong
Severity: doc/design. Effort: XS.
- D119 item 5 (dec:8072 ff.): "EVERY MECHANISM IS AN AXIS: a `-fno-` deny flag on landing, hence the answer-identity sweep denied/forced (`make test-axes`), its own sabotage row with a reach witness, and an independent revert." Item 4: "a speedup that grows artifacts materially takes a `--tune` position, not the default", which is the rule D227's dial half follows.
- The note's key, test lever and sabotage list ARE this item's consequences. D111 (axes.def is the one source every reader derives from) is likewise relied on by S7, not consequence-free.
- Fix: list D119 items 4-5 and D111 as relied on (D119 item 5 read with D195).

### RULING-5 CONFIRMED. T4 is ruled as part of the UCP design, and the note changes its shape without saying so; its unit is not handed on
Severity: design. Effort: S. Blast: RM-2, S8, S10, item 1, "Zero hits ... any name for T4".
- D130 (dec:8828; Frank: "I agree to all 9") accepted ucp_design.md, whose T4 (ucp_design.md:108-125) has: the dial INSIDE a predicate ("θ is a pinned `--tune` cell read by the predicate"), the unit "summed byte-automaton states ≤ θ", per machine, and TWO levers (`-fno-cls-bytes` forces the stepped form, `-fno-cls-island` denies it).
- The note builds T4 with: the dial as a deny cell, one key, deny only. Its D130 row says only "the line is θ's successor". Item 1 lists "byte states" as one possible unit without saying T4 already names it. The absence of `decline` IS stated.
- There may be good reasons (S10's: no state count exists before lowering). They must be given as departures, with the design free to confirm them.
- Fix: a three-line "differs from T4 as ruled" list: dial place, unit, the missing force lever (D46 item 2 is met by a deny alone, so that one is only a statement).

### RULING-6 CONFIRMED. D134's owed row is placed in a table that cannot hold it, and its trigger is misread
Severity: design. Effort: S. Blast: S5, the D134 bullet, item 2, RM-2.
- S5 classes the choice "ROW in S1's table". S1's own cell says that table's results are ANDed masks and "No cell can say 'prefer'". The general form's table cannot hold it either: it starts from "Given that the DFA runs this pattern". So D134 item 2's "ROW in the engine-selection first-match table" has no home in the note.
- "It comes due here": addendum 1 (dec:8896) gives "Trigger: U4 or the D134 timing measurement, whichever comes first; it is due before the `island` row's mask changes." In the note's shape that mask does NOT change (RM-2: "The engine table keeps its row"), so the quoted clause is not what fires. The first clause may be: the 2026-12-24 run times stepped against `--engine=vm` and against today's hybrid. The note does not say whether that run IS the "D134 timing measurement".
- Omitted from the same addendum: the method card (arm `cs`) is UNMEASURED.
- Fix: say which clause fires; name the place of an engine-level row (or say that the design must choose it); name the method card.

### RULING-7 CONFIRMED. The accepted engine-composition note is not cited, and it already has rows for this form
Severity: design. Effort: S. Blast: requirements, "Register rows looked up", RM-1, general form.
- `grep -nEi 'compose|PR-K' subject/wide_class_arch.md`: no hit. docs/design/eng_compose_arch.md is ACCEPTED (plan.md [ENG-COMPOSE]; owner `adopt-shape`: "confirm with amendments"). It holds: a member row "char-step machine" (:113, fallback "none: a capability route", lever "none: D46 gap"), which this feature changes; proposed row PR-K (:252), one accessor for `Ctx.island_route`, `Nfa.lower.island` and `Dfa.island`, "42 bare reads of three spellings"; and the owner's answer `optional-spend-cap` = no shared budget (:425), which the "optional form with a way back" relies on.
- PR-K lives only there (architecture.md has no such row), so a register search misses it. RM-1 splits one of the three spellings without mentioning the other two.
- Also: plan.md's [ENG-COMPOSE] "Held until" list names [UCP-LOOKBUDGET] and [SIZE-ISLANDS], both used here as triggers or requirements.
- Fix: cite it, dispose PR-K, and state that the member row's fallback and lever cells change.

### RULING-8 CONFIRMED. "So K67 and K200 ... on the others they stand" is false for K67
Severity: doc. Effort: XS.
- docs/dev/known_issues.md:1887: "K67 — FIXED 2026-09-29"; the witness `\p{L}+` compiles in 0.37 s of CPU. K200 is open and its short witnesses do contain `\p{L}`.
- Fix: drop K67, or say it is fixed.

### RULING-9 CONFIRMED. The public off switch is called answered in one place and open in two
Severity: doc/design. Effort: XS.
- "Open questions": dropped as answered, "the off switch (D195's rule)". Item 9 hands it to the design; the general form says "a test, and perhaps a caller"; S7 calls it an "internal key".
- D195 (dec:10256): public for "a mechanism that can be SLOWER on real input". D227 presumes this one can be. The gate's allowance (architecture.md, tier 1) is "a slowdown the user can turn off". So the need for a caller switch follows; spelling and bit are the design's.
- Fix: item 9 becomes "a public deny is owed under D195; the design picks spelling and bit, or argues that `--tune=2` suffices".

### RULING-10 CONFIRMED. The speed gate has a hole for classes the line takes that are not `\p{L}`
Severity: design. Effort: XS. Blast: goals section, the D186 row.
- Goals: "D227 trades it by name for `\p{L}`. The gate still holds for every pattern the line leaves alone". Patterns the line TAKES that are not `\p{L}` (`\w` under `--ucp`, `\p{Lu}`) fall in neither. The D186 row says "D227 is the exception" with no limit. Its extension is the manager's unruled reading (dec:10668).
- This is the one place where the ruled and unruled halves blur. The requirements, REQ-OPEN and `which-classes` keep them apart; answer 1 and the general form use the wide wording unmarked.
- Fix: "for other classes the exception waits on `which-classes`", in both places.

### RULING-11 CONFIRMED. `which-classes` omits what bears most on it
Severity: doc. Effort: XS. The question is genuinely the owner's and unanswered.
- His own words, D206 addendum 3 (dec:10421): "perhaps we need one for \w and similar large classes". The note cites the addendum and leaves this out.
- D130 addendum 1: a wide UCP set compiles as its `\p{..}` spelling, "`(*UCP)\w+` is byte-identical to `\p{Xwd}+` (613 KB)".
- The cost side is missing: a yes also accepts the slowdown for those classes, and the timing script's 9 patterns (wclass_timing.py `PATS`) have no `\w` under `--ucp`. The question shows only the size gain.
- Its compile figures hold (613,395 and 36,338; see held).
- Fix: add both citations and one sentence on the slowdown and on the missing timing.

### RULING-12 CONFIRMED. `hybrid-prefilter` is asked too broadly, and one question is missing
Severity: design. Effort: S.
- It speaks of "Some patterns run on the VM with a DFA in front" and shows only `\p{L}+(?=ab)`, which the form cannot take. `\p{L}{2,30}@` is also a VM with such a DFA, and the form CAN take it. As worded, "no for now, today's form stays" would undo the ruling for D227's own example.
- Missing: the match-here loss (S14, item 4). A failing `rx_match` that "stops at once today would scan on" grows with the text, so it is not a constant factor. D227 returns an extreme loss to him, and the timing covers find-all only, so nothing scheduled would show it.
- Fix: limit the question to patterns the form cannot take; state in item 4 that a match-here loss that grows with the text goes to the owner with its figure.

### RULING-13 CONFIRMED. Item 5's second branch is not the design's to choose
Severity: design. Effort: XS.
- "or the spec sentence changes": tuning.md:1465, "no position may move the refusal set in either direction", is the dial's acceptance contract, and D103 item 1 lets the dial's contract change "only by an explicit ruled diff".
- Fix: the design either keeps the sentence true or brings the change up for a ruling.

### RULING-14 CONFIRMED. D135's obligations are asserted, and its spec places are missing from item 11
Severity: doc. Effort: XS.
- "the way back is not a degrading rung (S6)". D135 item 2: "the lane classifies each rung with measurements, and the spec lists the classification." The precedent supports the note (compile.c:1707, `decline-product`: "a declined optional move is no fallback of today's artifact"). But a decline to the hybrid can be the slower outcome: D134's context has the stepped form "4-5x faster on ASCII/latin1".
- limits.md section 8.4 (:374 ¶1b describes `decline-product`; :388 ¶3 the classification) is not in item 11's list.
- Fix: cite the precedent, hand the classification to the design, add limits.md 8.4.

### RULING-15 CONFIRMED. [DFA-TABLE-DIAL] is said to be answered for this class; half of the remark is not
Severity: doc. Effort: XS.
- "even then, if it busts the cache its debateable" is about the highest position itself. D227 does not take it up, so whether `--tune=2` builds a cache-busting table for `\p{L}+` stays open. The quote also stops before "i wouldn't base any sizing on this one" (plan.md [DFA-TABLE-DIAL]).
- The row's trigger, "the next change to engine selection", is met by this feature. The note does not say so.
- Fix: say "answered in part", and dispose the trigger.

### RULING-16 CONFIRMED. The goals section does not answer goal 2's CHECK
Severity: doc. Effort: XS.
- Goal 2 is "Data lives with the code that modifies it; everything else uses its accessors". The note's goal 2 entry is about the engine mask's shape (a tier 2 rule filed under it). The CHECK asks, for each record read or written across files, for the accessor or the register row that adds it. S2, the new form field and the size fact are all cross-file. Row 6a is cited in the register section only as "names writer and readers"; PR-K (RULING-7) is the accessor.
- Goals 1, 3 and 4 answer their CHECKs (goal 4 except PR-K).
- Fix: one sentence naming the accessor for the form and for the size fact.

### RULING-17 CONFIRMED, small ones (doc, XS each)
- D213 is relied on, but D219 (dec:10579) settles it: "`A & B` has no size limit of its own". Cite D219.
- D212: only addendum 1 is disposed. Its main decision, "a narrowing is never applied first and reported after" (written for [FLIP-LOSSES], as a D186 addendum), bears on item 4's "a narrower condition" if a timing loss is the reason. Cite it.
- S8 says `max-speed` differs from `speed` "in no cell"; item 11 quotes the spec's "differs from `+1` only on λ's row". Both are true (tune.c: the λ row is not a cell of that table), but S8 should say "of this table".
- D109 (per-attempt state only) is the ruling behind "the retry carries nothing from the failed attempt"; not cited.

## PROBED-AND-HELD

- Owner quotes, word for word against their source: 3 of 3 match (D227's, both clauses; "No loss figure was given as a ceiling: an extreme one goes back to him", which is the record's text and is not presented as his; the [DFA-TABLE-DIAL] remark, exact but cut short, RULING-15).
- D227's ruled and unruled halves are kept apart in: requirements, REQ-OPEN, `which-classes`. The exceptions are in RULING-10.
- Dispositions tested and right: D46 (item 2 needs a deny OR a force; DFA_SCAN reports the choice), D50, D53, D103 (a ruled diff, except RULING-13), D124, D158, D174, D185, D195's rule as stated, D207, D210, D214, D218, D220, D212 addendum 1 (the note does not claim a build go). D159, D203: no consequence that I could find.
- D206 and addendum 3 as summarised; the 16,384 budget is stated right.
- Both owner questions are unanswered in decisions.md (owner.md is denied, not checkable).
- Compile claims in the owner questions, less the harness's ~800 bytes: `\w+ --ucp` 614,201 today and 37,144 forced; `\p{L}+(?=ab)` 560,175 today (VM with a DFA scan), refused when forced. PROBE 8 at `--tune=2`: refused today, 34,877 forced.
- The note's account of the timing (find-all only, a VM-only arm, cells over 4 times printed) matches wclass_timing.py.
- Design items 1, 3, 6, 8 and 10 decide nothing the design owns.
- No existing home for the size fact in src: `nonascii_part` (dfa.c:202) finds the part of an interval list above ASCII but is file-local and runs during the build. The PLANNED unit is T4's (RULING-5).

## End

CRITIC COMPLETE
