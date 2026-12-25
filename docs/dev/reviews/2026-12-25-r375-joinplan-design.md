# Review r375: lane/joinplan 53df42275, the join on data in six phases (design round)

RULINGS (main, 2026-12-25): F1 to F9 and F11 FIX-NOW, F10 rejected as a bug, all as proposed. The phases become: 1 with 5 inside it; 3 with one answer per KIND of refusal; 4 only when a tie is to be cut; 6. Phase 2's rest rides captures unit U4d-iii. The option list (F5) and the form of a machine (F6, D235) are settled in the plan before any build question. Revision 2, a short re-check, then the owner.

**VERDICT: the page may go to the owner AFTER THE EDITS in F8.** The direction holds and the figures repeat. Three things he would read are not so: the algorithm recommended is not the one that scored "2 of 489"; phase 3 as written would have prevented neither bug it claims; most of phase 2 is
already built or designed. Phase 1 may be asked for, with the detail of F4. RUN unless marked "by reading".

## Findings, ranked
**F1 (HIGH, FIX-NOW). "Slot by slot loses on 2" is not a result about the recommended algorithm.** `steps.py` `greedy()` picks each row by the MEASURED cost of the finished path that holds it: it reads the cost of all 3,630 paths. Section 3.6 recommends "take the first row left", which is
today's order: the line that loses on 33. "It would need a price for every pair of rows" counts against whole paths a cost that the measured slot by slot has too. Re-computed on their file:

| rule | over 10 % behind the best whole path, of 489 |
|---|---|
| slot by slot, finished costs known | 2 |
| today's order (3.6) | 33 |
| slot by slot, one average price per row learned from the OTHER patterns (my crude model) | 79; worse than today on 58, better on 14 |

So: the SHAPE of the choice costs little; the PRICES decide, and simple prices are worse than today's order. Say that. 3.6 stays right for a refactor that moves nothing.

**F2 (HIGH, FIX-NOW). Phase 3 would not have prevented K177 or K179.** The cell holds "the row of the retry list that drops it, or never". In both bugs the DFA HAD a way back (`sel1-collapse`, `sel1-drop`) for one kind of refusal, and the other kind did not reach it: K177 the emitted size, K179 the
NFA limit, which carried no label. The cell would have been filled. K179 is K207's cause, which the plan itself puts under "its own rule". Cure: one cell per KIND of refusal, and every refusal carries its kind. Then K177 is prevented; K179 and K207 need the second half.

**F3 (HIGH, FIX-NOW). Phase 2 is mostly there.** U4d-ii is built (b97c4c75a, in the landing stack), so "just before U4d-ii, or inside it" is past. On main: the value none / dead / fixed / moving with a "not asked" zero (`caps_verdict`), and U4c's `group_fill_rows[]`, which reads it and stops on
a moving group. In lane/capu4d2: the memo keys and the search's cells follow the search. In U4d-iii's design: the search's own engine, and the wrong-asker test (`fixcap_design.md` 4.7: one call flipped at a time, 11 of 15 readers with a witness, 4 shown to have none). Left over: lines 1,
31, 33 and `tdfa_arch.md` row 27's readers. PROPOSED: no phase of its own; that rest rides U4d-iii or the design of the DFA with moving groups.

**F4 (HIGH, FIX-NOW in the plan; binds the builder). Phase 1: K262's branch has done more than half, and four readers have no witness.** On the branch: fact B with one owner (`scan_proves_needed`, three readers), fact A (`pcrec_cand_lang_exact`), the bug, sabotage rows. Not there: the
listing, C as a named question, K249's question in the same place, a test per reader. I planted a wrong answer in one reader at a time (47f5f30aa; 2,349 corpus patterns the VM finishes, and the 13 of K262's test):

| reader | asks | planted | corpus moves | K262's test moves |
|---|---|---|---|---|
| one-attempt | B | yes / A | 47 / 42 | 7 / 2 |
| `dominated` | B | yes / A | 0 / 0 | 3 / **0** |
| test after the scan | B | yes / A | 0 / 0 | 10 / **0** |
| VM's window end; `cand_project` | A | B | 562; 562 | 2; 2 |
| first jump, the `\G` line | A | B | 2 | 0 |
| cover's condition C4 | A | B | **0** | **0** |
| end marks (compile.c:924) | count loosened | anything loosened | **0** | **0** |
| first jump | count loosened | anything loosened | 64 | 1 |
| test after the scan, its second line | count loosened | anything loosened | 0 | 7 |

Bold = the builder must find a witness or report that there is none. The reader list is off: the last row is a NEW reader K262 added, so "three ask it on purpose" is four; `dfamemo.c:347` and `lmwalk.c:216` ask about another machine (a checker's body, the walk's prefix), not this scan (by reading);
the stamp `RX_VM_PREFILTER_LANG` and the size warning also say "exact", and the plan does not say whether they change (the stamp is an abi step). K262's source moved after the plan (4debcc6e8): the counts are to be run again.

**F5 (HIGH, FIX-NOW). "An empty cell stops the build" is shown on a model, not on our table.** R5 says the cells hang on `cand_rows[]`. That table names its fields, and gcc fills what is left out with zero. I added a row with three fields to the real `emit_dfa.c`: `-Wall -Wextra -Werror`, rc 0.
The model beside a row table: a row added with no option line also compiles. And the plan never lists what the OPTIONS are: in phase 1 the thing that answers is a way of LOWERING the scan, which is no row of any table. Decide before the build: the list of options, and what ties each row to
one (a required macro argument for all 57 rows, or a start-up check).

**F6 (MEDIUM, FIX-NOW, a paragraph). The two DFAs to come, walked through** (by reading). *Fills moving groups:* states "moving" in the fill question; edits `select_engine.c` (the captures row), `group_fill_rows[]`, and lines 1, 2, 31, 33, 42. Today a forgotten fill is an internal error at compile
time; the build does not stop. *Steps by character (D235):* it is no new engine and no new finisher. It is a form of machine under the DFA, with a LOCATE row already (`char-step`), and its marks (`island`) are read in several files (nfa.c, dfa.c, dfamemo.c, kset.c, select_engine.c, compile.c, emit_dfa.c, by grep). The table of phases 1 and 2 has no line for it, so nothing stops if
it is forgotten. Fact B answers "not shown" for it (`pcrec_nfa_needs_run` returns no on an island machine): safe, and the test stays. D235 says its design is written on this seam, so the option list must have "form of the machine", or the plan says that it does not.

**F7 (MEDIUM, FIX-NOW). The end state is smaller than its name, and two phases can go.** After phase 6 five of the 15 data are cells. The rest keep typed positions, fields or accessors, and no pair of needs and gives is derived for what the pattern decides. That may be right (90 %), but he called
the join the gold standard, so tell him. Order: phase 5 is needed by phase 1 from the first day (fact B is not known until the search machine is built), and K262 met exactly this mistake today (it read a slot too early; 24 patterns aborted the traced compiler). Merge 5 into 1; 2 rides (F3). Left:
1+5, 3, 4, 6. Phase 3 is the only one a user can feel and waits for nothing, so it may go first. Phase 4 pays only when a tie is to be cut: give it that trigger.

**F8 (FIX-NOW). The owner's page, replacements.**
- "An option that leaves an answer out does not compile. I tried that with gcc, and it stops the build." -> "An option that leaves an answer out should not compile. I tried the form in a small test file and it works there; our real table does not do it yet."
- "I listed every possible search for each ... Half have at most six; the worst has 34." -> "I listed the different programs the compiler can write for each of 6,232 patterns, staying with the engine it picks today. Half have at most six, the worst 34. Counting only the search, half have at most three, the worst 21."
- "Compared with choosing one step at a time, the best whole path was over 10 % better on only 2 patterns." -> add: "That step-by-step choice knew what each finished program costs. The compiler does not know that today."
- "*Phases that narrow to one path:* this is what I recommend." -> add: "It keeps today's order, so nothing gets faster or slower. On 33 of the 489 patterns today's order is over 10 % behind the best; better prices would mend that, not this plan."
- "What I did not expect" -> add: "Another engine can be cheaper too. `(cat)` with the DFA asked for by name takes 0.55 to 0.75 of today's instructions where the text has matches. That is the switch your captures step 4 is about."
- Phase 2's row -> "the rest of 'who fills the groups'; most is already built with the captures work, so it goes with that and is no phase of its own".
- Phase 3, "it covers two fully" -> "as first written it would have stopped none of the four; with one answer for each kind of limit it stops one, and two more once every refusal says which limit it hit".
- "would have prevented 3, made 6 visible, and done nothing for 25" -> give the count again after F2 and F9.
- "Phase 1 makes sure the next reader finds both." -> "Phase 1 puts both questions side by side, so the next reader sees there are two."
- "none of our 6,232 patterns changed" -> "none of the 1,394 patterns it could touch changed".
- Add before the question: "At the end, five of the fifteen facts are answered in the new table. The others stay as they are, because they already work."

**F9 (MEDIUM, FIX-NOW). The bug count, ten entries judged again** (not blind: I had read the plan's verdicts first). Same: K186, K207, K244, K249 shown, K261 neither. Different: K177 and K179 shown at most (F2); K188 shown, not prevented (a fixed sentence asked nothing, and no table makes a sentence
ask); K180 neither (its own half is "asked of the wrong attempt"); K199 shown by phase 1, not "neither" (its entry: a comment "a DFA scan proves absence itself" is false there). On these ten: prevented 0, not 3.

**F10 (LOW, REJECTED as a bug). The lead `((?<=(?2)))(a(?=(?1)))`.** Default options: "no match" on `a`, as libpcre2 10.46. On `aa` pcrec gives up (-3) and libpcre2 ends in its own recursion error (-52); `inlookaround_self.rxt` says so. `-fno-start-set`, a public flag, gives up on `a` and `ba`:
known since the 2026-10-23 axes triage. No new number; correct "no condition says so" to cite it.

**F11 (LOW, FIX-NOW).** `probe.diff` alone does not give the paths: the compiler must be built with `PCREC_CAND_TRACE`. `paths.py` says only "trace build"; without it every pattern shows one path and no error. One line in section 9.

## What held
- **The sample is fair:** every 11th of the 5,400 patterns with two programs or more. utf8 16 % (population 15), a group 24 % (25), engines alike; 7 were cut at 24 paths. Match-free cells: 564 of 1,473; 78 patterns never match anything.
- 20 patterns run again, the two losers and four of the worst among them: 792 cells, 0 answers differ, instructions within 0.6 %. The two losers are not large: 1.79 and about 1.37 times. By single text the slot-by-slot rule loses on 2, 4 and 3.
- **Engine added as a first slot, with a 64 KB text without a match, a match only at the end, and 1,500 short calls** (69 patterns with a group, five ways to ask, at most 10 programs each): it loses on 1 or 2 of 69 in every regime; today on 11 to 22. 12 patterns like `(cat)`: 0. So the conclusion holds across engines, with F1's limit.
- The retry list fired on 51 patterns, at most five times; 17 rows; the table has 57. K262's 142 added lines in 26 minutes agree with git.

## Not verified
Time (instructions only); realistic texts; patterns without a group across engines; answers of the paths against libpcre2; the line estimates; the clash counts of phase 4 and the 6,300 flag runs; 24 of the 34 bug verdicts; section 3.4's build times; the split of captures step 4 as a path.


---

RE-CHECK of revision 2, RULINGS (main, 2026-12-25): finding 1 applied to the page; 2 to 5 are conditions on the builder in the plan's ORDER block (the form list waits for D235); 6 rewritten.

### Re-check of lane/joinplan bff552013 (join plan, revision 2), crit-joinplan2, 2026-12-25
**VERDICT: the question may go to the owner AFTER THE EDITS in finding 1.** Main's order is sound. No builder should start before findings 2 to 4 are in the plan. RUN unless marked "by reading".

### Findings, ranked
**1 (HIGH). The page asks for phase 1 with the numbers of all four phases, and calls a design a go.** Replacements:
- "prevented 1, made 7 visible, and done nothing for 26": right for the four phases (bugs.tsv). Phase 1 alone: 0 prevented, 3 visible (K199, K249, K262). Add: "Phase 1 alone, which is what I ask for now, would have prevented none and made 3 visible."
- "the character DFA you approved has its place" -> "the character DFA, whose design you approved, has its place". D235: "NO build go".
- "An option that leaves an answer out would not compile ... nine ways to forget an answer, and each one stops a plain `make`" -> "I tried that in a copy of our real start table of 57 rows. The build then asks two of the ten kinds of row for answers, 20 rows in all. I tried nine ways to forget one, and each stops a plain `make`. It does not notice a row's other fields left out, or a new question added in the old way."
- "from then on a new option that leaves an answer out does not build" -> "from then on a new way to search that does not say what it proves does not build".
- "a question asked too early stops the compile" stays only if finding 2 is mended in the plan.
- "Phase 1 makes sure the next reader finds both." -> r375's wording, not applied: "Phase 1 puts both questions side by side, so the next reader sees there are two."
- "two bugs of this kind were found this month" -> "three bugs of this kind were found this month (one makes a wrong give-up, two make a search slow)". K199's entry names the same mistake, and the plan counts it under phase 1.
- "keep only the repaired bugs" -> "keep only the repairs". K249 is OPEN, narrowed, on main and on K262's branch; K199 is OPEN.
- "for the other two the wrong answer cannot show today" -> "for one of the other two that wrong answer cannot show; for the last I found no pattern, because another condition hides it".
- "no other choice compiles them" -> "none of the nine other settings I tried compiles them".
- Not plain: "ties every row of the start table to its answers" -> "makes every way to search state what it proves".

**2 (HIGH, plan 2.1). The facts record already has a step for the machine, and it does the opposite of what is promised.** The plan says the steps "end before the machines are built, so one is added". `PF_E3_MACHINE` exists (facts.h:538), sealed at compile.c:4242 when the search NFA is final. A fact of that step asked after lowering and before the seal is NOT an error: `pf_route_unsealed` (facts.c:166) caches the empty value and says "absent", because the attempt scan never seals it. So facts A and B, put there, would answer a quiet "no" when asked too early, and always on the attempt scan. The plan must say: a new step, sealed on BOTH branches and where there is no scan, outside that rule; or why the present step is enough.

**3 (HIGH, plan, by reading). A and B are not facts of the kind the record holds.** facts.h: each derivation is "a pure function of the tree sealed at its epoch and `cx->opt`". Both ask who finishes (`cand_finish_of`) and whether a scan exists; B also reads two other facts. That is a choice's result. Either the record's rule is widened, with its check (`run_facts_checks.sh`) and the `--emit-facts` force loop, or only the machine's half (`pcrec_nfa_needs_run`) becomes a fact and the rest stays one accessor in emit_dfa.c. The second is smaller. The spec of the facts listing moves with either; the plan names only `--emit-ir`.

**4 (MEDIUM). "Nine ways" holds; these were not tried** (tied file, plain flags; clang builds it too, with the same 113 warnings as the untied file):
| planted | build |
|---|---|
| new row with the macro and nothing else: no `.routes`, `.hands`, `.needs` | **compiles, 0 warnings** |
| new question added as a plain field of the row (K249's own history) | **compiles, 0 warnings** |
| new form of machine with its answer, `form_of()` not taught it | **compiles, 0 warnings; its machines get the byte form's proof, the unsafe side** |
| `SAYS_WINDOW()` on a row meant for FINISH | compiles (the plan says so) |
| one bare row, and another that says its macro twice | compiles, 2 warnings (contrived) |
| last answer blank; `SAYS_NEXT()` | stops; stops |
The first is caught by the table's self-check (by reading), which only the trace build runs. Cure for the third: the form is stored in the machine and has no default.

**5 (MEDIUM). Can a builder start? Not yet.** Missing besides 2 and 3: the order of the steps inside the phase; whether the 48 `island` lines in 8 files are inside "260 / 170" (the tie alone used 132 / 103); where the forced-answer test build lives; whether the listing change is an abi event (section 8 leaves it open). `cand_rows[]`'s file is also changed by unmerged lanes capu4d2, backfloor, landstack10 and k262, so "lands alone" needs a named slot.
Can be left out: the forms list and the 48 lines, until D235's design is accepted (D77, main's own reason for moving phase 3; the page's third promise goes with it); the macro on the 37 rows that are asked nothing buys only the row count. Cannot be left out: the listing, since "visible" for all three bugs IS the listing.

**6 (LOW). The plan still argues against main's ORDER block:** "Phase 3 goes first" (answer 2), "Which goes first: 3", the phase table, and the report's "3, 1, 4, 6". Rewrite them; a builder reads the body.

### r375's findings
Closed: F1, F2, F3, F4, F6, F7, F9. F5: closed for the start table, but its form list has the hole of finding 4. F8: applied but for the sentence in finding 1. F11 closed.

### Main's order: sound
Phase 1 first is right for the open class (K249, K262, K199). Phase 3 with the character DFA is right: `fit_sel1_eligible` refuses a way back to every `island_route` (compile.c:1702), so its first large pattern would be refused. Condition: phase 3 lands before or with that DFA's build, never after; D235 has no build go, so phase 3 has no date, and the page should not suggest one.

### Held, and not checked
Held: 34 = 1 + 7 + 26; four missing retries this month (K177, K179, K207, K244); 7 of 6,760 and 2 of 143 (holes.out; both refusals run again; the unroll factor each error names compiles it); five of twelve plants unnoticed (readers.out); the price table agrees with prices.out. NOT run again: the sweeps, the instruction counts, the 6,232 same artifacts, the 48 lines, 24 bug verdicts, all line estimates.
