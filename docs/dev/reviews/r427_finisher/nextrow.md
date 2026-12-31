# Critic nextrow, round finisher-design

## Findings

### NEXTROW-1 T3's row alone does not work: `pcrec_mark_finish_attach` still asks for ONE NAMED row, so S14 is a hand test to edit; the claim "hand tests to edit for it: 0 (today S12, S13, S14, S24)" is false for S14
CONFIRMED | maintenance | section 1 G3; section 5 "T3's row (named, not designed): a row beside `split` with `back = strike`. No new test in the driver, no new retry row."; section 6 "`pcrec_mark_finish_attach`: asks 'does `group-step` stand?'"
Done: tree patched on the trial with only a new row (`rowonly.diff`: S, hosts has the DFA, G moving, switch on, prefilter exact, no `pattern_declines[]` row; DFA; strike).
Command: `bash run.sh <tree>/build/pcrec pats.txt` (rowonly.out). Observed on `(a+)b(c+)d`, `(\w+)=(\w+);`, `(\d+)-(\d+)` and 9 more of 18: rc 1, "internal error: group 1 moves and the artifact has no walk to find it". Expected by the text: the row serves them or strikes itself.
Cause: `by[0]->when == fin_group_step` (trial select_engine.c `pcrec_finisher_is_group_step`). It names a row, and asks match-here only; T3's row answers the SEARCH only (tag_design.md section 3 withdraws match-here). It is also a method tie of the kind D234 addendum 1 (3) rules against: the attach needs "a DFA finisher stands and G is moving", which is data.
And it fails hard: an internal error is label BROKEN, which `decline-split` does not take (`.on = FIT_L_ALL & ~FIT_L_BROKEN`), so a forgotten edit refuses patterns that compile today instead of falling back.
Effort: S. Fix: state it on the table: "does an entry's standing row finish by the DFA while G is moving" (or a row column `fills = walk`), asked over both entries; then a new row needs no edit.

### NEXTROW-2 The size term drops a split by asking the ENGINES, not the row's `back`: a DFA-search row whose `back` is not `strike` spins to an internal error
CONFIRMED by a plant | design, answer to "one place decides" | section 6, reader table: "`size_term_applies`' split test (compile.c:4801): calls the new `split_drop`; its condition stays"; section 2: "`decline-split` asks 'does a standing row say `strike`?' instead of 'is it a split?'"
The same question ("may this search's finisher be dropped?") keeps two answers: `decline-split` reads `back`, compile.c:4801 reads `pcrec_fit_split`. `split_drop` then strikes nothing where `back` differs, and `continue`s.
Input: T3's row with `back` = refuse (one word), `(\w+)=((?:ab?|c+d){2,60});` default. Observed: 80 `fb-split-term` lines, then "internal error: compile attempts exhausted (80)"; 5 of 5 patterns of p5.txt (plant_refuse.out). With `strike` all 5 fall back correctly. Not reachable with today's ten rows.
Fix, S: compile.c:4801 asks the same function as `decline-split` ("does the search's row say strike?"); `split_drop` refuses to run with nothing to strike. Register row 62 ("the split's test in the driver" deleted) is only then true.

### NEXTROW-3 `back` has three values and one reader: `ladder` and `refuse` are prose in a column, unread and unchecked
CONFIRMED (grep: `BACK_`/`->back` in the trial: ten cells, one read, `== BACK_STRIKE`; the text names no other reader: section 5 "`fit_rungs[]` reads `back` for `decline-split`; otherwise unchanged") | maintenance | section 2, the `back` table
A wrong `ladder` or `refuse` cell changes nothing and no gate sees it: the sweep compares artifacts. The cells also do not say what happens: `no-groups` says `ladder`, but with `--engine=dfa`, an `&` or a character-stepped set it is refused (stated only in prose); `group-step` says `refuse`, "nobody acts", while ways_back.txt has a `decline-product` retry from it, and in a part it is a decline. The withdrawal itself lives in `fit_sel1_eligible` and the `decline-*` rows.
Fix, S: either hold the column to the trace (a check that reads each attempt's row and the ladder row taken, as ways_back.txt did by hand), or make it the one bit that is read and leave the rest a comment.

### NEXTROW-4 "Can a VM run it?" is still answered by hand in three places beside the new `hosts`
CONFIRMED by reading | maintenance, a wrong refusal later | section 2 "Hosts = the engines that can run the pattern if its groups are no reason"; section 5 "`pattern_declines[]` ... asked by row 7 instead of a second copy"; section 6 lists the ladder's readers as "none"
`fit_sel1_eligible` (compile.c:1800) asks `!island_route && !span`; its comment says why: "the VM cannot read its set", "whose filters the VM does not carry". `pd_program` and `pd_island` (mark_finish.c:44, 46) name the same two routes. All three are "hosts lacks the VM", which the design now stores. Today they agree, since `island` and `span` are the only rows that exclude the VM.
They stop agreeing the day a character-stepped DFA takes a pattern the VM can also run ([CHAR-DFA]); choice_ways_back.md section 3 already says so of the ladder ("wrong the day D235's DFA takes a pattern that the backtracking engine can also run"): the DFA would then have no way back though row 10 could answer. It is a tie on the method where the data exists (D234 addendum 1 (3)).
Fix, S, no-mover: the ladder reads `hosts` for the VM. For the group step, split "no VM" from "its walk cannot step characters or `&`", which is a reason of its own.

### NEXTROW-5 "`decline-split` retries once a compile, and two rows that can be struck need two" is false for T3
CONFIRMED | doc (matters for T3) | section 5
`split` needs G fixed, T3's row needs G moving; a pattern has one verdict, so at most one of them can stand in a compile. Tried: 1,000 corpus patterns plus 27 of my own: 82 ship on the new row, 8 are struck and give the trial's bytes; none struck twice. No second retry and no wider attempt bound is needed. It would be needed only for two strikable rows that serve the SAME G.
Fix, S: say that, so T3 does not add a retry it cannot use.

### NEXTROW-6 T3's row is named without its entry, and the group step is asked of match-here everywhere
CONFIRMED against tag_design.md | design (matters for T3) | section 5 "'moving groups by default' is a row beside `split`"
tag_design.md section 3 withdraws match-here from the default, so the row is S only: the DFA ends the search, the walk fills the groups, the VM keeps match-here. The design's tests of the group step (the attach; row 4's "`group-step` stands") are per artifact, not per entry. That is NEXTROW-1's cause. tag_design.md section 5 also states T3 as the split's rule WIDENED ("FIXED or MOVING, each with its own default"), and my row repeats four of `split`'s five conditions.
Fix, S: write the row out (entry S, its when, strike), and say whether it is a second row or `split` with G fixed or moving; if a second, the four shared conditions are one function.

### NEXTROW-7 The column `built` knows one late moment; the next late facts come later
SUSPECTED, thought through and not built (a design of [ENG-DIRECT] would confirm it) | design, later rows | section 2 `built`; section 3, third moment
[ENG-DIRECT] is a DFA for VM artifacts with one frame. Whether a program pushes is known only inside the VM writer (`v->has_push`, emit_vm.c:12764), after the settle (where NEVER-MATCH stands, compile.c:4669). So its row can be neither a selection row nor a `built` one: it needs a third moment and a retry that turns a row ON, the opposite of a strike. If the frame count became a planner fact it would be an ordinary selection row.
[CAPS-KNOWN]'s "part DFA, part VM" fits no value of `finishes` (one ENGM_* bit): the finisher is still one of the two, and what is split is WHO FILLS THE GROUPS. The accepted note says that question gets a table "the day two fillers can serve one cell"; the design does not repeat it, so a reader would look for the row here.
Fix, S: two sentences in section 5 naming what this table does not take and where it goes.

### NEXTROW-8 The goals measure less than the owner asked, and G3 has no check
CONFIRMED by reading and by NEXTROW-1, 2 | design | section 1; section 8 "With C"
G2 counts functions that WRITE the two fields. One function can hold any number of hand tests, and NEXTROW-2's decision outside the table passes it. G3 ("hand tests to edit: 0") is the owner's measure (D248), yet nothing in section 8 measures it, and it is false for S14.
Fix, S: measure G3 by doing it once at unit C: a scratch row S/strike for moving groups; count the edits outside the row and the new module. rowonly.diff and t3row.diff are that experiment (two edits: `_is_group_step`, and one line of emit_vm.c, which is T3's own writing).

### NEXTROW-9 An obligation that names unit R is not mentioned
CONFIRMED that the text is silent; the content not checked (I did not open r420, which my denylist may cover) | doc | section 5, row `choice_ways_back.md (no go)`
choice_ways_back.md (at af1d06e55, its r420 corrections): "THE TABLE COMES BACK with the first option whose late refusal has another form to go to and no row for it: the character DFA, or unit R if it is built first. Its design then takes r420's F4 to F9 and F11." The design says only "things that finish belong here, parts belong there". Main should say whether unit R triggers it (R adds no new late refusal, so I read it as T3 or [CHAR-DFA]).
Also silent: the first four items of the accepted note's "must decide" list (S1/S2 twice, S10, where size limits stand). They belong to the writer, not to R; one line should say so.

### NEXTROW-10 Standing questions: sibling, and the general form the design misses
Design remark, no defect by itself.
Sibling: yes, of the ways-back family (`fit_rungs[]`, phase 3 of the ties). `finisher_struck` and `dfa_disabled` are two spellings of "this finisher is withdrawn for the run"; section 3 gives a true reason for keeping the second (it supplies `RX_ENGINE_WHY`).
Unlocks, each with its trigger:
- a finisher's needs and what it gives as data (`fills` = none, addition, walk), so the attach, row 4 and the group writer read a value and no row name. Trigger: T3 (NEXTROW-1).
- the DFA's withdrawal as a strike of `no-groups` that carries its text. Trigger: [CHAR-DFA]'s design, or the second row whose `back` is `ladder`.
- `built` as a stated moment. Trigger: [ENG-DIRECT], or the frame count becoming a planner fact.

### Would these stop a build go?
Units A and B: no. Unit C: NEXTROW-1 and NEXTROW-2 should be fixed in the text first, since they are the owner's measure and cost a few lines. The others do not stop it. NEXTROW-5, 6 and 7 matter only for T3 or later rows.

## PROBED-AND-HELD

All with my tree = trial + t3row.diff (T3's row, `_is_group_step` widened, one emit_vm.c line); build and trace build rc 0 (build2.log, build2t.log). About 1,500 pcrec compiles and 45 gcc programs. The row reused `-fno-vm-free-search`; its own lever and the stamp were not built.
- **S12, S13, S24 need no edit, nor does the retry list or the driver.** Only S14 does (NEXTROW-1).
- **Selection declines:** `(a)\1(b+)` stays on `vm`; `x(a+)b(?<=ab)c` and `(\w+)a(\d{3})b` on `split` (step2.out).
- **Late declines, all by `decline-split`, all compile:** a lookaround `(a+)b(c+)(?=de)`; `\G(a+)b(c+)`; states `(a|b)*a(?:a|b){14}`, `(a*)(.*)x.{14}`; code over the limit `((a)|ab){0,2047}c`; the size term, 5 patterns of p5.txt.
- **Strike = the trial's bytes:** `python3 -I sweep.py 1000`: of 2,292 .rxt patterns with a group and a repeat, 1,000 asked: 910 never on the new row, 82 ship, 8 struck and the same rc and text as the trial, 0 refused.
- **Answers:** `python3 -I ans.py`: 45 artifacts of the new row against the trial's (the VM finds the groups), 60 random texts each, search from every start, all groups: 0 differ. Match-here and find-all not compared.
- **Other engines untouched:** `python3 -I ident.py`, 22 patterns: 0 differ with `--engine=dfa`, `--engine=vm`, `-fno-vm-free-search`. With `-fprefilter-collapse` 8 differ and with `--emit-ir` 1; I read these as the new row's expected movers (default engine) and did not open them.
- **Row 4 with the new row:** `(a+)x(b+)$c` goes `split-moving`, then `empty`; no walk is built.
- **A compound's part:** the two part definitions in compound.c (162, 165) name the DFA, so T3's row, which needs `auto`, was not met in one. `(?:^|,)(\w*)(;*)$` with `--engine=dfa` traces `group-step` in every compile; `(?:^|,)(\w+)(?=ab)` and `(?:^|,)((a)|ab){0,2047}c$` are refused there with the true reason. By default all three behave as whole patterns.
- **Rulings:** D124 (one table a question): held, with NEXTROW-2 and 4 as leftovers. D153: held, R goes before T3. D186: held, a restated choice with 0 movers claimed. D234 addenda 1 and 2: direction held (a late fact strikes a path); NEXTROW-1 and 4 are ties on a method. Addendum 3 grants no phase 3; the design builds none, but its `back` column is phase 3's shape. D248: held, no engine, stamp or selection row for code against table.
- **The note's "must decide" list:** S11/S12 answered (section 4); S13/S24 answered (sections 2, 3); S20 answered (section 5); S19 passed to T3, as the note allows ("before T3"); the other four, see NEXTROW-9.
- `Ctx.product.dfa` as a latch, and `by[]` beside `chosen`/`search`: one writer each in the text; no second answer found.
- Not run: emit_sweep (not granted), any suite, any timing.

## End

CRITIC COMPLETE
