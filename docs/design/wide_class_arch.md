# Large non-ASCII classes on the character-stepped DFA: architecture note
STATUS: DRAFT (lane widearch, 2026-12-23; not reviewed)
FORM: full   (trigger: 11 existing decision sites touched (S1-S6, S8, S10, S11, S13, S17); mechanisms added: none new in kind, one declared table that exists only on paper today)
TREE: T = e7f76c7d2b6604e08e92d5bc28e5753b354b1945   REQUIREMENTS: D227, D134 + addendum 1, D129 item 4, D206 + addendum 3 (docs/dev/decisions.md @T); [WIDE-CLASS-STEP], [UCP-LOOKBUDGET], [SIZE-ISLANDS], [UCP] U4, [CLS-TREE], [DFA-TABLE-DIAL] (docs/dev/plan.md @T); docs/design/ucp_design.md §0.1, §3 @T; docs/design/cls_tree_design.md §3 @T; docs/design/ucp_measurements/u3_island_twin.md @T; docs/dev/lanes/wclass_evidence/ @T; docs/dev/reviews/2026-12-23-r321-dfawork-design.md @T   REGISTER READ: architecture.md register @T

**The question.** Where does "a class with a large non-ASCII part is matched by the character-stepped DFA; the byte
DFA for it only at `--tune=2`" live in today's code, and what must change shape first?

**The answer in short.**

1. Today the choice of a DFA's form (bytes or characters) is not a decision of its own. It is one boolean, a side
   effect of a row that says which ENGINES are possible. That row can say "must"; it cannot say "prefer". The table
   that could, T4 of `ucp_design.md` §0.1, was designed and never built.
2. Two small remodels land first and move no emitted byte: split the boolean into the two facts it carries (RM-1),
   and make the machine-form choice a declared table (RM-2).
3. The feature is then one preferred row in that table, plus one internal key that turns the row off. The dial, the
   size ladder and the tests each write that one key. Off means today's compile, whole.
4. The byte path stays: it serves `--tune=2`, every pattern the form cannot take, and the VM's DFA pre-filters. The
   feature deletes very little.

"Char-step" below is the caller-facing name of the form; the code's internal word is `island`.

Commands: `C-n` are listed with their counts under the site map. `GG P -- PATHS` is `git grep -nE P $T -- PATHS`.
PROBES are compiles, not timings. `today` is a compiler built from 5d64bafaa, whose product code equals T's (C-18).
`step` is the same commit plus `docs/dev/lanes/wclass_evidence/force_charstep.patch`. This note quotes no speed
that is not in a committed file.

## Goals served

- **Goal 1 (one home per question).** "In which form is this machine built?" gets one home (S1, S2). Today three
  readers infer it from a flag that also means something else.
- **Goal 2 (a shape states its inputs).** The engine table's mask covers what engines CAN do. A preference is outside
  that shape, so it gets its own table instead of a fourth meaning for the mask.
- **Goal 3 (seams, facts one way).** Selection decides, the driver builds, the emitter reads the built machine. No
  new back-flow; the way back uses the ladder's existing one (register row 6c, a noted deviation).
- **Goal 4 (remodels ride along).** Register row 54 is half carried by RM-2.
- **Traded against: the gate "no existing regex gets slower".** D227 trades it by name for `\p{L}`. The gate still
  holds for every pattern the line leaves alone; for those, byte-identical output is the proof.

**The three standing questions of docs/design.** (a) Measurement regime: counts and bytes here come from single
compiles; speed is the timing of 2026-12-24's to give. (b) Independent control: libpcre2 for answers, and the two
forms against each other (the key gives both from one compiler). (c) What moves if data is regenerated: a new Unicode
version moves which classes fall on which side of the line, so the line is recomputed from the class, never kept as a
list of names.

## Requirements read

- **D227** (the owner, 2026-12-23): "I pre approve a slowdown for \p{L}. If it is slower, then have it only use the
  dfa form at the fastest speed dial setting". It lifts D134 item 1 for these patterns. "No loss figure was given as a
  ceiling: an extreme one goes back to him."
- **D227, "The manager's reading, not ruled"**: every class with a large non-ASCII part, no ASCII class; a pattern the
  form cannot take keeps today's form. This note is shaped so that either half can change without a remodel.
- **D134 item 2 and addendum 1**: a MEASURED row for char-step against the VM hybrid is "due before the `island` row's
  mask changes". D227 does not lift this. It comes due here (S5).
- **D129 item 4**: the byte splice was dropped, "the island" named as the way to shrink the artifact. The proposal that
  brought a splice back (`wide-class-cure`, review r321) is withdrawn as a default-path need.
- **D206 + addendum 3**: the lookaround product keeps its 16,384-cell budget in every encoding; a follow-up for UCP is
  [UCP-LOOKBUDGET].
- **[DFA-TABLE-DIAL]** (the owner, 2026-12-21, on `\p{L}+`): "this should be an exception that only becomes a dfa cell
  on the highest speed dial. even then, if it busts the cache its debateable". D227 answers it for this class; the row's
  general half (any large table) stays open.

**Vocabulary** (each grepped at T): `A_WCLASS`, `A_CLASS`, `A_CTX`; `ENGM_DFA`, `ENGM_VM`; `island`, `island_route`,
`IslandVerdict`, `island_excls`; `char-step`, `CHAR_STEP`; `DK_ISL_*`, `ROUTE_ISLAND`; `fit_rungs[]`, `FitSets`;
`TUNE_TABLE`, `PcrecDenyWrite`, `PCREC_XAXIS`; `cand_rows[]`, `CAND_SLOT_LOCATE`; `PF_WHY_ISLAND`; `vm_wcls`, clskit;
`DELEG_SITE`, `MF_H_*`. Zero hits in `src/`: any name for T4 or its rows (`bytes-under-theta`, `island-forced`), and
any fact saying how large a class's non-ASCII part is. Both are new shapes.

**Rulings the vocabulary crosses.**

| ruling | disposition |
|---|---|
| D46 (every selection forceable and visible) | relied on: the key must be testable and the choice stamped |
| D80, D76/D94, D207 | relied on: spec in the same change; `abi` steps only if a stamp's name or value set moves (S15) |
| D103 (the dial's table is a pinned contract) | relied on: the `max-speed` cell is a ruled diff; D227 is the ruling, the timing its citation |
| D124, D185 (the engine is a derived stamp, one artifact) | relied on: the machine's form is a question beside the engine, not a third engine |
| D130 Q7 (θ proposed only after the hand twin, as a ruled diff) | crossed: the line is θ's successor; the design proposes it under D103 |
| D131, D138, D139 (the class kit's forms by dial) | no consequence: the VM's own choice stands |
| D135 (fast-or-fail over degrading rungs) | relied on: the way back is not a degrading rung (S6) |
| D158 (no optimization removes an answer) | relied on: the char-step DFA has no run-time budget to exhaust |
| D174 (names say what the caller sees) | relied on: "char-step" stays |
| D186 (a choice change is a row with per-regime evidence; exceptions are the owner's) | relied on: D227 is the exception, for the loss the timing reports |
| D195 + addendum 1 (a public deny where it can be slower) | relied on, see S7 |
| D212 addendum 1 (new optimizations held) | D227 is later and names this work; the build still needs its go |
| D213, D214, D218 (`&`: limits, package) | relied on: `&` keeps the byte form (S3) |
| D50, D53 (VM-internal islands, hybrid crossover) | no consequence: another "island" |
| D26, D111, D119, D151, D155, D159, D164, D178, D193, D203, D210, D220 | read by heading or in part; no consequence found |

**Already built or superseded.** The form itself, both directions, its find-all retry and its limits are shipped ([UCP]
U3). `cls_tree_design.md` §3.4's sketch (a byte DFA that leaves for one character, then resumes) is not what was built:
the whole machine steps characters. `ucp_design.md` T6 (the kit as the set test) was not built either (S12).

**REQ-OPEN.** Whether the ruling covers more than `\p{L}` (question `which-classes`); whether it reaches the VM's DFA
pre-filter (question `hybrid-prefilter`).

## Site map

| # | site | command | today | class | goal/rule |
|---|---|---|---|---|---|
| S1 | `analyses[]` row `island`, `forces_island`, `IslandVerdict` (select_engine.c) | C-4 | a row of a table whose results are ANDed as engine masks; the row removes the VM. No cell can say "prefer". The loop special-cases this row by function pointer to keep its result | CHAIN->TABLE | goal 1; Decisions are declared tables |
| S2 | `Ctx.island_route` (writer select_engine.c; readers in compile.c: `fit_sel1_eligible`, `irr_island`, the driver's lowering choice) | C-1 | one bool, two facts: "the machine steps characters" (the driver) and "the VM cannot host this pattern" (the ladder). True together today, not after this feature | WIDEN | A shape states the inputs it covers |
| S3 | the form's exclusions: `island_excls[]` (start anchor, lookaround product), captures and VM-only nodes (`island_refuse`), `&` (`span_refusals[]` row `island`, and an invariant in dfa.c) | C-4 | each REFUSES the compile, since a pattern on this route has no other form | WIDEN | same; A row checks its own contract |
| S4 | the form's limits: `PCREC_MAX_CHAR_STEP_SETS` 8, `PCREC_MAX_CHAR_STEP_ATOMS` 32 (limits.def), answered by `decline_kinds[]` in dfa.c; and `island_ascii_only` (nfa.c), which fails the compile by name instead of declining | C-5, C-6 | found while BUILDING, after selection. A decline becomes a refusal, because the VM retry is closed to this route | ROW (S6), and WIDEN for `island_ascii_only` | Refusals are a decision family |
| S5 | the choice between char-step and the VM hybrid | C-4 | never asked: auto takes the DFA whenever the mask allows it | ROW in S1's table | D134 item 2 |
| S6 | the size ladder `fit_rungs[]` (compile.c) | C-13 | row `decline-product` already has the needed shape: an optional DFA form crossed a limit, so compile again with that form denied; not degrading, first among the declines | ROW | One table per slot |
| S7 | the internal deny word: `PCREC_XAXIS` rows (axes.def), `PcrecDenyWrite` | C-9, C-13 | 21 internal keys, each with a test lever; one record type shared by the dial and the ladder. No key for this form | ROW | goal 1; D195 |
| S8 | the dial, `TUNE_TABLE` (tune.c), column `.deny` | C-13 | `min-size` denies one internal key this way; `max-speed` differs from `speed` in no cell | ROW | D103 |
| S9 | `pcrec_island_node` / `_needed` (nfa.c) | C-2 | "this context set has a character above one byte": the CAPABILITY fact | AS-IS: it must keep meaning "no byte form exists"; the timing patch widens it, which also turns every wide class beside `&` into a refusal | One question, one primitive |
| S10 | the size of a class's non-ASCII part | none: no such fact | nothing states it. The choice is made before `pcrec_lower_enc` runs (C-14), so a byte-state count does not exist yet at that point; the class's code-point intervals do | NEW-SEAM (a fact; writer src/facts, reader S1's table) | goal 2 |
| S11 | the driver's build block (compile.c, `const bool island = cx.island_route`) | C-1, C-3 | picks the character lowering for the forward and reverse machines; no anchored machine, no collapse, no scan edges, no landmark walk | AS-IS after RM-1: it reads the form | A decision is read from its record |
| S12 | the walk's set test: `<prefix>_isl_seg`, a binary search (emit_dfa.c) | C-16 | the VM asks the same question ("which sets hold this character?") through clskit, which has faster forms by dial position | SHARED; not needed first: proposed register row P-1 | One question, one primitive |
| S13 | the search: LOCATE row `char-step` in `cand_rows[]` | C-3 | asks no pre-filter, no start skip and no window; it answers presence itself, so the required-byte check in front reads "dominated" and is not emitted | ROW cells, CONDITIONAL on the design adding a front | Act through the row |
| S14 | match-here: FINISH row `search-filter` | C-3 | char-step artifacts have no anchored machine, so `rx_match` runs the whole search and rejects a later start (`match_api.md` §3.2¶6) | ROW (`verify-at` needs an anchored char-step machine), CONDITIONAL on the design | same |
| S15 | stamps: `DFA_SCAN "char-step"`, `DFA_MATCH`, `ENGINE_SEL`, `REQ_WHY` | C-10 | no stamp says the form was tried and declined; the product's twin is `ENGINE_SEL "declined-lookaround-dfa"` | ROW in the engine-route list if the design wants one (a new stamp value steps `abi`, D207) | D46 |
| S16 | the byte-walk facts on a char-step machine (kset.c `PF_WHY_ISLAND`, known.c) | C-12 | decline by name | AS-IS: they already answer for the machine they are given | - |
| S17 | wording: `island_refuse`, `span_refusals[]`, `ir_refusals[]`, the `ROUTE_ISLAND` advice | C-11, C-6 | every text says "word boundary over the Unicode word set" and advises `(?aW)`. False for `\p{L}`, seen in PROBE 7 | AS-IS for the forced row; the preferred row must never reach the refusals; `ir_refusals[]` needs its own row | Refusals are a decision family |
| S18 | the VM's own wide-class test, `vm_wcls_bytes` / `vm_wcls` (emit_vm.c) | C-8 | decodes once and asks clskit, except for a one-character set, under `-fno-cls-kit`, or with no decoder. It has no "large" threshold | AS-IS: the VM already does not use bytes here | - |
| S19 | the class's byte child, built by lower_enc.c and read by many passes | C-7 | exists for every wide class whichever form is chosen | AS-IS: still needed (see What is deleted) | - |
| S20 | the kit seam: 12 `DELEG_SITE` rows | C-17 | the char-step walk has no delegated site | not touched. A front for S13 would use the existing rows PRE, PF or OFS, stating facts as today | Across the kit boundary, send facts |

**Commands at T** (hits include comments): C-1 `GG 'island_route' -- src`: 11. C-2 `GG
'pcrec_island_node|pcrec_island_needed' -- src`: 11. C-3 `GG '(\.|->)island\b' -- src`: 49. C-4 `GG
'forces_island|island_excls|IslandVerdict|island_refuse' -- src`: 16. C-5 `GG 'PCREC_MAX_CHAR_STEP_(SETS|ATOMS)' --
src`: 13. C-6 `GG 'DK_ISL_(SETS|ATOMS)|ROUTE_ISLAND|ADVICE_ISLAND' -- src`: 13. C-7 `GG 'A_WCLASS' -- src`: 130. C-8
`GG 'vm_wcls_bytes|vm_wcls\(|pcrec_clskit_select\(' -- src`: 16. C-9 `GG '^PCREC_XAXIS\(' -- src/core/axes.def`: 21.
C-10 `GG 'char-step|character-stepped|CHAR_STEP' -- docs/spec`: 20. C-11 `GG '\(\?aW\)' -- src docs/spec`: 19. C-12
`GG 'PF_WHY_ISLAND' -- src`: 4. C-13 `GG 'PcrecDenyWrite|xdeny_or' -- src`: 10. C-14 `GG
'pcrec_select_engine\(&cx|pcrec_lower_enc\(&cx' -- src/core/compile.c`: 2, selection first. C-15 `git grep -lE
'char-step|char_step|CHAR_STEP' $T -- tests`: 19 files. C-16 `GG '_isl_seg' -- src/gen/emit_dfa.c`: 3. C-17 `GG
'^DELEG_SITE\(' -- src/gen/memfn_sites.def`: 12. C-18 `git log 5d64bafaa..$T -- src cli lib memfn/src shared`: empty.

**PROBES** (`-e utf8 --features all`; emitted bytes with default comments).

| # | pattern | today | step |
|---|---|---|---|
| 1 | `\p{L}+` | byte DFA, 815,910; a byte DFA at every dial position | 31,206; no pre-filter; match-here `search-filter` (today `unwrapped`) |
| 2 | `\w+` with `--ucp` | byte DFA, 613,395 | 36,338 |
| 3 | `\p{L}{2,30}@` | VM with a collapsed DFA pre-filter, 761,498 (over 20,833 states) | 34,072 |
| 4 | `x\p{L}+y` | 472,209, required byte tested in front | 31,885, not tested ("dominated") |
| 5 | `^\p{L}+`; `(\p{L}+)x`; `(?>\p{L}+)x`; `\p{L}+(?=ab)` | all compile (attempt DFA; VM; VM; VM with a byte-DFA pre-filter, 559,369) | all refused |
| 6 | nine script classes in a row | compiles, 960,814 | refused: more than 8 sets |
| 7 | `(?:\p{L}+)&(?:.*ing)` (`bool-ops` on); `\p{L}+` with `--engine=vm` | both compile | both refused, with the word-boundary text |
| 8 | `\p{L}{2,30}@` with `--engine=dfa`, at `--tune=0` and `2` | refused at both | compiles at both |
| 9 | `[^a]+b`, `[α-ω]+`, `\p{Nd}+` | 26,387; 20,718; 67,419 | 17,763; 17,412; 18,828: the patch has no line, so small ones move too |

Three things these show. The patch is an instrument, not a draft of the build: rows 5-7 are what a preference without
a way back does. In row 9, `[^a]` holds ALL of non-ASCII and is cheap in bytes, so "large" cannot mean "many
characters". And row 8 is a trap for the dial, taken up under "What the design step must decide", item 5.

## Who answers for each limit

Today every limit answers with a refusal. For the preferred row each must answer "today's form":

| limit | known when | answered today by | must be answered by |
|---|---|---|---|
| start anchor, lookaround product, `&` | at selection | `island_excls[]`, `span_refusals[]` | the preferred row's own condition |
| captures, other VM-only constructs, `--engine=vm` | after all `analyses[]` rows are ANDed | `island_refuse` | the preferred row's condition: the DFA must already be possible, so the form is decided AFTER the engine mask, not inside it |
| 8 sets, 32 atoms | while building | `decline_kinds[]`, then a refusal | the ladder row (S6); or a count at selection, the design's choice |
| states, table entries, subset budget, NFA size, emitted size | while building or emitting | the same | the ladder row |
| byte class over bytes >= 0x80 (`island_ascii_only`) | while lowering | a named failure the ladder does not see | the row's condition or a real decline |

For the FORCED row (a Unicode `\b`, which has no byte form) every refusal stays exactly as it is.

## Register rows looked up

Searches: the register at T for `island|char-step|select_engine|tune\.c|nfa\.c|dfa\.c|compile\.c|axes|deny|prefilter`;
the stream roadmap §1.

| register row | why it matches | disposition |
|---|---|---|
| 54 (a recorded-value column for `EngineAnalysis`) | S1: the loop's `== forces_island` test and `IslandVerdict` | JOINS RM-2: the form table is a second reader of the island row's result, so the result goes through the declared column. Whether the `captures` half moves with it is the design's |
| 3 (refusal table) | S17: `island_refuse` | not carried: its texts stay for the forced row, and the feature adds no refusal arm |
| 2, and roadmap A-VERDICT (engine identity) | S1 | not carried: the feature adds no engine test; RM-1 removes a proxy for one |
| 1 (start-table rows act), 21 (where a search resumes) | S13, S14 | not carried: rides a front or an anchored machine, if the design takes one |
| 6a, 6b, H-FLAGS (one writer per field) | S2 | RM-1 names writer and readers of the two fields; the rest stays |
| 6c (NOTED: the ladder re-plans on emitted size), H-LADDER | S6 | not carried: one more row of the existing kind. Char-step output is small, so its limits are nearly all met before emission |
| 15 (internal deny word) | S7 | its mechanism has landed ([FLAG-DEMOTE], D195 addendum 1). The register still says "riding": drift, for the manager |
| 19, 46 (first-row walker, reach) | RM-2 is "the next new declared table" | 19: use `PCREC_FIRST_ROW`; 46: a kit-side row, not carried |
| 22 (asking cadence), A-ISL (VM islands) | word match only | none |

**Rows PROPOSED.**

- **P-1.** Remodel: one way to ask "which of these sets hold this character?" for the VM and the char-step walk.
  Shape: One question, one primitive. Where: `_isl_seg` (emit_dfa.c) and `vm_wcls` / clskit. Event: tonight's timing
  showing a loss the set test accounts for, or the next change to either. Size, gate: M, program-only. Deletes: the
  private binary search, or its status as the only form.
- **P-2.** Remodel: the byte form's other users decide "large class, so not bytes" from the same fact (S10): the VM's
  DFA pre-filter, the attempt machine for `^`. Shape: Notice siblings. Event: the owner's answer to
  `hybrid-prefilter`, or [UCP-LOOKBUDGET] opening. Size: M. Deletes: byte tables for wide classes outside `--tune=2`.

**Noted deviations on touched sites:** 6c only. None proposed.

## Remodels that land first

**RM-1. Split `Ctx.island_route` into the form and the VM's exclusion.** One field says the machine steps characters
(readers: the driver, `irr_island`). The other says no VM artifact can host the pattern (reader:
`fit_sel1_eligible`). Both are true together until the feature lands.
- Gate: no-mover, byte identity. Size S. Separable: yes, it only names two facts.
- Binds: S3032, S3802, S5086 (sabotages on the readers), tests/core's exclusion rows, tests/codegen/run_ir_listing.sh.
- Hazard: a reader left on the wrong half is silent until the feature lands. The unit lists each reader with its
  question.
- Deletes: the double meaning, and the `fit_sel1_eligible` comment that infers one fact from the other.

**RM-2. The machine-form choice as a declared table.** T4 built with the rows that are true today: `forced` (a context
set has no byte form) and `bytes`. It is asked once, after the engine mask is final. The engine table keeps its row,
which states an engine fact ("the VM cannot read this set"), and records its result through register row 54's column;
the `forced` row reads that record and does not ask again. `island_excls[]` stays the one list of what the form cannot
take, read by whichever row needs it.
- Gate: no-mover, byte identity over the corpus. Size S to M. Separable: yes, two rows give today's answers.
- Binds: S3035, S3685, S4006 (select_engine.c); tests/ucp; the refusal texts in tests/reject.
- Speed gate: byte identity, no cell touched.
- Deletes: the loop's function-pointer test for this row (half of register row 54), and the driver's reading of an
  engine verdict as a machine form.
- Rule: T4's `decline` row is not built. "No DFA form" stays the engine table's answer.

Not a unit: the exclusions as conditions (S3) and the ladder row (S6) are the feature's own.

**A shape to refuse.** Widening `pcrec_island_node`, as the timing patch does. It turns a preference into a
capability, and every limit above into a refusal of a pattern that compiles today.

## The general form and its siblings

**General form.** "Given that the DFA runs this pattern, in which form is its machine built?": a first-match table
with a condition per row, a key per optional row, and a last row that always applies. This feature adds the row
`preferred`: a consuming class whose non-ASCII part is large, nothing in the pattern the form lacks, key not set.

**The way back is one key with three writers.**

| writer | when | mechanism that exists |
|---|---|---|
| the dial | `--tune=2` | `TUNE_TABLE`'s `.deny` cell (S8) |
| the ladder | the build crossed a limit | a row shaped like `decline-product` (S6) |
| a test, and perhaps a caller | on request | an `axes.def` row (S7) |

The key turns off `preferred` only, never `forced`: with it set, `\bab` under `--ucp` must still compile to char-step.
Off must mean today's compile entirely, so the retry carries nothing from the failed attempt; the ladder's
first-overflow latches (`dfa_disabled`, the collapse reason, the NFA-cap figure) are what could leak.

**Siblings in the tree.** The lookaround product (`pcrec_look_rows`, `decline-product`): an optional DFA form with a
budget and a way back, the model for this one. clskit's `ROWS`: a class's form chosen by dial. `pf_admits[]`: whether
a pre-filter is built.

**Planned rows shown to fit.** [UCP] U4 (the VM reads the Unicode word set): `forced` loses its VM exclusion and only
RM-1's second fact changes. [DFA-TABLE-DIAL]: a condition on table size for a class that is not wide needs a figure
known only after the build, so it fits the ladder, not this table. [UCP-LOOKBUDGET]: a lookaround product on a
char-step machine removes one row of `island_excls[]`.

**Unlocks, each with its trigger.**

- Minimized char-step machines (they are not minimized today). Trigger: a state count over the utf8 corpus.
- An anchored char-step machine: a fast `rx_match`, and `^`. Trigger: the design's match-here figure (item 4).
- A char-step machine as the VM's pre-filter. Trigger: `hybrid-prefilter` answered "reach it too".
- A lookaround product on characters. Trigger: [UCP-LOOKBUDGET].
- [LOCATE-CHARSTEP-ROW]: the axes listing omits this choice. It stops being a corner case here, so it should land
  with the feature or before it.

## Seams

| seam | writer | readers | facts down | facts up | direction | text round trip |
|---|---|---|---|---|---|---|
| the class-size fact (S10) | src/facts | the form table | size of the non-ASCII part, in the design's unit | none | facts to opt | yes, a number |
| form decision to driver | select_engine.c | compile.c | the form; whether a VM can host | none | opt to core driver, as today | yes, two tokens |
| driver to emitter | dfa.c (`Dfa.island`) | emit_dfa.c, kset.c, known.c | the built machine | none | unchanged | n/a |
| ladder to selection | `fit_rungs[]` | the form table, through the attempt's key set | the key | none | the existing retry | yes |
| the kit | - | - | none new | none | not touched | - |

## What is deleted

- RM-1, RM-2: as listed with each.
- The feature: nothing in the byte path.

**What of the byte DFA's wide-class path is left only for `--tune=2`: the search and match-here machines of patterns
the form could have taken, and nothing else.** The code stays live at every setting, because:

- the fallback patterns (start anchor, captures' pre-filters, lookaround products, `&`, over 8 sets) build byte
  machines over the same classes;
- C-7's passes read the class's byte child whatever the form;
- small classes such as `[α-ω]` stay bytes.

So K67 and K200 (slow compiles over wide classes) are cured only for patterns that take the new form. On the others
they stand, and a pattern that declines late pays for the char-step attempt first. A byte-side compile cure would
serve exactly those patterns, and `--tune=2`.

## What the design step must decide

1. **Where "large" begins** (S10): the unit (intervals, byte states, table bytes) and the number. It must be computable
   before lowering, or the choice moves after it. It must leave `[^a]`, `.`, `é` and ASCII classes alone. Per pattern,
   not per class: one machine has one form.
2. **The row against the VM** (S5): D134's measured row. Where today's answer is a VM hybrid (PROBE 3), D227's words
   about the byte DFA do not settle it. The timing's VM-only arm is the first evidence.
3. **Checked early or late** (S4): count sets and atoms at selection, or meet the limits in the build and retry. Every
   distinct non-ASCII literal character counts as a set, so ordinary non-Latin text around a class comes near 8. The
   retry's compile cost is part of the answer.
4. **Match-here** (S14). D227 was asked about matching in general; tonight's timing covers find-all only. A
   failing `rx_match` that stops at once today would scan on. The design brings a figure, an anchored machine, or a
   narrower condition.
5. **The dial and the refusal set** (S8). `tuning.md` §5.5¶1 says no dial position may move what is refused. In PROBE 8
   the byte form is refused under `--engine=dfa` where char-step compiles. With the key set at `--tune=2`, that
   pattern compiles at 0 and is refused at 2. Either the ladder also works the other way at `--tune=2` (the byte form
   crossed a limit, so take char-step), or the spec sentence changes.
6. **A front for the search** (S13): whether the required-byte check, or a skip to the first possible start, runs
   before the walk. The hand twin lost 80 times on CJK text without that check (`u3_island_twin.md`), and PROBE 4
   shows today's artifact losing it.
7. **What the timing does and does not say.** It prints for the owner every cell over 4 times slower than today. D227's quoted 1.2-1.65 came from a hand twin whose stop and set test
   differ from the shipped walk's. Tonight's run times the shipped walk. The two figures are not one series.
   Improving the walk (S12) is a choice after the number, not before.
8. **Stamps and listing** (S15): whether a declined attempt is named, and the `abi` step if so. How `--emit-ir`
   answers: today's text for this route is false for `\p{L}`, and the VM can list it.
9. **A public off switch.** D195's rule says a mechanism that can be slower keeps a public deny; 26 bits are free.
   `--tune=2` is already one switch, but it moves other cells too.
10. **Checks to re-aim.** tests/ucp/run_charstep_tests.sh pins who takes this route. Tests that use `\p{L}` to reach
    the byte DFA, its size ladder or its pre-filters stop reaching them and need the key. The 13 sabotages S3030 to
    S3035, S3685, S3802, S3896, S4006, S4538, S4926 and S5086 anchor in the files touched. The files of C-15 are the
    start of that list, not all of it.
11. **Spec places** that state today's rule: `cli.md` §1.9¶7, §2.10¶1; `facts_listing.md` §4.1.2¶12, §4.1.3¶3;
    `limits.md` §3.3.3¶1, §3.3.4¶3, §3.3.4a¶1, §3.8¶2, §3.9¶3a-¶4; `match_api.md` §3.2¶6, the `scan` member's row, the
    `"char-step"` and `"reverse-pass"` rows, §9.5¶2a; `tuning.md` §2.11¶8, §2.32¶5, §2.55¶2, §5.4 (a new row, and
    ¶4's "`+2` differs from `+1` only on λ's row"), §5.5¶1.

## Open questions for the owner

The answered lists in owner.md, D134, D195, D206, D212 and D227 were searched first. Neither question below is
answered there. Two others were dropped as answered: the off switch (D195's rule) and an extreme loss (D227: "goes
back to him", with a figure).

- **`which-classes`.** Your ruling names `\p{L}`. Does it cover every class with a large non-ASCII part, such as
  `\p{Lu}`, or `\w` with Unicode rules on? TODAY: `\w+` under `--ucp` is a byte DFA of 613,395 emitted bytes; the
  stepped form is 36,338 (run). WHY IT MATTERS: it sets the condition of the one new row, not its shape. LEANING: yes,
  the manager's reading; a rule by name would leave `\w` with the same problem.
- **`hybrid-prefilter`.** Some patterns run on the VM with a DFA in front that skips to likely starts. That DFA is
  also a byte DFA over the class. Does "only at the fastest setting" apply to it too? TODAY: `\p{L}+(?=ab)` is a VM
  with such a DFA, 559,369 emitted bytes (run); the stepped form cannot take the pattern. WHY IT MATTERS: if yes,
  these patterns either lose the skip or need a stepped pre-filter, a larger build. LEANING: no for now, today's form
  stays, as the manager's reading has it; proposed register row P-2 carries it.

## Appendix: census of declared tables

Command: `git grep -nE '^[[:space:]]*(static |extern )*const [A-Za-z_][A-Za-z_0-9 ]*[ *]+(const )?[A-Za-z_0-9]+\[[^]]*\]( |=|$|\[)' $T -- src cli lib memfn/src ':!*.md'`:
536 hits, a floor (it reads one line at a time). Classed against the general form, "a first-match choice of an
optional form with a key and a way back":

| class | tables |
|---|---|
| the form's own home | none built; T4 on paper |
| same question, other scope | `pcrec_look_rows` (ctxnode.c), `ROWS`/`TAB_ROWS` (clskit.c), `pf_admits[]` (select_engine.c), `dfa_reprs[]`, `dfa_views[]`, `dfa_edges[]`, `revend_forms[]` (emit_dfa.c: the EMITTED form of a machine already built), `vm_ctx_forms[]` |
| read or extended by this feature | `analyses[]`, `island_excls[]`, `span_refusals[]`, `fit_rungs[]`, `pcrec_xaxis_rows[]`, `TUNE_TABLE`, `decline_kinds[]`, `cand_rows[]` |
| read, unchanged | `engine_answer_rows[]`, `esel_ends[]`, `pflw_rows[]`, `st_whys[]`, `build_kinds[]`, `ctx_rows[]`, `acc_admit[]`, `dfa_seeds[]`, `dfa_accs[]`, `cand_nodes[]`, `site_kinds[]`, `acc_value_kinds[]`, `cover_conj[]`, `iter_retry_rows[]`, `lower_ops[]`, `limit_reads[]`, `stamp_rows[]`, `AXIS_DESC[]` |
| other decisions, no contact | the remaining row tables of src/core (compound, frame, findings, measures, namespaces), src/facts, src/gen (entries, layout, targets, call sites, VM records), src/opt (`tree_rows[]`, `co_culprit_rows[]`), and all of memfn/src |
| data or text | Unicode, case and fold tables, the registry's construct rows, class bitmaps, encoding entry texts, dump word lists |

`DELEG_SITE`: 12 rows (PRE, OFS, VMRUN, PF, STAY, EDGE, VMSPAN, VMSTRIDE, MLINE, N7, COVER, LMHIT); all step bytes,
none touched. `MF_H_*`: 7 values (RETURN, ASSIGN, BOOL, ON_MISS, ON_DIFF, ON_CAND, ADVANCE); none touched.
