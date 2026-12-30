# DFA states written as code: architecture note
STATUS: ACCEPTED 2026-12-29 (main; reviews r419 and its re-check). A note only: no build go, no schedule, no field layout.
FORM: full   (trigger: 26 site-map rows; mechanisms added: none new in kind)
TREE: T = de928573817dbb2a65f7b1007476bd369ea967c3
REQUIREMENTS (read at T): the owner's words below; D185, D234 and addenda, D243, D247, D13 (decisions.md); [ENG-DIRECT], [JUMP-TABLE], [CHAR-DFA], [CHOICE-TIES], [ENG-TDFA]; `dfa_engine/tag_design.md`, `choice_join_plan.md`, `stream/`
REGISTER READ: `docs/dev/guide/architecture.md` register @T, `docs/design/stream/roadmap.md` §1 @T
COMMANDS: C-1 to C-19 are printed by `bash docs/dev/lanes/statearch_evidence/commands.sh <root> <pcrec>`; the census is `sites.py`, its output `sites.txt`, beside it.

**The question.** Some DFA states are written as places in the code, and some states of a table machine are handled beside the table. Where, are they one thing, are they the VM, and where is the choice made?

**The answer in short.**

1. **It is one thing: an automaton written as code.** It is neither the VM nor a third architecture, but a way of writing the automaton family of the one stream (D185), beside "as a table".
2. **Two writers of it exist**, the group step's and the attempt scan's. The first becomes THE writer; the attempt scan moves to it when [JUMP-TABLE]'s timing lets its form change.
3. **Sharing the VM's label, jump, branch and `switch` is the aim.** The kinds are common, today's records are not: records that name no engine come first (a step of the stream).
4. **The loops beside a table are two questions**: does this state stay (one shared question), and does this run of states only count (the scan edge's own).
5. **"Who fills the groups" is not a choice.** It follows from who finishes the match and where the groups stand. The choice is WHO FINISHES, asked for each entry: six writes in two files today, one table after.
6. **"How is this machine written" has no real condition yet.** It is a stated value, and a table from [JUMP-TABLE]'s first condition on.

## Goals served

"One question, one primitive"; "Decisions are declared tables"; small units of focus. In priority order on conflict:

| goal | who benefits | measured by |
|---|---|---|
| a restated choice moves nothing | users | emitted bytes and refusal texts moved by unit R: 0 |
| no second home for states as code | whoever builds [CHAR-DFA] or [JUMP-TABLE] | writers of states as code outside the VM: 2 today, 1 after the attempt scan's move; a new machine adds none |
| the finisher is chosen in one place | the owner, the next lane | places that write it: 6 today (C-13), 1 table after |

Non-goals: a faster match; a change of D13; the VM's own program; choosing a limit. Traded against: nothing.

## Requirements read

The owner, 2026-12-29: "I'd rather unify it into vm than create a parallel third architecture that must be separately maintained although it sounds 95% identical. Also, are criteria for selecting between the three in a central table where the form is chosen or multiple separate decision tables?" And: would scan edges and other "off table add ons" benefit? His order: groups, ties, then this item.

**An older ruling of his says the opposite.** [ENG-DIRECT], 2026-08-18: "RULED A THIRD ENGINE TYPE", the roster "table-DFA (current) / DIRECT-DFA / VM", joining engine selection with its own `ENGM_*` member and stamp value. D185 (2026-11-01, "agree") makes engines derived stamps, and his words above decline a third architecture, but nothing retires the ruling. This note follows the later words. Only he retires the earlier one: question `third-engine`.

Vocabulary. **As a table**: the state is a number, the next one is read. **As code**: the state is a place in the program. **Finisher**: what decides a match's end for one entry, the DFA or the VM. **Entry**: search, match-here, or the retry after an empty match. **Verdict**: where the groups stand (`CAPV_*`: none, dead, fixed, moving, live). **Group step**: the second walk over a found match that fills moving groups (`<p>__groups`). **Attempt scan**: the search that tries one start at a time. **Scan edge / stay skip**: a loop beside a table. **Word tree**: the VM's machine for an alternation of words. **Split**: the DFA finishes the search, the VM match-here. **Way back**: what happens when a choice turns out impossible.

Premise test (C-19): `(?:^|,)(\w*)(;*)$` with `--engine=dfa` has three group steps in one artifact: a compound's two parts and its retry.
REQ-OPEN: none that changes the shape.

**Rulings relied on:** D124 (one table a question), D146 (kit sites are the kit's), D182, D185, D186 (a choice change is a row with evidence, per regime), D234 addendum 1 (a choice depends on data, not on the method that made it). **Crossed:** the 2026-08-18 ruling above. **Bearing:** D13's "revisit when" (long predictable state runs that skips do not cover) IS met (`caretwhy_report.md`, cause A); D13 stands until [JUMP-TABLE] reports (D243). D212 addendum 1 holds new optimizations: the attempt scan's change of form and the unlocks below fall under it, unit R does not. D153 (a remodel goes before the row that touches its site) is why R precedes T3.

## Site map

Counts are distinct patterns of the tests and pcrec-bench, 7,647 asked, 7,113 compile by default (`sites.txt`); floors, read from the emitted C.

| # | site | command | today | class | rule |
|---|---|---|---|---|---|
| S1 | group step, `pcrec_emit_finish` (emit_finish.c) | C-1 | a DFA as code, printed directly: a loop a state, steps as tests or a `switch` over classes, writes to registers. 433 patterns, `--engine=dfa` only; 6 have more than one | SHARED: survives as the one writer | one question, one primitive |
| S2 | attempt scan, `emit_attempt` (emit_dfa.c) | C-1, C-2 | a label a state, each step an indirect jump through the state's own address table; no loop for a state that stays. 255 DFA and 234 VM artifacts | SHARED, conditional: when its form may change | same |
| S3 | the VM's word tree, `vm_isl_emit` | C-1 | a machine without cycles, in VM records; pushes and charges at its word ends; states inside a literal run have no label. 74 patterns | SHARED, conditional: if A-ISL is lifted | same |
| S4 | `vm_rev_emit` | C-17 | the walk back over a repeat whose rounds are found from the right; one outside caller, `vm_revdet_rep`. Not a lookbehind (that steps with `<p>_back_step`) | AS-IS: arev's `structural` | |
| S5 | the table walk, `emit_scan_loop` | C-3 | the writer of byte-stepped table walks, 8 calls | AS-IS | |
| S6 | scan edges, `emit_scan_edge`, src/opt/scanedge.c | C-1, C-5 | 1,841 patterns: at least 1,129 with a state that stays, at least 815 with a run that counts, 126 of them both; 23 show neither | SHARED for the stay; AS-IS for the count | one question, one primitive |
| S7 | stay skips, `pick_skip_states` | C-5 | up to 4 states of a table walk get a loop. 187 patterns | SHARED | same |
| S8 | the group step's loops (`STAYS`, mark_regs.c), `one_way` (emit_finish.c) | C-5 | "stays, and writes the same"; "is there one way on" | SHARED | same |
| S9 | the start of a table walk | C-10 | the leap to a possible first byte is a row of `cand_rows`; the entry into a scan edge at the start state is a hand test (`seedhead`) | AS-IS: this item adds nothing to it | |
| S10 | `pcrec_scan_rows[]` (src/opt/scan_choice.c) | C-10 | chooses the scan; "as code" comes with it unasked | WIDEN, conditional: when a second form exists for a scan | shape states its inputs |
| S11 | `forces_captures` (select_engine.c) | C-4 | states the verdict, and votes for the VM with it | AS-IS for the verdict, a fact others read; the vote goes with R | |
| S12 | the full move (select_engine.c:1848) | C-4 | a hand test undoes S11's vote: fixed or moving, and which engine was asked | CHAIN->TABLE | declared tables |
| S13 | `split_open` (select_engine.c:1718) | C-4 | a hand test: fixed only; off by default | CHAIN->TABLE | same |
| S14 | `pcrec_mark_finish_attach` (mark_finish.c:164) | C-4 | builds the group step where the DFA finishes and the verdict is moving; a decline refuses the pattern, or drops the compound for a part | AS-IS as a reader; its declines become a way back in the table | same |
| S15 | `island_refuse`, `span_refuse`, the `--engine` refusal | C-4 | three tests of "is a group tracked" | ACCESSOR, already satisfied (`pcrec_capv_tracked`) | |
| S16 | `group_fill_rows[]`, `ir_refusals[]` | C-10 | read the verdict; `ir_refusals[]` tells "no groups" from "groups that can never be set" | AS-IS: they stay on the verdict | |
| S17 | `pattern_declines[]`, `nfa_declines[]` (mark_finish.c) | C-10 | what the group step cannot serve; the second is asked of a built NFA | ROW: late conditions of one row | |
| S18 | `dfa_reprs[]` | C-10 | how a table's cells are laid out, inside S5 | AS-IS: below the form | |
| S19 | `stop_if_too_long`, `finish_len` | C-6 | the writer measures its text and refuses; the driver reads the length back | ACCESSOR (register row 6c) | layers one way |
| S20 | `fit_rungs[]`, 18 rows | C-8 | `decline-split` is the split's way back; the group step has none | ROW (ties, phase 3) | declared tables |
| S21 | `.routes` in `cand_rows[]`, 6 rows naming the attempt scan | C-7 | one word for "which scan" and "which form" | ROW (ties, phase 6), conditional: when the two part | |
| S22 | the character-stepped walk, `isl_forward`, `emit_island`, `emit_island_retry` | C-15 | a second writer of table walks, two loops of its own (`\bfoo\w+ -e utf8 --ucp`). 26 patterns | SHARED, conditional: [CHAR-DFA] replaces its step | one question, one primitive |
| S23 | the priming walk, `prime_walk_emit` | C-15, C-19 | a third, small: reads the bytes beside a start to find the state it begins in (`(?<=ab)x\w+`) | AS-IS: it finishes nothing | |
| S24 | the driver, compile.c:4460 and :4648 | C-13 | hand tests in the build: the split is really decided here; a prefilter's machine that admits no match moves the pattern to the DFA. `Ctx.product.dfa` is a hand copy of the search's finisher (select_engine.c:1941, compile.c:4462; :4648 does not write it): R derives it from the table's answer | CHAIN->TABLE | declared tables |
| S25 | readers of the result: `job->finish`, `pcrec_fit_split` | C-14 | 21 reads in 4 files; the readers of `fit.chosen` / `fit.search` are register row 2's | AS-IS: they read a stated value | |
| S26 | `pl.uncopyable`, set by `emit_attempt`, read by `part_rows` | C-16 | a body with an address table may not be copied into a caller; the writer says so while writing | ACCESSOR (register row 6c): the form states it, with the writer's two other tests (there are states; this is not the find body) | layers one way |

### (a) What the writers share

| | group step | attempt scan | word tree | table walk |
|---|---|---|---|---|
| a label a state | yes | yes | but inside a literal run | no |
| a step | tests, or `switch` over classes | indirect jump by class | `switch` over byte values, compares | table read |
| a state that stays | own loop | not asked | cannot happen | scan edge, stay skip |
| writes | registers | the last end | none | the last end |
| can fail | no: the match is known | yes | yes | yes |

**One writer?** The group step and the attempt scan share the machine's struct and its step table. What a state says of its end, its entry and its writes stands in different fields (mark_regs.c empties the other set). Kept byte-identical, one writer would hold both spellings and delete almost nothing. So S1's writer is the one, a new machine as code extends it, and S2 moves when its form may change. For a search it lacks a way to fail and the last end seen.

**Would the add-ons beside a table benefit?** Not from the writer: a table has no loop of its own, code does. Two questions hide in them. "Does this state stay on this byte?" is asked by stay skips, scan edges without a bound and the group step: one shared question. "Do these states only count?" (`[a-z]{3,10};`) is asked by bounded scan edges alone; none of those states stays.

### (b) Beside the VM

**The nearest unification is a VM program that never goes back**, and it exists: `(ab)c --engine=vm` is stamped `RX_VM_FRAMELESS 1`; its matcher pushes nothing, tests no budget, and fails with `return -1`. Even a loop on a set has a VM record (`VK_SPAN`). So going back is not the reason to decline. The reasons are:

- every group write saves the old value first (`RX_SET` calls `RX_TRAIL`); the group step's match is known, so nothing is ever undone;
- a VM step asks for one set of bytes and goes on or fails; a DFA step goes one of many ways, by byte class;
- a VM jump carries no write; the group step's writes sit on the steps, several at once and in an order;
- a VM label stands for a place in the pattern; a DFA state stands for a list of them, with its own reading of the text's end.

Adding these four is writing the automaton family inside the VM. What is left to share is the control text: the KINDS are common but the RECORDS are not: they print `<p>_L<n>`, test `scan_position`, give a `switch` arm one `goto`, no default and no write, and go to the VM body's one buffer, whose size is charged to the VM. Records that name no engine are the roadmap's step X-0 (A-REC). Until then label and jump are spelled twice: a noted deviation, not an architecture.

One rule survives the sharing: a large automaton is its own function (`stream/approach.md` §9.1).

### (c) Where the choice is made today

**Who finishes.** `analyses[]` votes and the captures row votes for the VM; S12 undoes that vote; the `--engine` switch writes the engine; S13 opens the split; the driver closes it (S24) or a later attempt drops it (`split_denied`); a machine found empty moves the pattern to the DFA (S24). Six writes (C-13), two of them in the driver.
**Who fills the groups** is then read off:

| finisher | verdict none or dead, or no match exists | fixed | moving | live |
|---|---|---|---|---|
| DFA | unset | addition | the group step | cannot be |
| VM | the VM | the VM | the VM | the VM |

The verdict names a pattern's hardest group; the grid holds group by group. Under "moving" the group step fills the groups that move, addition or unset the rest (`(a)(b+)(c*)d`: group 1 by addition).

**As code or as a table.** No row anywhere: S2's form follows from the scan, S1 has one form, the word tree against a chain of tries is a size rule by hand (`VM_ISL_SIZE_FACTOR`).

## Register rows looked up

| register row | why it matches | rides / not carried |
|---|---|---|
| 2, engine identity asked one way | R writes the value its readers read | not carried: each reader leaves with its area |
| 3, refusal table | S14, S15 | not carried: its event is a force flag |
| 6c, emitters write facts back (noted deviation) | S19, S26 | not carried; two instances to add |
| 12, stream areas | S1 to S7, S22 | A-REC: home of the neutral records (X-0). A-REV: its record holds the form's value; S1 there is not built. A-SKIP: owns the skip sites, joined through row 52. A-DFATOP: orders the walks, does not write their states: nothing to do. A-ISL: held |
| 19, one first-row walker | R's table | already usable (`PCREC_FIRST_ROW_OR_NONE`) |
| 52, "is this edge a pure stay" | S6, S7, S8 | not carried: its event has not come. Four spellings in scanedge.c (C-5); add S8's two places as readers; the thresholds stay apart, each with its own measurement |
| 13, 53, 60, 61 | S3, S1, S10 | not carried: their own events, or done |

**Proposed** (the manager enters them once the note is accepted):

| remodel | shape (rule) | where | event | size, gate | deletes |
|---|---|---|---|---|---|
| to A-REC, not a new row: the group step's writer is the first DFA writer to move onto the neutral records; until then NOTED DEVIATION, label and jump spelled twice | One question, one primitive | S1 | X-0 | L, no-mover | its label and jump text |
| the attempt scan is written by the group step's writer | same | S2, S26 | [JUMP-TABLE]'s timing allows the new form | M; a choice change (D186), timed per regime | the state printer in `emit_attempt` |
| the form of a machine is a stated value, then a table | Decisions are declared tables | S10, S21, S26 | [JUMP-TABLE]'s first condition | S, no-mover | "attempt" read as "as code" |

## The remodel that lands first

**R. "Who finishes" is one table, asked for each entry** (S11's vote, S12, S13, S24).
- *Gate:* no-mover. Byte identity over the corpus by default, with `--engine=dfa`, with `--engine=vm` and with the split's lever; refusal texts, `RX_ENGINE_WHY` and `--emit-ir` equal. So no pattern gets slower.
- *Size:* M. *Event:* T3's go, before T3: it otherwise edits S12, S13, S14 and S24 by hand again. *Separable:* yes, it states today's choices.
- *Binds* (C-18): S40, S4481, S4530, S5445, S5601, S5602, S5604, S5605, S5608, S5918, S5933; S5412, S5606, S5607; on the readers of the verdict S5441, S5932; on the per-entry reader `cand_finish_of`, S5609, S5610, S739. Texts pinned in `tests/captures/` and `tests/axes/`.
- *Deletes:* the captures row's vote and the test that undoes it, `split_open`, the split's condition in the driver.

## The general form and its siblings

**One machine, one form, one writer a form.** arev's record has the field: `rendering`, with `table` and `structural` (`arev.md` §2.1). "As code" is a third value. `dfa_reprs[]` is not its place, though `charspan_report.md` puts it there: those rows say how a cell is read inside the table loop, and code replaces the loop.

**The finisher's table**, walked for each entry of each compile (a compound's parts are compiles of their own). First match:

| row | finishes | known in selection | known only later | a late "no" goes to |
|---|---|---|---|---|
| the VM by request | VM | `--engine=vm` and a VM can run the pattern | | |
| refused by request | | `--engine=vm` and no VM can run the pattern (`&`, a character-stepped set) | | |
| no groups to find | DFA | nothing but groups needs a VM; verdict none or dead | states, text, the lookaround cells budget | the VM, if one can run it and the DFA was not asked for; else refused; in a part, the plain form is asked |
| addition | DFA | the same; fixed; `--engine=dfa`, or no VM can run it | states, text, the lookaround cells budget | refused |
| group step | DFA | the same; moving; `--engine=dfa`; no `&`; not character-stepped | a longer lookaround or `\G` (its NFA is built); its states; its text (it is written) | refused; in a part, the plain form is asked, and may be refused too |
| split, search only | DFA | the same; fixed; switched on | a prefilter with the pattern's own language (machines being built); the size term | today's artifact |
| the VM | VM | a VM can run it; not `--engine=dfa` | the prefilter's machine admits no match (one was built; no engine asked, no `-fprefilter`) | the DFA's empty artifact |
| refused | | otherwise | | |

A table asked ONCE would be the wrong shape: `(a+)b(c+)(?=de)` and `\G(a+)b(c+)` pass selection and are refused after the build began, and in a split two entries have two answers. So the walk takes a row on what selection knows, and a late "no" strikes the row and names its way back: a column, stated beside the condition. That is phase 3 of the ties.

"Who fills the groups" gets no table: it has no freedom (the grid in (c)). It gets one the day two fillers can serve one cell, for example [CAPS-KNOWN]'s part DFA, part VM.

**The form's value**, today: as code for the group step and the attempt scan, backward as code for S4, as a table otherwise. As a table it would only repeat its customers' names. It opens with [JUMP-TABLE]'s first condition, and its design must say whether a machine or a STATE is asked: [JUMP-TABLE] asks for each state, and a scan edge already mixes both in one machine. "As code" is itself two forms with different evidence: an indirect jump a byte (what D13 timed) and a `switch` with loops (what jumptab timed).

**What is measured about jumps and tables:**

| compared | result | says |
|---|---|---|
| jumps against TODAY'S code, search (jumptab, 34 machines, 2 to 65 states) | faster in 120 of 153 cells, up to 3.9 times slower on rare bytes | no condition frozen before the run told them apart |
| jumps against THE SAME STEPS as a table, search | faster in 114 of 149 | the frozen rule passed: jumps where the next state's surprise is at most 0.7732 bits a byte |
| the same, by size | rank correlation with states +0.01 (today's code: +0.09) | size does not separate, from 2 to 65 states |
| character steps, code over rows, instructions (charspan) | 0.74 up to 4 states, 0.82 up to 16, 0.98 up to 64, 0.96 above | the gain shrinks with size |
| the group step (tag_design.md) | a table needed more instructions on 26 of 28 | no time |

So whether SIZE decides is unsettled; how well the next state can be guessed does decide against the same steps. (charspan's report labels its row "rows/code"; its evidence `pick.txt` prints code over rows.)

**Siblings:** [JUMP-TABLE] (the form's conditions), [CHAR-DFA] (S22's step), [ENG-TDFA] T3 and T4 (the split row takes moving groups; its price), [CAPS-KNOWN], [ENG-ISL-S2] (S3), [ENG-DIRECT] (VM artifacts with one frame as an automaton: rows of the finisher's table, no engine of its own). **Unlock:** loops for the attempt scan's states; trigger: its move, and the hold of D212 addendum 1 lifted.

## What is left of the ties, and what it shares

Three phases have no go. **3**, every choice names its way back: shares the last two columns of the finisher's table, S19 and S20. **4** waits until a tie is cut: shares nothing. **6**, last, derives the hand-kept `.routes` masks: S21.

**Phase 3 can take the group step as its first customer.** The plan says this DFA "owes phase 3 its two ways back"; its list of 12 lacks the split and the group step. Its other reason for waiting, `fit_sel1_eligible`, concerns character-stepped searches only and stays with [CHAR-DFA].

## Seams

| seam | writer | readers | down | up | kind | as text |
|---|---|---|---|---|---|---|
| who finishes | the finisher's table | the driver, both emitters, stamps, refusals | a row an entry | a late "no", with its reason | layer; the way up is a declared retry | yes |
| where the groups stand | S11 | the table, S14, S16 | the verdict | nothing | layer | yes |
| how it is written | the scan's row today | the writers, `part_rows` | the form, and "may not be copied" | nothing, once the form states it (S26) | layer | yes |
| machine to writer | the DFA build | one writer a form | states, steps, writes, readings | `finish_len` and a refusal (S19, row 6c) | layer | once it is a record |
| to the kit | unchanged | EDGE, STAY | the set and the span | the text | module (D146) | unchanged |

## What is deleted

R: one vote and its undoing, two hand tests. The attempt scan's move: its state printer. X-0: the group step's own label and jump text.

## What the design step must decide

- S1, S2: how a machine that may fail, and records the last end, is stated to the writer; whether a step by class has one spelling or two.
- S1, S2: where the records that name no engine live (today's carry C text), and what becomes of `vm_stmt.h`'s rule that `emit_vm.c` is its one includer.
- S10: when the form is chosen, since some machines are built before the scan is known.
- Where a machine's size limits stand (the build-site rows of dfamemo.c, `limits.def`).
- S11, S12: how `RX_ENGINE_WHY` keeps its text when the captures row no longer votes.
- S13, S24: how the split's lever and an earlier attempt's decline enter as conditions.
- S19: a bound on the group step's compile cost, before T3 (`tag_design.md` §2; his notes in [ENG-TDFA]'s row body ask for a hard number a user can turn up).
- S20: whether the split and the group step are one thing that can be dropped or two.

## Open questions for the owner

1. **`third-engine`**: is your ruling of 2026-08-18, "a third engine type" for DFAs written as code, retired? TODAY: it stands in [ENG-DIRECT]; no such engine exists. EXAMPLE (C-19): `^(?:ab|cd)+x` compiles today, by default, to a search whose states are code (six indirect jumps), stamped "dfa" with scan "attempt". Under that ruling it would be an engine with its own stamp. LEANING: yes, retire it; the form is a way of writing, as D185 has it. The row's other content stays.
2. **`ways-back-first`** (to be asked after lane tieback delivers): may phase 3 of the ties be built with the default for moving groups (T3) instead of waiting for the character DFA? TODAY: it is asked for with [CHAR-DFA]'s build (D234 addendum 3) and has no go. EXAMPLE (C-19): `((a)|ab){0,2047}c` compiles by default, on the VM; with `--engine=dfa` it is refused, because the code that finds the groups is over 500,000 bytes. Once the group step is a default, the first must stay true. LEANING: yes; it fits his order.

To tell, not to ask: **two questions, not one table** (D124): who finishes, for each entry; how it is written, for each machine.

## The standing questions of docs/design/CLAUDE.md

1. Regime: relevant to the table of measurements only. jumptab: cycles, search, one box (Zen 4), gcc 15.2 -O2; charspan's row and tag_design's: instructions. Another regime could change conditions, not the shape.
2. Independent control: R is held by byte identity against the compiler at T, which shares no source with the restated table.
3. What moves on regeneration: not relevant; no data file.

## Appendix: every declared table, classed

C-10 finds 102 by shape, in src/{gen,opt,ir,core,facts}; a floor (tables of plain numbers and strings are left out).

- **In the site map:** `cand_rows`, `dfa_edges`, `dfa_reprs`, `pcrec_scan_rows`, `pattern_declines`, `nfa_declines`, `go_rows` (each group's place, S11's input), `analyses`, `span_refusals`, `group_fill_rows`, `ir_refusals`, `fit_rungs`, `vm_kind_rows`, `part_rows`, `ROWS`, `TAB_ROWS`.
- **AS-IS, a reader of the DFA's form that a machine as code must answer too:** `dfa_views`, `dfa_seeds`, `dfa_accs`, `acc_value_kinds`, `revend_forms`, `cand_nodes`, `site_kinds`, `stamp_rows`, `st_whys`, `pflw_rows`, `limit_reads`, `has_lever`, `pcrec_xaxis_rows`.
- **AS-IS, selection beside this question:** `engine_answer_rows`, `island_excls`, `pf_admits`, `esel_ends`, `tree_rows`, `co_culprit_rows`, `split_parts`, `split_conj`, `compound_rows`, `compound_place`, `lm_next_read`, `lmwalk_conj`, `cover_conj`, `iter_retry_rows`, `vm_ctx_forms`, `vm_rung_bit`, `vm_strat_bit`, `vm_prune_bit`, `vm_reseed_cal`, `LEAF`, `TUNE_TABLE`.
- **AS-IS, building the machine before any form is chosen:** `ctx_rows`, `decline_kinds`, `chk_resolve`, `prime_machine`, `acc_admit`, `build_kinds`, `lower_ops`, `rb_top_rows`, `pf_xdeny`, `unwind_rows`, `frame_receives`.
- **AS-IS, no states in them:** `entry_rows` and the 27 `pr_*` lists, `code_keep`, `fwd_sigs`, `callsite_rows`, `owned`, `art_rows`, `wrap_rows`, `simd_rows`, `ns_reserved`, `find_derivs`, `pcrec_ks_kinds`, `meas_hdr_req`, `meas_formats`, `pcrec_deleg_sites`.
- **Kit sites (12):** EDGE and STAY are S6 and S7; VMSPAN and VMSTRIDE are the VM's loops, the same kit operation; PRE, OFS, VMRUN, PF, MLINE, N7, COVER, LMHIT: not touched.
- **Hit kinds (7):** a loop of a state uses `MF_H_ADVANCE`; the other six (ASSIGN, BOOL, ON_CAND, ON_DIFF, ON_MISS, RETURN): not touched.
