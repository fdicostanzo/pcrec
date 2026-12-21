# CRITIC ruling: u7span (r266)

## Findings

### RULING-1  The size leaning (one 16,384-cell budget, refuse past it) refuses the owner's own "typical medium" `&` program, and the record already has the measurement
CONFIRMED (record against text). Severity: design.  Effort: S (text, census population).  Blast radius: the `span-size-limit` question, "Size" conclusions 1-2, the census stop rule.
Where: span_row.md "Size", "Questions for the owner" (span-size-limit), "The fail-fast census".
Evidence: owner 2026-11-30 (COND-FAMILY.md:13768): "this is the main form. I expect regular intersections. Look at jsonl which I expect is a typical medium complexity predicate example." Measured in docs/dev/pred/graph_form_findings.md §6.4 (k JSONL rows joined by `&`, WHOLE, minimal states x classes): k=3 (the owner's example) 350 x 31 = 10,850 cells; k=4 26,724; k=5 63,418; k=8 17,474 x 37 = 646,538. 16,384 is passed at k=4 by ONE minimized machine. The budget (limits.md §3.3.4a¶1) counts BEFORE minimization and SUMS every mandatory machine, the checkers' own included, so k=3 is at risk too (inference, not run: the tables are the prototype's, not pcrec's). For a lookaround the budget is a selection knee that "never refuses a compile by itself"; for `&` it becomes a refusal. The states stay under 32,000 to k=8, so the question's other choice admits all eight.
The design cites none of this. Its conclusion 2 ("multiply only when they count unrelated things ... absent from the ordinary ones here") is contradicted by the record: §6.3 calls the 2^k factor the language's own for independent row filters. The frozen stop rule cannot see it: its layered family is library.md VALUE filters, and it stops only on "an ordinary value-filter stack of 3".
Also a stretch: "D206 gives checker products one budget" and "the ruled shape". D206's words are "The default lookaround DFA is bounded by ..."; no ruling covers `&`.
Fix: put the §6.4 table in the question, drop or reverse the leaning, correct conclusion 2, add the JSONL rows (k = 2..8) to the census with their own stop line.

### RULING-2  `first-writer` is put to the owner without his latest words on it, and leans on the older, weaker record
CONFIRMED.  Severity: design.  Effort: S.  Blast radius: one owner question and the order of U7e.
Where: span_row.md "First writer" ("Two records pull the other way: D196 add. 2 says surface syntax is 'possibly never' ...").
Evidence: from_main.md M-21, owner 2026-12-15: "We have discussed and I do want to include new syntax TBD but probably optional & type." It is later than D196 add. 2 (2026-11-12) and later than [REGEX-BOOL-OPS]'s "none until the owner raises it" (2026-12-01): he has raised it. M-21 is headed LEAN, not a ruling, so the question is not closed, but WHETHER there will be an opt-in `&` is largely answered; what is open is WHEN and the spelling. grep "M-21" or "do want to include" in span_row.md: 0 hits. D196 item 2 (RULED precedence: concatenation, then `&`, then `|`) also binds any pattern-syntax writer and is not mentioned.
Fix: quote M-21; ask only "syntax right after U7d, or test-only until later?"; list D196 item 2 as fixed input to U7e.

### RULING-3  U7a-U7d deliver none of what the ruling that justifies them asks for
CONFIRMED.  Severity: design.  Effort: S-M.  Blast radius: Goals, first-writer leaning, unit order.
Where: span_row.md "Goals", "First writer", "Finding for the unit's trigger".
Evidence: D212 add. 1 item 3 in full: "lets proceed to intersection and perhaps conditions before we continue more optimizations SO THAT WE CAN BUILD SOME REPRESENTATIVE PATTERNS" (capitals mine). The design quotes only "proceed to intersection" as its licence against D77. Under its leaning the first unit after which anyone can write or bench a representative pattern is U7e, whose content is undecided; the design says so itself ("U7 lands and nobody can use it"). Its four ranked goals never name representative patterns, so no unit's gate can fail on their absence, and the optimization hold (D212 add. 1) stays on meanwhile.
Fix: add the goal, with a measure (for example: the census programs compile and run on the bench). Either order U7e directly behind U7d as part of the same go, or make the test-only entry accept program TEXT through build/pcrec-harness, so representative patterns can be compiled and measured before any public syntax.

### RULING-4  `$` and `\Z` before a final newline: the resolver decides "never" where the ruled sentence says they hold, and checkers.md says a third thing
CONFIRMED (documents and libpcre2).  Severity: answer.  Effort: S.  Blast radius: every operand or host with `$`/`\Z` followed by an optional or literal newline; U7b's resolver table, baked in before the writer whose spec is said to decide it.
Where: span_row.md "Anchors in an operand or a host" ("no path: it can never hold"; "reads `$` as the exact end, as core.md states").
Evidence: ruled 2026-11-17 (COND-FAMILY.md:2574, ADDENDUM: "yes to that interpretation"): ONE sentence, "the filter is matched against the stretch as if the stretch were the whole text", and `\A \z \Z` "take the same interpretation". core/filters/and leads with that sentence; its bullet says the anchors "mean the stretch's ends", not "the exact end". libpcre2 on the stretch `a\n` as whole subject, anchored at both ends (`python3 -B R/ruling/dollar.py`): `a$\n` -> (0,2); `a\Z\n` -> (0,2); `a\z\n` -> no match. The design's resolver calls all three "no path", i.e. never. checkers.md §1.3 gives `\Z` the body `\n?` and `$` an empty body: a third reading, listed as superseded only by the word "anchors".
So `/(?s).+/ & /a$\n/` on `a\n` holds under the ruled sentence and fails under the design. The model cannot see it (no newline; its definition arm also uses the exact end), and U7c's promised newline subjects against a libpcre2 callout will go red or be adjusted to fit.
Fix: treat `$`/`\Z` as resolvable only when nothing after them can match a newline, else refuse in the first build (conservative-first); or ask the owner whether "the stretch's ends" means the exact end. Do not leave it to U7e: U7b fixes the answer.

### RULING-5  The refusal of every lookaround and `\b` in an operand is broader than the ruling it is attributed to, and `filter-reads-outside` omits the ruling that already answers its choice
CONFIRMED.  Severity: design/doc.  Effort: S.  Blast radius: one owner question, one refusal message.
Where: span_row.md "Lookarounds and `\b` inside an operand" and question filter-reads-outside.
Evidence: (a) operand-context (2026-11-17) refuses "any piece that MIGHT look outside"; the recorded reading: "pieces that stay inside the operand are fine" (also core/patterns/lookaround, and checkers.md §7.2's by-reach query). For a piece that stays inside, choices (a) and (b) of the question agree, so "what they should see is the owner's open question" is not the reason such a piece is refused; the reason is that nested bodies are unbuilt. (b) The question offers "the stretch is its whole world" as an open choice without citing core/principles/operand-world, RULED 2026-11-17 in the owner's words: "There is no outside subject (unless we allow context, etc). That's its whole world." Choice (a) would reverse that. The 2026-12-05 remark is recorded as "a DISCUSSION, no ruling". (c) It is labelled "carried, no answer needed for U7", but his remark set the time as "when we get to implementing intersection", which is now.
Fix: give two refusal reasons (might read outside: ruled; stays inside: under construction); cite operand-world and say choice (a) amends it.

### RULING-6  Lookarounds in the HOST are neither refused, designed nor modelled, and core.md writes one
CONFIRMED as an omission; the answer effect is SUSPECTED (nothing is built).  Severity: design.  Effort: S.  Blast radius: any `&` whose left side has `\b` or a lookaround.
Where: span_row.md "The rows", "What is not needed", "Lookarounds and `\b` inside an operand"; "What the model does not show".
Evidence: operand-context limits only the FILTER side; core.md:2560 has `/x(?!ab)../ & /x.*/`, a lookahead in the host. spanmodel.py's node kinds are c, e, cat, alt, rep, ^, $, and: no lookaround, so 0 of its cases mix a span member with an upcoming obligation. That gap is not in the design's declared list. checkers.md §3.4's SPAN TEST row says a non-span obligation pending at TEST "cannot occur"; for a host lookahead at the end of the stretch (`/a(?=b)/ & /a/` on `ab`) it does, and must be KEPT.
Fix: state admit or refuse. If admitted: a "TEST, other obligations pending: keep them" row, a mixed family in the model, a D27 case. If refused: add it to the refusal list and count core.md's line.

### RULING-7  The census rule contradicts itself on when it stops, and one reading breaks D191 add. 2
CONFIRMED.  Severity: design.  Effort: S.  Blast radius: U7a.
Where: span_row.md "The fail-fast census (before the go ...)" against "Stop rule ... stop and reassess before U7b".
Evidence: D191 item 6 (add. 2) RECORD: "Order per unit: the fail-fast census (addendum 1), then the remodel commits, then the feature; a unit stopped at its census lands none." "Before U7b" lets U7a's five refactors land first. The refactor list itself is supplied as that addendum asks.
Fix: "stop and reassess before U7a; none of U7a-U7e lands".

### RULING-8  "Stays inside checkers_arch.md's site map (S1-S3, S9, S12, S19-S21), with one addition" is wrong in both directions
CONFIRMED.  Severity: doc.  Effort: S.  Blast radius: the build brief's file list.
Where: span_row.md "Architecture note".
Evidence: the "addition" is already in the map: S20 lists atomic.c (10 arms). Sites the design itself changes are missing from its list: S6 (the lowering table gains a `span` row), S7 (the engine verdict and its refusals), S8 (nfa.c lowers `A_BOOL`), S14 (the ERASE build "marked erased"), S32 (`pcrec_ast_visit` for a node with a list payload). S23 says a product row gets a deny; the design gives none. That is right under D195 (no slower-but-correct alternative exists) but it departs from checkers.md §2.1's `span` row, "its own".
Dependencies: no unit is skipped. The note's row "written `&`" needs only the node and the mechanism; U4-U6 are not prerequisites.
Fix: list S1-S3, S6-S9, S12, S14, S19-S21, S32; "no addition; S23 departs (D195)".

### RULING-9  The new node kind triggers register row 5, and the design rides none of it
CONFIRMED.  Severity: maintenance.  Effort: S per pass.  Blast radius: the passes U7b touches.
Where: span_row.md "Answer-identical refactors", U7b.
Evidence: architecture.md goal 4 (remodels ride along) and register row 5, whose trigger is "[COND-FAMILY]'s new kind" / "per pass, when the pass is next touched". checkers.md's U7 row names "register row 5's per-pass rows", rows 4 and 23. grep -i register in span_row.md: 0 hits. U7b visits all 85 `case A_LOOK` lines, the cheapest moment to convert restated kind lists.
Fix: one line per register row 4, 5, 23: taken (in U7a or U7b) or declined with the reason.

### RULING-10  checkers.md contradicts itself after the edit, and the PEEK rows lose their owner
CONFIRMED.  Severity: doc, with a planning consequence.  Effort: S.  Blast radius: U7, U9, 7.5's unit.
Where: checkers_md.diff; checkers.md §1.3, §2.1, §3.4, §7.5, the U7 row.
Evidence:
- The U7 row still requires a plant "the PEEK member's drop at its SPAN TEST" and says "a host `^` PEEKs the innermost span's member". span_row.md builds no PEEK member, so that plant has nothing to break.
- PEEK is now "not scheduled", its only trigger "anchors on some paths". §7.5's label-test unit and the RULED set-1 `0` need PEEK rows and list U7 as the supplier ("the PEEK needs the SPAN pair"). After the split no unit owns them.
- The U7 row still says it starts with "its first writer"; U7a-U7d start without one.
- §2.1's `span` row says deny "its own"; the superseding list (payload, anchors, size, discharge rule) does not cover deny, the S19 arms (union and intersection now, host only in the design) or §3.4's TEST row.
- U9 depends on U7 and uses `eval_at` and the closure field on BOTH kinds; the design drops both fields "until their clients", so U9 must add them. Neither row says so.
Fix: strike the PEEK plant; name a PEEK unit that §7.5 depends on; extend the superseding list; add one line to U9.

### RULING-11  U7d changes a public listing and its spec page; the design says no spec change before U7e
CONFIRMED from source.  Severity: doc.  Effort: S.  Blast radius: `--list-axes` readers.
Where: span_row.md "First writer" ("no public surface, no spec change"), U7d.
Evidence: src/dump/axes_dump.c:942 walks `pcrec_look_rows` live; `build/pcrec --list-axes` prints its three `ctx-node` rows today, and tuning.md §2.32¶1 states "a first-match table of three rows" and prints them. A `span` row in that table appears in the listing at U7d (D80: same change). registry_check.c:2172 also requires `lookaround` to stay LAST.
U7e's hunk is named only as "its spec hunk". By grep it needs at least: pattern_language.md (syntax, precedence, what `$` means); limits.md §3.3.4a, whose "crossing it never refuses a compile by itself" becomes false, and §8.4; match_api.md §8.2¶7f and §6.3.3; cli.md §1.13 and §1.15; registry.md; tuning.md §2.32; pcre2_compliance.md; lib/pcrec.h's field comment. The option name `--max-lookaround-dfa-cells` in a refusal of a program with no lookaround also misleads (D174: names describe what the caller sees).
Fix: give U7d the tuning.md §2.32 hunk (or hide the row until U7e and say how); list U7e's pages.

### RULING-12  Core forms with a complement first, only complements, or an `&` inside an operand have no stated handling
CONFIRMED as an omission.  Severity: design.  Effort: S.  Blast radius: `A_BOOL`'s contract with any writer.
Where: span_row.md "Tree", "Complement", "Engines and refusals".
Evidence: core/filters/complement: "`~B & A` = `A & ~B`". core/filters/kinds: complements may be combined and bound (`neither := ~/7\d*/ & ~/8\d*/`, printed line `/\d+/ & neither`); a chain with no positive pattern is a compile error. core/conditions/two-valued prints `P & ~(P & (h: <5))`, an `&` under `~`. The design defines the host as "the left operand" and never says who reorders, who refuses a chain of complements only, or whether a checker body may hold an `A_BOOL`. A conjunction under `~` cannot be flattened into its (polarity, body) list. The model does handle one: try.py on `a+ & ~${a+ & aa}` for `aa`, `aaa`, all three arms agree; the committed families contain no such program.
Fix: say the writer normalizes and refuses; state admit-or-refuse for a nested `A_BOOL` in an operand; add the family if admitted.

### RULING-13  "`$x ~ B` ... is the same question" omits that a predicate's regex test is ruled a SEARCH
CONFIRMED.  Severity: doc.  Effort: S.  Blast radius: the [POSTFACT] reuse claim.
Where: span_row.md "What the neighbours reuse".
Evidence: D193 add. 3 (its meaning kept by add. 4 "whatever it ends up spelled"): `a =~ /Y/` matches Y anywhere in the label, and maps to `any Y any` on the product; `a & Y` is Y. The checker DFA "built from B" is therefore the wrong one for that test unless B is wrapped. D193 add. 2 gives `(*scan_substring:...)` a third mapping (`Y any`).
Fix: "reuses the checker builder on `any B any`", with the D193 add. 3 map cited.

### RULING-14  Goals: ranked, but only partly checkable and without who benefits
CONFIRMED.  Severity: doc.  Effort: S.  Blast radius: none beyond the section.
Where: span_row.md "Goals".
Evidence: docs/design/CLAUDE.md asks for "who benefits and a measurable form (comparison + margin)". Goal 4 (a clean no) has no measure; goals 2-4 name no beneficiary except by implication; goal 1's measure is "the enumerated families", which contain no newline, UTF-8, nested operand or host lookaround (RULING-4, -6, -12). The order 1 > 2 > 3 is served by the units; D212's purpose is missing (RULING-3).
Fix: goal 4: "one refusal test per reason, each naming the piece and a way out that compiles"; add who; widen goal 1's families.

### RULING-15  Two record citations are looser than they read
CONFIRMED.  Severity: doc.  Effort: S.  Blast radius: wording only.
Where: span_row.md "Semantics", "Size".
Evidence: (a) "D196 item 1 (Frank 2026-11-12): '**Asymmetric.** ...'" is word for word the RECORD's text, not his; his words are "I was thinking it was option 1. RX is a practical tool more than academic and I think the filter understanding makes intuitive sense". The quote also stops before the record's next sentence ("Order of operands is meaningful and documented; the span SET is commutative"). (b) "The owner's worry (2026-12-05) about many intersections stacked together" has no citation (it is plan row [LOOK-MERGE]) and drops half: "the result of many intersections AND LOOKAROUND MERGES". No census or count mixes the two, though that is the case he named.
Fix: "the record of D196 item 1"; quote the 2026-12-05 remark with its source; add a mixed `&` + lookaround stack to the census.

## PROBED-AND-HELD

Quotes checked word for word against their records (6):
- D196 item 1 (decisions.md:10274), join-order "left side decides" (COND-FAMILY.md:2602), D196 add. 2 "possibly never" (10288), D212 add. 1 "proceed to intersection" (10483), checkers_arch.md:296 "a written `~` over the exact span has no bound": exact, apart from RULING-3's and RULING-15's cuts. core/filters/and's rule sentence is paraphrased faithfully.

Rulings, one verdict each:
- D196 item 1 and join-order: agree. The match-order rule is ruled; "no open question" is right.
- D196 add. 1: agree (it says the family's spelling is decided together). D196 item 2: omitted (RULING-2). D196 add. 2: its first two clients need no syntax and the design adds neither; checkers.md §1.1 records that departure already.
- D206: stretched to `&` (RULING-1). Raise-only (addendum 1): agrees.
- D212 add. 1: licence quoted without its purpose (RULING-3).
- D191 add. 1: a census with a rule frozen before data: agrees. Add. 2: list given, order wrong (RULING-7).
- D77: the design flags the conflict itself and hands it to the manager: held.
- D193 add. 6 (main orders and integrates): agrees. Add. 2-3: omitted (RULING-13).
- D195: no deny flag for `&`: agrees.
- D207: "no abi event from the mechanism": agrees; no new stamp value is proposed.
- D208 add. 2-3 (captures on the DFA by default): not crossed today. `(a)b` still compiles to `RX_ENGINE "vm"` in the tree, so "captures need the VM" holds now; the design should say the refusal lifts with [ENG-TDFA].

Clients:
- Operand judged as the whole text, both polarities, chains, left decides: same in core.md, building_blocks.md (`checker-product`: "`~` by inverted accept") and the design. Differences: RULING-4, -5, -6, -12.
- Refusing an over-size written `&` is the ruled direction, not a silent decision: 2026-12-01 size-policy, "past it, a compile error", and block `state-cap-behaviour`, on which `checker-product` depends. The design should cite it. Only the NUMBER is open.
- All core.md printed lines the design repeats (`/\d+/ & /^\d$/`, `/\d+/ & ~/7\d*/`) agree with core.md:2120 and :2154.
- `h: S`: consistent with checkers.md §7.5 (a verdict read later is that unit's); its PEEK owner is RULING-10.
- No unit the architecture note says lands first is skipped.

Counts re-run: 85 `case A_LOOK` lines in 29 files; `a.{16}` -> "dfa overflowed: >32000 states". Both as stated.

Family and general form: `A & B` is the exact-span member of checkers_arch.md's named general form (a truth function over declared checker rows, each a (start, read) pair), and the design keeps it one mechanism. The list of (polarity, body) is narrower than that form (conjunction only), and says so with D77 as the reason. Unlocks the design should name with triggers, since only some are there: [LOOK-MERGE]'s fold (named, no trigger), `(*scan_substring:...)` adjacent to its group (D193 add. 1-2; trigger: a use appears), the equivalence tool (trigger: the first rewrite needing a proof; needs no node).

Minimum witness length reached: 2 characters (`a\n`, RULING-4). No plants or mutations were run (READY's lens). pcrec compiles used: about 10.
Not checked: the predicate manager's M-22 answer (not in the tree); core.md's `(?i)`-over-`&` programs beyond noting that U8/U9 own them.

## End

CRITIC COMPLETE
