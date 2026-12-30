# DFA states written as code: architecture note
STATUS: DRAFT, 2026-12-29, lane statearch. Not reviewed. A note only: no build go, no schedule, no field layout.
FORM: full   (trigger: 21 site-map rows; mechanisms added: none new in kind, see "The general form")
TREE: T = de928573817dbb2a65f7b1007476bd369ea967c3
REQUIREMENTS (read at T): the owner's words of 2026-12-29 below; D185, D234 and addenda, D243, D247, D13 (decisions.md); [JUMP-TABLE], [CHOICE-TIES], [ENG-TDFA], [CHAR-DFA]; `dfa_engine/tag_design.md`, `choice_join_plan.md`, `stream/arev.md`
REGISTER READ: `docs/dev/guide/architecture.md` register @T, `docs/design/stream/roadmap.md` §1 @T
COMMANDS: C-1 to C-12 are printed by `bash docs/dev/lanes/statearch_evidence/commands.sh <root>`; the census is `sites.py`, its output `sites.txt`, beside it.

**The question.** Some DFA states are written as places in the code and not as rows of a table, and some states of a table machine are handled apart from the table. Where are these written, are they one thing, are they the VM, and where is the choice made?

**The answer in short.**

1. **Two writers of whole DFAs as code exist**, the group step and the scan that tries one start at a time. Each prints its text directly. A third machine of the same kind, the VM's word tree, is already written with the VM's records.
2. **It is neither the VM nor a third architecture.** It is the automaton family of the one stream (D185), with "as code" as a way of writing beside "as a table". Its jumps and labels are the VM's own records and should be shared, not copied.
3. **The add-ons beside a table are the same per-state question** ("does this state stay on a set of bytes?"), hung on a table. In code they become the state's own loop. They need one shared question, not a new writer.
4. **The choice is spread over more than a dozen places**, and "jumps or table" is chosen by none of them: the form follows from the scan.
5. **Two tables, not one:** "who fills the groups" is asked once an artifact; "how is this machine written" is asked for every machine.
6. **Size is not shown to decide between jumps and a table.** What was measured says that how well the next state can be guessed decides. Size is a limit on compile cost.

## Goals served

Served: "One question, one primitive", "Decisions are declared tables", "Notice siblings of a decision family", small units of focus.
In measurable form, in priority order on conflict:

| goal | who benefits | measured by |
|---|---|---|
| no pattern's answer or text changes through a restated choice | users | emitted bytes moved by the restating units: 0 |
| no second home for states as code | whoever builds [CHAR-DFA] or [JUMP-TABLE] | writers that print states outside a record: 2 today, 0 after; a new machine adds none |
| the choice is read in one place each | the owner, the next lane | hand tests on "who fills the groups" outside its table: at least 4 today (S11 to S14), 0 after |

Non-goals: a faster match; a change of D13; the VM's own program; choosing any limit. Traded against: nothing.

## Requirements read

The owner, 2026-12-29: "I want to be sure it fits architecturally and holistically. For example, could this apply in other situations? For instance on table dfa we have "scan edges" and other off table add ons that require a special set of states that are checked, would they benefit? Then, is this a variation of the vm model? I'd rather unify it into vm than create a parallel third architecture that must be separately maintained although it sounds 95% identical. Also, are criteria for selecting between the three in a central table where the form is chosen or multiple separate decision tables?"

Order of building, his: groups, then ties, then this item.

Vocabulary. **Walk**: one run of a machine over text. **As a table**: the state is a number, the next one is read from a table. **As code**: the state is a place in the program. **Group step**: the second walk over a found match that fills groups that move (`<p>__groups`). **Attempt scan**: the search that tries one start at a time. **Scan edge / stay skip**: a loop beside a table that runs over bytes a state stays on. **Word tree**: the VM's machine for an alternation of words. **Way back**: what the compiler does when a choice turns out too large.

Premise test: the five sites of the brief exist at T. Two refinements: the moving-groups test is `select_engine.c:1848-1852`; the attempt scan is only half code (a label for each state, but every step is an indirect jump through that state's own address table, C-2).

REQ-OPEN: none. His "unify it into vm" is met in its aim (no third thing to maintain) by D185, which he agreed to: the VM and the automatons are families of one stream.

Rulings relied on: D124 (organize by the question), D146 (kit sites are the kit's), D182 (text comes from records), D185, D186 (a choice change is a row with evidence). Crossed: none.

## Site map

"Corpus" is distinct patterns of the tests and pcrec-bench: 7,647 asked, 7,113 compile (`sites.txt`). Counts are floors: a pattern counts by what its emitted C shows.

| # | site | command | today | class | rule |
|---|---|---|---|---|---|
| S1 | group step, `pcrec_emit_finish` (emit_finish.c) | C-1 | a DFA as code, printed directly; each state with its own loop, moves as tests or a `switch` over byte classes, writes to registers. 426 patterns, `--engine=dfa` only | SHARED | one question, one primitive |
| S2 | attempt scan, `emit_attempt` (emit_dfa.c) | C-1, C-2 | a DFA half as code, printed directly; no loop of its own for a state that stays. 255 DFA artifacts and 234 VM artifacts by default | SHARED | same |
| S3 | the VM's word tree, `vm_isl_emit` (emit_vm.c) | C-1 | a machine that never goes back inside itself, already in VM records; pushes only where a word ends. 74 patterns | SHARED, conditional: if A-ISL is lifted | same |
| S4 | the reverse step of a lookbehind loop, `vm_rev_emit` | C-1 | a body without choices, run backward as code, in VM records | AS-IS: already arev's `structural` | |
| S5 | the table walk, `emit_scan_loop` | C-3 | one writer for all 8 calls, forward and reverse | AS-IS: the "as a table" side | |
| S6 | scan edges, `emit_scan_edge`, `dfa_edges[]`, src/opt/scanedge.c | C-1, C-5 | a loop beside the table for one state or a chain; the kit writes the loop. 1,841 patterns | SHARED | one question, one primitive |
| S7 | stay skips, `pick_skip_states` | C-1, C-5 | up to 4 states of a table walk get a loop. 187 patterns | SHARED | same |
| S8 | the group step's own loops (`STAYS`, mark_regs.c) | C-5 | the same question a third time, plus "and writes the same" | SHARED | same |
| S9 | the start state's jump in a table walk | C-10 (`cand_rows`) | chosen in the start table | AS-IS: a declared row already | |
| S10 | `pcrec_scan_rows[]` (src/opt/scan_choice.c) | C-10 | chooses the scan; "as code" comes with it unasked | WIDEN: it covers the scan, not the form | shape states its inputs |
| S11 | `forces_captures` (select_engine.c:179) | C-4 | a nested `?:` gives fixed / moving / live | CHAIN->TABLE | declared tables |
| S12 | the full move (select_engine.c:1848) | C-4 | a hand test: fixed or moving, and which engine was asked for | CHAIN->TABLE | same |
| S13 | the split, `split_open` (select_engine.c:1718) | C-4 | a hand test: fixed only; off by default | CHAIN->TABLE | same |
| S14 | `pcrec_mark_finish_attach` and its refusal (mark_finish.c:157-172) | C-4 | a hand test repeats the verdict; a decline refuses the pattern, or drops the compound for a part | CHAIN->TABLE | same |
| S15 | `island_refuse`, `span_refuse`, the `--engine` refusal (select_engine.c:617, 746, 1899) | C-4 | three tests of "is a group tracked" | ACCESSOR, already satisfied (`pcrec_capv_tracked`) | accessors |
| S16 | `group_fill_rows[]` and `ir_refusals[]` | C-4, C-10 | two tables that read the verdict back | ROW, conditional: once the filler is a stated value they read it | declared tables |
| S17 | `pattern_declines[]`, `nfa_declines[]` (mark_finish.c) | C-10 | what the group step cannot serve | ROW: the condition of one row of the new table | |
| S18 | `dfa_reprs[]` | C-10 | how a table's cells are laid out; both rows live inside S5 | AS-IS: below the form, see "The general form" | |
| S19 | `stop_if_too_long`, `finish_len` | C-6 | the writer measures its own text and refuses; the driver reads the length back | ACCESSOR (register row 6c) | layers one way |
| S20 | `fit_rungs[]`, 18 rows; `limits.def` | C-8 | `decline-split` is the split's way back; the group step has none of its own | ROW (ties, phase 3) | declared tables |
| S21 | `.routes` in `cand_rows[]`, 6 rows naming the attempt scan | C-7 | one word for "which scan" and "which way of writing" | ROW (ties, phase 6), conditional: when the two part | |

### (a) What the writers share

| | group step | attempt scan | word tree | table walk |
|---|---|---|---|---|
| a label a state | yes | yes | yes | no |
| a step | tests, or a `switch` over classes | indirect jump by class | `switch` over byte values, compares | table read |
| a state stays on a set | own loop | not asked | cannot happen | scan edge, stay skip |
| bytes that decide nothing taken together | `write_run` | no | yes (a joined compare) | no |
| byte tests by the class kit | yes | no | yes | in scan edges |
| what the end of the text looks like | yes | yes | no | yes |
| writes | registers | the last end | none | the last end |
| can fail | no: the match is known | yes | yes | yes |

The last line is why the group step's tests are shorter: in `(a+)b(c+)` the loop over `a` tests `subject[at] <= 97`, since only `a` or `b` can stand there (run at T, `--engine=dfa`).

**Can one writer serve them all?** The group step and the attempt scan, yes: same machine type, same per-state parts, and each needs what the other has. The next users ([JUMP-TABLE]'s small machines, [CHAR-DFA]) fit the same parts. The word tree could join later; its area is held in the stream roadmap (A-ISL). The table walk stays its own writer.
**Would the off-table add-ons benefit?** Not from the writer: they exist because a table has no loop of its own. They benefit from sharing the question. S6, S7 and S8 ask it with different spellings and different thresholds, and S2 does not ask at all.

### (b) Beside the VM's records

`vm_kind_rows[]` has 29 kinds and one user, `emit_vm.c` (C-12).

| both need | only a DFA as code needs | only the VM needs |
|---|---|---|
| label, jump, branch, `switch`, advance, byte tests by the class kit | step by byte class; writes to registers (position or start, plus a constant); the views at the end of the text; which reading ends the walk; the start by the byte before; "this cannot fail" | remember a place and go back; save, set and undo a group; cut; call and return; the step and work budgets; backreference, variable, callout |

So it is not "95 % identical": the control part is, the rest is different on both sides. What makes the VM the VM is the right column, and none of it occurs in a DFA walk. A VM program for the group step would carry a resume stack and a budget that nothing uses.
But S3 proves that the shared part already carries a machine that never goes back. A second set of label, jump and `switch` records would be the parallel architecture he does not want.

One rule has to survive the sharing: the VM's body has a single indirect jump for going back, and a large automaton is its own function (`stream/approach.md` §9). The group step already is one (`noinline`); the attempt scan already is one.

### (c) Where the choice is made today

**Who fills the groups.** Tables: `go_rows[]` (each group: fixed or tracked), `analyses[]`, `pattern_declines[]`, `nfa_declines[]`, `span_refusals[]`, `group_fill_rows[]`, `ir_refusals[]`, `fit_rungs[]` (`decline-split`). By hand: S11, S12, S13, S14, S15, `finish_site` (mark_finish.c:118), `fit_decline_split_applies` (compile.c:1832), `stop_if_too_long`.

**Jumps or table.** No row anywhere. `pcrec_scan_rows[]` picks the scan and S2's form follows; the group step has one form; the word tree has a size rule by hand (`VM_ISL_SIZE_FACTOR`, emit_vm.c:5010). Below that level: `dfa_reprs[]`, `dfa_edges[]`, `pick_skip_states`'s thresholds, the chain rules of scanedge.c, and the class kit's `ROWS` / `TAB_ROWS`. How large a machine may get stands in the build-site rows (dfamemo.c:67-126) and `limits.def`.

## Register rows looked up

| register row | why it matches | rides / not carried |
|---|---|---|
| 52, "is this edge a pure stay" | S6, S7; S8 is a reader it does not list yet | rides first (unit R1) |
| 6c, emitters write facts back (noted deviation) | S19 joined it with T2 | not carried: the owner's target needs size known before writing; a new instance to add to the row |
| 3, refusal table | S14, S15 | not carried: its event is a force flag; R2 leaves the refusal texts alone |
| 12, stream areas: A-REC, A-REV, A-SKIP, A-ISL, A-DFATOP | S1 to S7 | A-REC is the home of the shared records; A-REV's S1 is not built, so the form's value has no record to stand in yet; A-ISL held |
| 13, VM body record-first (b), (c) | S3, vm_stmt.h | not carried: rides [VMREC] |
| 19, one first-row walker | any new table | already usable: `PCREC_FIRST_ROW_OR_NONE` is in S17 |
| 53, the end mark beside the tag registers | S1 | not carried: its own event |
| 60 done, 61 (steps as functions) | S10; S1 is a function already | nothing to do |

**Proposed rows** (the manager enters them):

| remodel | shape (rule) | where | event | size, gate | deletes |
|---|---|---|---|---|---|
| one writer for states as code, on records shared with the VM | One question, one primitive | S1, S2; later S3 | the first of: T3's build, [JUMP-TABLE]'s first row, [CHAR-DFA]'s build | L, S1 no-mover; S2 no-mover, then a choice change with timing | the two direct printers' label, jump and end-of-text code |
| the form of a machine is a stated value | Decisions are declared tables | S10, S21, S2 | [JUMP-TABLE]'s study finds a rule | S, no-mover | "attempt" read as "as code" |

"Revisit when" triggers of D124, D146, D182, D185 and D186 were read: none is met. D182's ("a kind whose text cannot be a record plus a value fragment") is the one to watch for the step by class. D19 is cited in `emit_finish.c`'s header for "written as code"; it is the thread rule and supports only the locals. A comment to correct at the next touch.

## Remodels that land first

Separable and answer-identical; none has a go.

- **R1. One question "does this state stay on this byte?"** (S6, S7, S8; row 52). Gate: no-mover, byte identity. Size S. S8 asks more ("and writes the same list"), so it adds its condition to the shared answer. Binds: 2 sabotage rows name `emit_scan_edge` (C-9), and 17 name `scanedge.c`. Deletes: three spellings in scanedge.c, one in mark_regs.c. The THRESHOLDS stay apart: each has its own measurement, and merging them is a choice change.
- **R2. One table "who fills the groups"** (S11 to S14; S16 reads its result). Gate: no-mover, byte identity over the corpus by default, with `--engine=dfa` and with the split's lever; refusal texts equal. Size M. Binds: 5 sabotage rows name `mark_finish.c` (C-9); `tests/captures/`; the refusal texts pinned in `tests/captures/` and `tests/axes/`. Deletes: the `?:` of S11, the tests of S12 and S13, the repeated test of S14.
  It is worth having before T3, which otherwise edits S12, S13 and S14 by hand once more.

## The general form and its siblings

**One machine, one form, one writer for each form.** arev's record already has the field: `rendering`, a row's output, with `table` and `structural` (`arev.md` §2.1). "As code" is a third value there. The step by class, the loops and the writes are parts of a state, stated by the machine and not by the caller.

`dfa_reprs[]` is not the place for it. Its rows say how a cell is read inside the table loop, and its header says that a new row moves nothing in `emit_scan_loop`; "as code" replaces that loop. The charspan report's row `state-code` "first in `dfa_reprs[]`" would widen the table to a question above its own. The form is asked first; `dfa_reprs[]` is asked only under "as a table".

**Table 1, who fills the groups** (once an artifact, first match):

| row | holds when | evidence today |
|---|---|---|
| nobody | no group, or none that can be set | in use |
| addition | every group that can be set stands at a fixed distance from the match | in use with `--engine=dfa` or where no VM can run; the default split is built and off |
| the group step | some group moves and the step can serve it | `--engine=dfa` only; the default needs a timing (T4) |
| the VM | otherwise | in use |

Beside each row: who may ask for it (caller, split, default), what it needs from the search, its switch, and its way back when it has too many states or too much text. Whether a DFA can find the match at all is not its question: `analyses[]` answers that first.

**Table 2, how a machine is written** (for every machine: search, match-here, retry, reverse, group step):

| row | holds when | evidence today |
|---|---|---|
| as code | the group step; the attempt scan | the group step: a table needed more instructions on 26 of 28 patterns (tag_design.md). The attempt scan: never compared |
| backward as code (`structural`) | a lookbehind loop's body without choices (S4) | in use |
| as a table | otherwise | D13 |

The rows as they stand only state today's behaviour. New conditions are [JUMP-TABLE]'s to find: jumps won 120 of 153 cells and lost up to 3.9 times, and no rule frozen beforehand told them apart.

**The manager's reading, tested**

| part | held? |
|---|---|
| one shared writer for states as code | yes |
| records of the stream, not a VM program | yes; corrected: the VM already hosts one such machine, so the control records are shared, not new |
| because the VM tries, remembers and undoes | yes, that is the difference of the families |
| ONE table | no: two questions, asked at different times and different numbers of times |
| fixed places: addition | yes |
| the DFA cannot, or loses: VM | "cannot" yes; "loses" has no data before T4 |
| small: jumps; large: table | not supported. Rank correlation of the gain with the number of states was +0.01 and +0.09 (jumptab). For the group step no table form exists |
| still too large: VM | yes in the split; with `--engine=dfa` it is a refusal, by the caller's request |

**Siblings that will extend it:** [JUMP-TABLE] (rows of table 2), [CHAR-DFA] (steps by kind of character), [ENG-TDFA] T3 and T4 (table 1's third row by default), [CAPS-KNOWN] (part DFA, part VM: a row of table 1 whose shape is open), [ENG-DIRECT] (VM artifacts with one frame as an automaton), [ENG-ISL-S2] (the word tree). **Unlocks:** loops of its own for the attempt scan's states; trigger: the shared writer plus [JUMP-TABLE]'s measurement.

## What is left of the ties, and what it shares

| phase | what it is | shares with this item |
|---|---|---|
| 3, every choice names its way back | a list of the things that can be dropped (12 in the plan), each with an answer to each kind of refusal; every limit says its kind | S14, S19, S20; the last two columns of table 1 |
| 4 | waits for the day a tie is cut | nothing today |
| 6, the hand-kept `.routes` masks are derived | last, after 1 and 3 | S21: 6 rows name the attempt scan, where one word means the scan and the form |

**Can phase 3 take the group step as its first customer? Yes.** The plan says that the DFA that fills moving groups owes phase 3 its two ways back. Both can be named today:

| | in the split (T3) | `--engine=dfa` | inside a part of a compound |
|---|---|---|---|
| too many states | today's artifact, `decline-split` | refused, the caller asked | the compound is dropped |
| too much text | the same | the same | the same |

Two things are missing: neither the split nor the group step is on the plan's list of 12, which was made before `decline-split` existed; and phase 3's own reason for riding with [CHAR-DFA] (`fit_sel1_eligible` refuses a way back to every character-stepped search) is not met by the group step. That part stays for [CHAR-DFA].

## Seams

| seam | writer | readers | down | up | kind, direction | as text |
|---|---|---|---|---|---|---|
| "who fills the groups" | table 1, in selection | the group step's build, the success writer, stamps, refusals | the row | nothing | layer, one way | yes: a row name |
| "how is it written" | table 2, at plan time | the writers | the form | nothing | layer, one way | yes |
| machine to writer | the DFA build | one writer a form | states, steps, writes, views, readings | today `finish_len` and a refusal (S19) | layer; the back-flow is row 6c | yes, once it is a record |
| shared control records | the automaton writer and `emit_vm.c` | `vm_stmt.c`'s renderers | label, jump, branch, `switch` | nothing | module | yes |
| to the kit | unchanged | DELEG_EDGE, DELEG_STAY | the set and the span | the text | module (D146) | unchanged |

## What is deleted

R1: four spellings of one question. R2: one `?:` chain and three hand tests. The feature: the two direct printers' control text (S1, S2), and "attempt" as a second word for "as code".

## What the design step must decide

- S1, S2: whether a step by class is one record with two spellings (address table, `switch`) or two. Today's attempt scan must stay byte-identical first; jumptab measured the `switch` form with loops, not today's form.
- S1, S2: where the shared control records live, and what `vm_stmt.h`'s "one user" rule becomes. The records carry C text today; the stream wants none (A-REC).
- S1: how the "cannot fail" of a known match is stated to the writer.
- S2: whether the attempt scan's states get loops; a choice change (D186), so timing.
- S10: at which point the form is chosen, since some machines are built before the scan is known.
- S11 to S14: the conditions as columns, and how the split's lever and the caller's request enter.
- S19: a bound on the group step's compile cost. `tag_design.md` §2 already puts it before T3.
- S20: whether the split and the group step are one droppable thing or two.

## Open questions for the owner

1. **`two-tables`**: may the choice be two tables, not one central one? TODAY: neither exists; see (c). EXAMPLE (run at T): `(a+)b(c+)` with `--engine=dfa` finds the match with a table machine and fills the groups with a machine as code: two machines, two forms, one filler. In one table every row would need both answers. LEANING: two, each the only home of its question. Record: D124, "ONE table/record per question"; D153. A confirm of a known rule on a new case.
2. **`ways-back-first`**: may phase 3 of the ties be built with the default for moving groups (T3) instead of waiting for the character DFA? TODAY: phase 3 is asked for with [CHAR-DFA]'s build (D234 addendum 3), and has no go. EXAMPLE (run at T): `((a)|ab){0,2047}c` compiles by default, with the VM; with `--engine=dfa` it is refused, because the code that finds the groups is over 500,000 bytes. By default the first must stay true once the group step is used, and phase 3 is what makes the build stop if nobody said how. LEANING: yes; the character DFA's part is added when it comes. It fits his order: groups, ties, then this.

Not asked, already on record: the compile cost of the group step (his remarks of 2026-12-29 in [ENG-TDFA]'s row body; a bound comes before T3); D13 (tables for the ordinary scan) stands until [JUMP-TABLE] reports (D243).

## The standing questions of docs/design/CLAUDE.md

1. Regime: relevant to one point only. No new timing here; the cited numbers are jumptab's (search cells on the dev box, gcc) and tag_design.md's (instructions, not time). A timing in another regime could change table 2's rows, not the shape.
2. Independent control: for R1 and R2 it is byte identity against the compiler at T, which shares no source with the restated tables. The census reads emitted C, not the compiler's own account.
3. What moves on regeneration: not relevant; no data file.

## Appendix: every declared table, classed

C-10 finds 102 by shape, in src/{gen,opt,ir,core,facts}; a floor (tables of plain numbers and strings are left out).

- **The site map holds them:** `cand_rows`, `dfa_edges`, `dfa_reprs`, `pcrec_scan_rows`, `pattern_declines`, `nfa_declines`, `go_rows`, `analyses`, `span_refusals`, `group_fill_rows`, `ir_refusals`, `fit_rungs`, `vm_kind_rows`, `ROWS`, `TAB_ROWS`.
- **AS-IS, a reader of the DFA's form that a machine as code must answer too:** `dfa_views`, `dfa_seeds`, `dfa_accs`, `acc_value_kinds`, `revend_forms`, `cand_nodes`, `site_kinds`, `stamp_rows`, `st_whys`, `pflw_rows`, `limit_reads`, `has_lever`, `pcrec_xaxis_rows`.
- **AS-IS, selection beside this question:** `engine_answer_rows`, `island_excls`, `pf_admits`, `esel_ends`, `tree_rows`, `co_culprit_rows`, `split_parts`, `split_conj`, `compound_rows`, `compound_place`, `lm_next_read`, `lmwalk_conj`, `cover_conj`, `iter_retry_rows`, `vm_ctx_forms`, `vm_rung_bit`, `vm_strat_bit`, `vm_prune_bit`, `vm_reseed_cal`, `LEAF`, `TUNE_TABLE`.
- **AS-IS, building the machine before any form is chosen:** `ctx_rows`, `decline_kinds`, `chk_resolve`, `prime_machine`, `acc_admit`, `build_kinds`, `lower_ops`, `rb_top_rows`, `pf_xdeny`, `unwind_rows`, `frame_receives`.
- **AS-IS, no states in them:** `entry_rows` and the 27 `pr_*` lists, `code_keep`, `fwd_sigs`, `callsite_rows`, `owned`, `art_rows`, `part_rows`, `wrap_rows`, `simd_rows`, `ns_reserved`, `find_derivs`, `pcrec_ks_kinds`, `meas_hdr_req`, `meas_formats`, `pcrec_deleg_sites`.
- **Kit sites (12):** EDGE and STAY are S6 and S7; VMSPAN and VMSTRIDE are the VM's loops, the same kit operation; PRE, OFS, VMRUN, PF, MLINE, N7, COVER, LMHIT: not touched.
- **Hit kinds (7):** a loop of a state uses `MF_H_ADVANCE`; the other six (ASSIGN, BOOL, ON_CAND, ON_DIFF, ON_MISS, RETURN): not touched.
