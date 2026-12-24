# Large non-ASCII classes on the character-stepped DFA: architecture note
STATUS: ACCEPTED (main, 2026-12-23; rev 3, lane widearch3, 2026-12-23: the listed text fixes of review r327, docs/dev/reviews/2026-12-23-r327-widearch2-arch.md on main, and D227 addendum 1)
FORM: full   (trigger: at least 14 existing decision sites touched (S1-S8, S11, S13-S15, S22, S23); mechanisms added: one declared table, the form table; one anchored stepped machine, S14)
TREE: T = e7f76c7d2b6604e08e92d5bc28e5753b354b1945   REQUIREMENTS: D227 + addendum 1 (on main, after T), D134 + addendum 1, D129 item 4, D130 (ucp_design.md §0.1's T4), D206 + addendum 3 (docs/dev/decisions.md @T); [WIDE-CLASS-STEP], [UCP-LOOKBUDGET], [SIZE-ISLANDS], [UCP] U4, [CLS-TREE], [DFA-TABLE-DIAL] (docs/dev/plan.md @T); docs/design/ucp_design.md §0.1, §3 @T; docs/design/eng_compose_arch.md (ACCEPTED) @T; docs/design/cls_tree_design.md §3 @T; docs/design/ucp_measurements/u3_island_twin.md @T; docs/dev/lanes/wclass_evidence/ @T   REGISTER READ: architecture.md register @T

**The question.** Where does "a class whose byte cost is over the dial position's line is matched by the
character-stepped DFA; at `--tune=2` no class is" (D227 + addendum 1) live in today's code, and what must change
shape first? "Large" below means over that line.

**The answer in short.**

1. Today the choice of a DFA's form (bytes or characters) is not a decision of its own. It is one boolean, a side
   effect of a row that says which ENGINES are possible. That row can say "must"; it cannot say "prefer".
2. Two small remodels land first and move no emitted byte: give each reader of the boolean the fact it asks about
   (RM-1), and make the form a declared table whose rows name the lowering record (RM-2).
3. The feature then adds optional rows to that table, one ladder row and one return to the start, each with its own
   internal key. Not rows: the class-cost fact (S10), a column of thresholds by dial position (S8), a real decline in
   place of a named failure (S4), a match-here that stops at the first failing character (S14), and a front on the
   stepped search (S13).
4. **The condition on the preferred row (the manager's ruling, r325; the owner was told, with `\p{L}+$` as the example, when he answered `which-classes`, and did not object).** It yields wherever today's form answers without reading the
   whole text; match-here must stop where today's does (S14), and a fast test must stand in front of the search where
   today has one (S13). Both are part of the feature: without them `\p{L}+` and `\p{L}{2,30}@`, D227's own examples,
   would keep today's form. Unit order: RM-1, RM-2, S14, the front, `preferred`.
5. The byte path stays: it serves classes under the line, every class at `--tune=2`, every pattern the form cannot
   take or yields, and the VM's DFA pre-filters. The feature deletes very little.

"Char-step" and "stepped" are the caller-facing name of the form; the code's internal word is `island`. Commands `C-n`,
the compile PROBES and the instruction counts GROWTH `G-n` are at the end. This note quotes no time.

## Goals served

- **Goal 1 (one home per question).** "In which form is this machine built?" gets one home. Today one flag and its
  copy on the machine have four readers, three of them asking something else (S2, S23).
- **Goal 2 (data behind its owner's accessors).** Four values cross files. The form is a field of `EngineFit`, written
  by the form table's walk and read by the driver and the ladder. "Can a VM host this pattern?" becomes one accessor
  over `EngineFit.engines`. The class-cost fact is asked through src/facts, like every fact; the threshold is a column of the dial's own table.
- **Goal 3 (seams, facts one way).** Selection decides, the driver builds, the emitter reads the built machine. The way
  back uses the ladder's existing back-flow (register row 6c, a noted deviation).
- **Goal 4 (remodels ride along).** RM-2 carries register row 54 whole.
- **Traded against: the gate "no existing regex gets slower".** D227 trades it for the classes its rule takes
  (addendum 1); a loss over 4 times still goes to the owner first. For every pattern the row leaves alone,
  byte-identical output is the proof.

**The three standing questions of docs/design** (all relevant). (a) Regime: bytes come from single compiles; the growth figures
are instructions per call on the dev box, on worst-case texts; speed is the timing of 2026-12-24's to give. (b) Control:
libpcre2 for answers, and the two forms against each other. (c) Regenerated data: a new Unicode version moves what
classes cost in bytes, so the cost is computed from the class, never kept as a list of names.

## Requirements read

- **D227** (the owner, 2026-12-23): "I pre approve a slowdown for \p{L}. If it is slower, then have it only use the
  dfa form at the fastest speed dial setting". RULING: stepped is the choice for `\p{L}`; "Where it is slower, the byte
  DFA is kept for `--tune=2` (`max-speed`) only". It lifts D134 item 1 for these patterns. "No loss figure was given as a ceiling: an
  extreme one goes back to him."
- **What he was answering** named `\p{L}{2,30}@` "ending as a VM with a DFA pre-check", and a cost of "1.35 to 2.8 times
  slower than the VM with its pre-check on mixed and CJK text". So for `\p{L}` the DEFAULT over the VM hybrid is ruled.
- **D227 addendum 1** (the owner, the same evening): yes in concept to more classes than `\p{L}`; no list of names, "a
  rule decides; it reads the class as compiled, after combination, negation, folding and `--ucp`". RULED direction: the
  threshold rises with the dial; `max-speed` steps no class, `speed` only the huge ones (like `\p{L}`, Unicode `\w`),
  `balanced` the large ones too (like `\p{Lu}`, `\p{P}`), the size positions the medium ones too. **The numbers are not
  ruled, and the measure is not.** The manager's PROPOSAL for the measure: the states of ONE character's minimal byte
  automaton, never the number of characters. Counted by hand (python's Unicode tables): four accented letters 2,
  not-`a` 8, Cyrillic 13, Greek 18, Han 20, digits 25, `\p{Lu}` 74, `\p{Ll}` 84, `\p{P}` 128, `\p{M}` 173, `\p{L}` 298,
  Unicode `\w` about 349. The thresholds come from a timing over classes of different cost.
- **D227's own entry:** a pattern the form cannot take keeps today's form.
- **r325, the manager's rulings:** the losses that grow with the text are not covered by D227 (the condition above).
  `--tune=2` is today's compile, whole, for every covered class, also where stepped is not slower and where today's form
  is a hybrid; this is the manager's reading of the owner, who named the setting. No dial position changes what is
  refused.
- **D134 item 2 and addendum 1:** a MEASURED row for stepped against the hybrid is still owed, as evidence and for the
  classes D227 does not name (since addendum 1 a rule decides, not a name). Its trigger is "U4 or the D134 timing measurement, whichever comes first"; the other
  clause ("before the `island` row's mask changes") does not fire, since that mask stays. This note reads the timing of
  2026-12-24 as that measurement: it times stepped, VM alone, and today's artifact, which for `\p{L}{2,30}@` is the
  hybrid. The method card (arm `cs`) is still UNMEASURED.
- **D129 item 4 and D139 item 2** rule the shape of the walk's set test: "decode, kit test — binary search / page table /
  bitmap as the dial picks", through the general class table and the emitter the VM uses (S12).
- **D206 + addendum 3:** the lookaround product keeps its 16,384-cell budget in every encoding; "perhaps we need one for
  \w and similar large classes" is [UCP-LOOKBUDGET].
- **[DFA-TABLE-DIAL]** (the owner, on `\p{L}+`): "this should be an exception that only becomes a dfa cell on the highest
  speed dial. even then, if it busts the cache its debateable. i wouldn't base any sizing on this one". Answered in part:
  D227 settles the first sentence for this class, not the cache one. The row's trigger, "the next change to engine
  selection", is met, but it stays its own: its rule reads the final table's bytes, known only after the build.

**Vocabulary** (each grepped at T): `A_WCLASS`, `A_CLASS`, `A_CTX`; `ENGM_DFA`, `ENGM_VM`, `EngineFit.engines`; `island`,
`island_route`, `IslandVerdict`, `island_excls`, `NfaLower`; `char-step`, `CHAR_STEP`; `DK_ISL_*`, `ROUTE_ISLAND`;
`fit_rungs[]`, `FitSets`, `fit_fired`; `TUNE_TABLE`, `PcrecDenyWrite`, `PCREC_XAXIS`; `cand_rows[]`, `CAND_SLOT_LOCATE`,
`end_seeded`; `end_pin`, `never_matches`; `PF_WHY_ISLAND`; `vm_wcls`, clskit; `DELEG_SITE`, `MF_H_*`. Comments name "T4
row 1" (C-21), but T4 is not built, and compile.c uses `T4` for another table (`st_whys[]`): the new one needs its own
name. No fact says what a class costs in bytes (S10).

**Rulings this note crosses.**

| ruling | disposition |
|---|---|
| D46 (every selection forceable and visible) | relied on: a key per optional row, the choice stamped |
| D80, D76/D94, D207 | relied on: spec in the same change; `abi` steps only if a stamp's name or value set moves (S15) |
| D103 (the dial's contract changes only by a ruled diff) | relied on: the byte DFA at `max-speed` is D227's; keeping the whole of today's compile there is the manager's reading (r325). The thresholds are a ruled column; `tuning.md` §5.5¶1 is kept |
| D109 (per-attempt state only) | relied on: a retry starts clean but for the declared survivors (S6) |
| D111, D119 items 4-5 | relied on: axes.def is the keys' one source; each mechanism has a deny, a sweep, a sabotage row with a reach witness, an independent revert |
| D124, D185 (the engine is a derived stamp) | relied on: the form is a question beside the engine, not a third engine |
| D129 item 4, D131, D138, D139 item 2 | crossed: they rule the set test the walk should use; the shipped one departs (S12) |
| D130 (T4 accepted; Q7: θ only after the twin, as a ruled diff) | crossed: "Differs from T4 as ruled" below |
| D135 item 2 (each rung classified, by measurement, in the spec) | relied on: precedent `decline-product`, "a declined optional move is no fallback of today's artifact"; the classification is the design's |
| D158, D174 | relied on: no run-time budget to exhaust; "char-step" stays |
| D164 (`rev-end`) | crossed: the stepped row would take its patterns; the condition stops that (S13) |
| D186, D212 | relied on: the exception to "a choice needs per-regime evidence" is D227's for the classes its rule takes (addendum 1); a narrowing made because of a loss is discussed with him first |
| D195 + addendum 1 | relied on: a public deny is owed (S7) |
| D212 addendum 1 (new optimizations held) | D227 is later and names this work; the build still needs its go |
| D213, D214, D218, D219 (`&`; "no specific limit") | relied on: `&` keeps the byte form (S3) and meets only the general limits |
| D50, D53 (another "island"), D26, D151, D155, D159, D178, D193, D203, D210, D220 | read by heading or in part; no consequence found |

**eng_compose_arch.md** (ACCEPTED) has a member row for this form: fallback "none: a capability route", lever "none: D46
gap". The feature changes both cells for the optional case, and the build updates that row. The owner's answer
`optional-spend-cap` = no (each optional attempt keeps its own budget) holds here.

**Already built or superseded.** The form, both directions, its find-all retry and its limits are shipped ([UCP] U3); it
steps characters throughout, unlike `cls_tree_design.md` §3.4's sketch.

**REQ-OPEN.** `hybrid-prefilter` (P-2), the one owner question left; `which-classes` is answered (D227 addendum 1).

## Site map

| # | site | command | today | class | goal/rule |
|---|---|---|---|---|---|
| S1 | `analyses[]` row `island`, `forces_island`, `IslandVerdict` (select_engine.c) | C-4 | a row of a table whose results are ANDed as engine masks; it removes the VM and cannot say "prefer". The loop special-cases it by function pointer to keep its result | CHAIN->TABLE (RM-2) | goal 1; Decisions are declared tables |
| S2 | `Ctx.island_route` | C-1 | one bool, two questions. The driver asks "does the machine step characters?". `fit_sel1_eligible` and `irr_island` ask "can no VM host this pattern?" | WIDEN (RM-1) | A shape states the inputs it covers |
| S3 | the form's exclusions | C-4 | in three places: `island_excls[]` (start anchor, lookaround product; its last row is the forced case's own answer), `span_refusals[]` row `island` (`&`), `island_refuse` (captures, VM-only nodes, `--engine=vm`). The encoding is stated nowhere. The walk sits behind the "is it needed" test | SHARED (RM-2) | One question, one primitive |
| S4 | the form's limits: 8 sets, 32 atoms (limits.def), answered by `decline_kinds[]`; and `island_ascii_only` (nfa.c), which fails the compile by name | C-5, C-6 | found while BUILDING; a decline becomes a refusal, since this route has no retry | ROW (S6); WIDEN for `island_ascii_only`, once a witness reaches it (PROBE 12 and the critics' tries do not) | Refusals are a decision family |
| S5 | stepped against the VM hybrid | C-4 | never asked. Where the hybrid is today's answer to a pattern the form can take, the LADDER made it after the byte DFA overflowed (PROBE 3), so no engine row ever sees it as an alternative | ROW of its own in the form table, if D134's measurement asks for one | D134 item 2 |
| S6 | the size ladder `fit_rungs[]` (compile.c) | C-13 | row `decline-product` has the shape needed for a declined optional form: compile again with it denied; not degrading, first among the declines | ROW for the declined stepped attempt; WIDEN for the rescue: it returns to the compile's entry state, which no `sets` cell can do. The late ladder's saved state (`LateLadder`) is the model and is shared, not copied | One table per slot |
| S7 | the internal deny word: `PCREC_XAXIS` rows, `PcrecDenyWrite` | C-9, C-13 | 21 internal keys, each with a test lever. A deny write ORs and never clears. No key for this form | ROW, two of them | goal 1; D195 |
| S8 | the dial | C-13 | `TUNE_TABLE` is the one home of what a position means; it has no column for this, and its `max-speed` row equals `speed` in every cell | WIDEN: one declared column, the threshold by `--tune` position, `max-speed` none. The `balanced` cell stays the sentinel and resolves to the site's own default, as tune.c's other columns do | D103; goal 1 |
| S9 | `pcrec_island_node` / `_needed` (nfa.c) | C-2 | "this context set has a character above one byte": the CAPABILITY fact | AS-IS: it must keep meaning "no byte form exists" | One question, one primitive |
| S10 | the byte cost of a class AS COMPILED (the unit proposed: states of one character's minimal byte automaton) | none | nothing states it, and NO function gives it today. The nearest is `pcrec_lower_boxes` (lower_enc.c:472): from the interval list alone, before any machine, it returns the byte-range sequences covering the set; counting the states of their minimal automaton is new code over that list (not written, not costed). The byte child is an alternation that shares no suffixes, so its size is not that count | NEW-SEAM (a fact; writer src/facts, reader the form table) | goal 2 |
| S11 | the driver's choice of lowering record (compile.c: `exact_lo`, three `island ?`) | C-1, C-19 | the form already HAS a record, `NfaLower` (erase, product, island), "THE ONE BUILDER"; the driver picks it by `?:`. An island build gets no anchored machine, no collapse, no scan edges, no landmark walk | WIDEN (RM-2): the table's row carries the record | A decision is read from its record |
| S12 | the walk's set test: `<prefix>_isl_seg`, a binary search (emit_dfa.c) | C-16 | a private form; D129 item 4 and D139 item 2 rule the kit's table and the VM's emitter for it | SHARED; not needed first: P-1 | One question, one primitive |
| S13 | the search: LOCATE row `char-step` in `cand_rows[]` | C-3, C-20 | FIRST, because "alone on its population". The feature ends that premise: the row would outrank `empty`, `rev-end`, `cover` and `landmark-walk`. It asks no pre-filter and no start skip, the required-byte check in front reads "dominated" and is not emitted, and `emit_island` refuses a pre-check by name (emit_dfa.c:16679), a site | ROW: order kept, population kept apart by `yields`; its front is REQUIRED where today has one, or the pattern yields | Act through the row |
| S14 | match-here: FINISH row `verify-at`, `build_anchored_dfa` | C-3 | a stepped artifact has no anchored machine, so `rx_match` runs the whole search and rejects a later start (`match_api.md` §3.2¶6). Today `\p{L}+` ("unwrapped") and `\p{L}{2,30}@` (the VM) stop at once; a DFA whose anchored machine the size ladder dropped does not (G-5 to G-8) | a new entry on an existing walk (`isl_forward`, as `emit_island_retry` uses it); `verify-at` AS-IS, it admits by `anchored_ok` alone. Four places change: the driver's island arm (compile.c:4131), the unconditional scan edge in `build_anchored_dfa` (compile.c:694), `pcrec_emit_dfa_anchored_match` (emit_dfa.c:17204), the island table pool (emit_dfa.c:16664) | same |
| S15 | stamps: `DFA_SCAN`, `DFA_MATCH`, `ENGINE_SEL`, `REQ_WHY` | C-10 | no stamp says the form was tried and declined. The twin, `"declined-lookaround-dfa"`, outranks the attribution walk through a cell the self-check allows ONE row to set | WIDEN if the design wants such a stamp: that rule, and the value set (`abi`, D207) | D46 |
| S16 | the byte-walk facts on a stepped machine (kset.c `PF_WHY_ISLAND`, known.c) | C-12 | decline by name | AS-IS: they answer for the machine they are given | - |
| S17 | wording: `island_refuse`, `span_refusals[]`, `ir_refusals[]`, the `ROUTE_ISLAND` advice | C-11, C-6 | every text says "word boundary over the Unicode word set" and advises `(?aW)`: true of the forced case only | AS-IS after RM-1: a preferred pattern falls to `irr_none`, whose text ("promises no capture slots and nothing in it needs the VM") stays true | Refusals are a decision family |
| S18 | the VM's own wide-class test, `vm_wcls_bytes` / `vm_wcls` (emit_vm.c) | C-8 | decodes once and asks clskit | AS-IS | - |
| S19 | the class's byte child, built by lower_enc.c and read by many passes | C-7 | exists for every wide class whichever form is chosen | AS-IS | - |
| S20 | the kit seam: 12 `DELEG_SITE` rows | C-17 | the stepped walk has no delegated site | AS-IS. The front of S13 uses rows PRE, PF or OFS, facts sent as today; no private copy | Across the kit boundary, send facts |
| S21 | the compound `split` (compound.c, conjuncts A4, A5) | C-20 | for `^a\|\p{L}$` the end-pinned part Q is a compile of its own. A5 needs Q's walk to start at the end; A4 refuses a part marked `degraded`, which any fired ladder row sets | AS-IS under the condition: Q's own compile yields, so it neither steps nor declines. Without it both conjuncts fail and P ships its plain attempt loop | Notice siblings |
| S22 | WHERE the form is asked | C-14 | today inside the mask loop, before `--engine=vm` is applied: that switch sets `fit.chosen` and never enters the mask. The facts the condition needs are sealed later still (E2, after the encoding lowering; of the two, `end_pin` only) | CHAIN->TABLE (RM-2): asked where the driver picks the record now, with "chosen is the DFA" as input | Decisions are declared tables |
| S23 | `decline_arrival`'s route (dfa.c) | C-6 | reads `Dfa.island`, the form, to answer "What else could run the pattern" | SHARED (RM-1) | One question, one primitive |

## Who answers for each limit

Today every limit answers with a refusal. For the preferred row each must answer "today's form":

| limit | known when | answered today by | must be answered by |
|---|---|---|---|
| start anchor, lookaround product, `&`, an encoding with no decoder | at selection | S3's three places | the exclusion accessor (RM-2) |
| captures, other VM-only constructs, `--engine=vm` | once `fit.chosen` is set | `island_refuse` | the table's input "chosen is the DFA" |
| 8 sets, 32 atoms, the context-set limits | while building | `decline_kinds[]`, then a refusal | the ladder row (S6); or a count when the table is asked, the design's choice. After RM-1 a preferred machine is on the `vm` route, where the 8-set and 32-atom limits have no text, and `decline_arrival` (dfa.c:449) fails before it records the decline. The feature records first, or counts early (item 5); `decline_refusal_check.c`'s audit moves with it |
| states, table entries, subset budget, NFA size, emitted size | while building or emitting | the same | the ladder row |
| `island_ascii_only` | while lowering | a named failure the ladder does not see | a real decline, if reachable |

An allocation failure is no limit and still ends the compile. For the FORCED row (a Unicode `\b`, no byte form) every
refusal stays exactly as it is.

## Remodels that land first

**RM-1. Each reader of `Ctx.island_route` gets the fact it asks about.** One field is added, the form (a member of
`EngineFit`, beside `chosen`). The other fact already has a home: `EngineFit.engines`, "which engines CAN compile this",
written once and read by nobody (C-22). Per reader, its question in its own words:

| reader | its question | reads after RM-1 |
|---|---|---|
| the driver | "both NFAs are ISLAND builds" | the form |
| `fit_sel1_eligible` | "the VM cannot read its set, so its over-limit refusal stands" | no VM in `engines`; this replaces the `span` term too, since `&` excludes the VM through the same mask |
| `irr_island` | "which the VM cannot read yet" | the same (`&` never reaches it: `sr_option` refuses `--emit-ir` first) |
| `decline_arrival` | "What else could run the pattern" | the same, its `span` test still first |

- Gate: no-mover, byte identity (below). Size S. Separable: yes. A variant built this way for the two ladder and listing
  readers was identical over 283 rows (r325, first-unit critic); the fourth reader was not in it.
- Binds: S5086, S4926 and S5087 go stale, one new edit each (S5086 deletes the `span` term); S3032; the row "F3" of
  tests/core/run_core_tests.sh, which pins `irr_island`'s text; tests/core/decline_refusal_check.c.
- Hazards: `engines` is zero until selection finishes, so an early failure would read "no VM"; the reader also tests that
  a job exists, as `fit_decline_dfa_applies` does. The NFA cap reports no island today and would now take the island
  route; its texts are its own on every route, so nothing moves.
- Deletes: the double meaning, the `span` term, the comment that infers one fact from the other.

**RM-2. The form as a declared table, its action the lowering record.** The rows true today: `forced` (a context set has
no byte form, and the DFA was chosen) gives `island`; the DFA as the engine gives `product`; the VM's pre-filter gives
`erase`. It is asked once, where the driver picks the record today: after `fit.chosen`, the encoding lowering and the E2
seal, before the first NFA. The collapse keeps its own table and its `erase`.
- `forced` reads the FACT, the node `pcrec_island_needed` found, recorded once and read by the engine row too. Read from
  the engine verdict instead, it would stop firing when U4 lets the VM read the set, though no byte form exists.
- The exclusions become one accessor, "the first exclusion that applies, or none", with rows for `&` and for an encoding
  without a decoder. No mover: `span_refuse` runs before `island_refuse`, and under `-e byte` no context set is above one
  byte. The last row of `island_excls[]`, the forced case's own answer, leaves the list.
- `island_refuse` stays where it is: an exclusion gives mask 0, and later would mean the "no engine" internal error.
- Register row 54 is taken whole (island and `captures`): the loop records a row's result by a declared column. This also
  drops the loop's `continue`, which keeps the island row's reason out of `why`; safe, because an island row that excludes
  the DFA has mask 0 and `island_refuse` fails before `why` is read.
- Gate: no-mover, byte identity. Size S to M. Separable: yes. r325's prototype was identical over 334 rows, but it asked
  the table inside selection and left the driver's `?:` alone; the place and the record cells here are not prototyped.
- Binds: S4022, S4428 and S4481 go stale (`analyses[]` rows gain a column; S4481 guards the pre-filter row); S3685,
  S3896 and S4006 need new edits if the exclusion rows lose their `mask`; S3035, S4954, S5104, S5105, S40, S4530,
  S3802; tests/core/first_row_check.py; the refusal texts in tests/reject and tests/axes/run_axes.sh; tests/ucp.
- The form is unset where no DFA scan is built and is not asked again when the never-match step changes `chosen`
  (compile.c:4189); a reader outside the build tests for both.
- Deletes: both function-pointer tests in the loop, `Ctx.island_route`, `exact_lo` and the three `island ?` record
  choices, and the reading of an engine verdict as a machine form.

**The gate, for both.** "Byte identity over the corpus" is empty for this route unless it says more: only an `-e utf8`
arm of scripts/emit_sweep.py reaches it, and refusals are compared only by its `stderr` and `emit-ir-auto` streams. The
gate names that arm and those streams, with floors above zero on `char-step` artifacts and on this route's refusals. The
speed gate is met by byte identity: no cell is touched.

**Not remodels.** S14 is the feature's first unit that moves bytes: after RM-1 and RM-2, before `preferred`, with its
own gate (answers against libpcre2, a match-here growth check, the `abi` question). It is separable and useful alone:
today's forced patterns (`\bab` under `--ucp`) would gain the fast `rx_match`, which moves their bytes. The front of
S13 is the second byte-moving unit, and `preferred` comes after both; a forced pattern gains the same front only as a
separate, later unit. The exclusions as conditions, S10's fact, the threshold column and the ladder work are the
feature's own.

**A shape to refuse.** Widening `pcrec_island_node`, as the timing patch does. It turns a preference into a capability,
and every limit above into a refusal of a pattern that compiles today.

## The general form and its siblings

**General form.** "Given the engine chosen, in which form is its machine lowered?": a first-match table with a condition
and a lowering record per row, a key per optional row, and last rows that always apply. With the feature:

| row | applies | form | key |
|---|---|---|---|
| `forced` | as RM-2 | stepped | none: no other form exists |
| `yields` | today's form must be kept: the condition below | today's | a test lever |
| `preferred` | the DFA was chosen, no exclusion, a consuming class's byte cost is over the threshold of the dial position (classes on both sides of it: item 1) | stepped | K-form; K-dial |
| the DFA; the VM's pre-filter | as RM-2 | today's | none |

A row `at-max-speed` is not needed: it folds into the threshold column, whose `max-speed` cell is "none", so
`preferred` never holds there. `yields` holds the ruled condition only, and a test can turn it off. D134's row, if the
measurement asks for one, is its own row between `yields` and `preferred`, with its own key: its alternative, the
hybrid, is what today's form becomes when the byte DFA overflows. Once U4 lands, the choice between a stepped DFA and
the VM for a FORCED pattern is an engine choice and belongs at selection's "auto: prefer the DFA".

**The condition (ruled): what `yields`, or a front, must catch.** Growth is in the G table.

| today's form | why the stepped form loses | what says so when the table is asked |
|---|---|---|
| `rev-end`, on a DFA, on a VM hybrid's pre-filter (`\p{L}{2,30}$`), or in a compound's part | it walks back from the end and its work follows the match | the `end_pin` fact (E2): known |
| `empty`: no text can match (`\p{L}+$a`) | nothing is read today. Not in the ruling's list; added by its principle | its proof (`never_matches`) reads the built machines and refuses to be asked before they are final (kset.c:704): NOT known. As for `landmark-walk`, the design finds a predictor on the tree or yields on a wider test. Another way it may weigh: `empty` above `char-step` in `cand_rows[]` (not run; it moves the bytes of a forced pattern that matches nothing) |
| `landmark-walk` (`\p{Nd}+:`) | the kit's search finds the landmark; both forms read the text, at about 0.1 against 16 instructions a byte | its admission reads built machines: NOT known; the design finds a predictor |
| `cover` | the same kind | the same; no wide-class witness found |
| match-here that stops at once | the stepped one scans to the next match | S14 removes the case; without S14, not known: whether today's anchored machine survives the size ladder |
| a required byte or run tested in front (`\p{L}{2,30}@`, `\p{L}+@`) | a text without it is passed at about 0.1 instructions a byte, stepped reads it at 16 | known when asked. Not a yield: the front is part of the feature (S13) |
| a skip to the next possible start (`x\p{L}+`) | a text without it is passed at about 0.1 instructions a byte, stepped reads it at 16 | whether it is chosen is NOT known. The design adds the front or the row yields, whichever is smaller, and says which patterns yield |

Without S14 the row could take only patterns whose match-here already scans today, such as `\p{L}\d` and `\p{L}+\s`. Where
neither the yield, S14 nor the front holds, the pattern keeps today's form or goes to the owner with its figure.

**The way back.**

- **K-form** denies `preferred` only, never `forced`. Writers: the ladder row (a stepped build crossed a limit) and the
  caller or a test. "Off" must equal a compile with the key set from the start. What survives an attempt today is
  `fit_fired`, `find_union`, `meas_union` and `raise_any` (C-23): the first marks a compound's part `degraded` and drives
  notes, the next two are printed in stamps, and `raise_any` chooses the advice of a last refusal, a declined attempt's
  included. The three latches rev 1 named do not leak on a row of this shape.
- **K-dial** makes `preferred` read the column's lowest threshold instead of the position's. Writers: the return to the
  start, and a test. It is asked after the late ladder has also failed; if the stepped attempt fails too, the compile
  ends with today's own refusal. This keeps `tuning.md` §5.5¶1 true: no position may refuse what another accepts.
  `\p{L}{2,30}@` under `--engine=dfa` is refused today; stepped, it compiles (PROBE 8). Without the return it would be
  refused wherever the threshold keeps today's form (`--tune=2` for any class, higher positions for smaller ones) and
  nowhere else. So a position keeps today's compile wherever today compiles. One key could not do this: a deny write
  never clears, so what the dial set the ladder could not undo.
- The ladder row also owes `fit_seq_legal[]` pairs (`decline-product` has 16 there) and an arm in two `FitAct`
  switches; it and the return to the start each owe a term in `COMPILE_MAX_ATTEMPTS`' hand formula.

**Differs from T4 as ruled (D130), and why.**

| T4 | here | reason |
|---|---|---|
| the dial is a number θ in a predicate, per position | one column of thresholds by position, `max-speed` none | D227 addendum 1 ruled the direction; no number is measured |
| unit: "summed byte-automaton states" | one character's minimal byte automaton, per class (the manager's proposal) | not ruled; nothing counts either today (S10) |
| two levers: `-fno-cls-bytes`, `-fno-cls-island` | two keys, K-dial and K-form | the same pair; spelling follows D195 |
| `-fno-cls-island` also denies row 1 | K-form never touches `forced` | denying it could only refuse the pattern |
| row `decline`: "no DFA form" | not built | the engine table already answers it |
| no row for a walk that reads less than the text | `yields` | r325's ruling; `rev-end` came after T4 |

**Siblings in the tree.** The lookaround product (`pcrec_look_rows`, `decline-product`), an optional DFA form with a
budget and a way back, is the model; clskit's `ROWS`; `pf_admits[]`; the compound, a client of a part's walk (S21).

**Planned rows shown to fit.** [UCP] U4 (the VM reads the Unicode word set): the engine row's mask gains the VM, all three
"can a VM host this" readers follow it, and `forced` still fires because it reads the fact. [UCP-LOOKBUDGET]: a
lookaround product on a stepped machine is a new `NfaLower` record (today's island record erases lookarounds, and an
invariant in dfa.c refuses a checker there) as well as one exclusion fewer.

**Unlocks, each with its trigger.** Minimized stepped machines (they are not minimized today): a state count over the utf8
corpus. A start anchor on the form (`^\p{L}+`): S14 landing. A stepped machine as the VM's pre-filter: `hybrid-prefilter`
answered "reach it too". [LOCATE-CHARSTEP-ROW] (the axes listing omits this choice): it stops being a corner case here, so
it lands with the feature or before it.

## Register rows looked up

Searches: the register at T for `island|char-step|select_engine|tune\.c|nfa\.c|dfa\.c|compile\.c|axes|deny|prefilter`; the
stream roadmap §1 and its "Ride-along triggers" lines.

| register row | why it matches | disposition |
|---|---|---|
| 54 (a recorded-value column for `EngineAnalysis`) | S1's loop | RIDES FIRST, in RM-2, both halves |
| 3 (refusal table) | S17: `island_refuse` | not carried: its texts stay for the forced row, no refusal arm is added |
| 2, and roadmap A-VERDICT (engine identity) | S1, S22 | not carried: the table takes `chosen` as an input; RM-1 removes a proxy for an engine test |
| 1 (start-table rows act), 21 (where a search resumes) | S13, S14 | not carried by RM-1 or RM-2; the front of S13 is where they could ride, and the design says |
| 6a, 6b, H-FLAGS (one writer per field) | S2 | RM-1 names writer and readers of the form and of `engines`; the rest stays |
| 6c (NOTED: the ladder re-plans on emitted size) | S6 | not carried: one more row of the existing kind and one return to the start; stepped output is small, so its limits are nearly all met before emission |
| roadmap H-LADDER, trigger "Any new droppable row" | S6 fires it | JOINS the feature for its owner step (S): name the owner, declare the append shape. The derived end state is not carried: it waits on A-READS |
| roadmap H-ABI, trigger "Every byte-moving change" | the feature moves bytes | JOINS the feature only if `abi` steps (S15); not carried by RM-1 or RM-2 |
| eng_compose_arch.md PR-K (one accessor for the form's three spellings) | RM-1 touches `Ctx.island_route` and one read of `Dfa.island` | not carried: its event is a reader that must tell two islands apart, and this feature builds the same machine. RM-2 removes the first spelling |
| 15 (internal deny word) | S7 | landed; closed on main after T |
| 19, 46 (first-row walker, reach) | RM-2 is the next declared table | 19: use `PCREC_FIRST_ROW`; 46: a kit-side row, not carried |
| 22 (asking cadence), A-ISL (VM islands) | word match only | none |

**Rows PROPOSED.**

- **P-1.** Remodel: the stepped walk's set test goes through the general class table and the VM's emitter, as D129 item 4
  and D139 item 2 rule. Shape: One question, one primitive. Where: `_isl_seg` (emit_dfa.c); clskit `ROWS` gains a site.
  Event: the timing showing a loss the set test accounts for, or the next change to either. Size M. Gate: program-only,
  answers identical, timed. Deletes: the private binary search.
- **P-2.** Remodel: the byte form's other users decide "large class, so not bytes" from S10's fact. Shape: Notice
  siblings. Where: `prefilter_decision` (select_engine.c) for the VM's pre-filter; the attempt machine's build in
  compile.c for `^`. Event: for the pre-filter, the owner's answer to `hybrid-prefilter`; for `^`, S14 landing or [UCP-LOOKBUDGET] opening. Size M. Gate:
  answer-identical, timed on the patterns it moves. Deletes: byte tables for wide classes outside `--tune=2`.

**Noted deviations on touched sites:** 6c only. None proposed.

## Seams

| seam | writer | readers | facts down | facts up | direction | text round trip |
|---|---|---|---|---|---|---|
| the class-cost fact (S10) | src/facts | the form table | the byte cost of a class as compiled | none | facts to opt | yes, a number |
| the thresholds (S8) | `TUNE_TABLE` (tune.c) | the form table | the position's threshold, or none | none | opt asks core, as other dial cells are asked | yes, a number |
| form decision to driver | the form table's walk (src/opt) | compile.c | the row and its lowering record | none | the driver calls down, as for selection | yes, a row name |
| "can a VM host it" | select_engine.c (`EngineFit.engines`) | compile.c, dfa.c, by accessor | an engine mask | none | unchanged | yes |
| driver to emitter | dfa.c (`Dfa.island`) | emit_dfa.c, kset.c, known.c | the built machine | none | unchanged | n/a |
| ladder to the table | `fit_rungs[]` and the return to the start | the form table, by the attempt's key set | two keys | none | the existing retry, and one return | yes |

## What is deleted

RM-1 and RM-2: as listed with each. The feature: nothing in the byte path. That code stays live at every setting, not only
at `--tune=2`, because the patterns that yield or are excluded build byte machines over the same classes, C-7's passes read
the class's byte child whatever the form, and classes under the line stay bytes.

K200 (OPEN: the DFA budgets do not bound a compile's time) is relieved only for patterns that take the new form, and a
pattern that declines late pays for the stepped attempt first. A byte-side cure would serve the others and `--tune=2`.

## What the design step must decide

1. **The line** (S8, S10): the measure (the manager proposes the states of one character's minimal byte automaton),
   the function that counts it before a machine is built, and the column's numbers, from a timing over classes of
   different cost. Left to the design as well: a pattern with two classes on different sides of the line (one machine has
   one form), and a class under the line repeated many times (`\p{Lu}{1,20}`), where the copies and not the class are
   large.
2. **`yields`** (S13, S21): how each line of the condition is computed, above all `landmark-walk` and `empty`, neither known
   in time; and that `^a|\p{L}$` keeps its compound.
3. **Match-here** (S14): how the stepped form stops at the first failing character. Its bar is G-5 and G-6: flat today,
   about 16 instructions a byte stepped, which D227 does not cover. A narrower condition instead goes to the owner with
   that figure (D212).
4. **D134's measured row** (S5): which regime, if any, sends a class the threshold would step to today's hybrid
   (`\p{L}` excepted: D227 rules it over the hybrid). The evidence is the timing's VM-only and today arms, and the method
   card.
5. **Checked early or late** (S4): count sets and atoms when the table is asked, or meet the limits in the build and retry.
   Every distinct non-ASCII literal character counts as a set, so ordinary non-Latin text around a class comes near 8.
6. **The rescue** (S6, S8): the exact condition of the ladder row and of the return to the start, on which arrivals,
   the VM's limits as well as the DFA's, under every engine and pre-filter request, and the place against
   `--size-cap=refuse`. The return shares `LateLadder`'s saved state. The design proves by a run that no dial position
   refuses what another accepts.
7. **The front for the search** (S13): which front and how. The required-byte check goes through the existing sites; for
   a skip to the next possible start (`x\p{L}+`), a front or a yield, whichever is smaller, naming the patterns that
   yield. On a text without the byte, G-3 reads 0.1 against 16 instructions a byte; the hand twin lost 80 times on CJK
   text without that check.
8. **What the timing does and does not say.** Nine patterns, find-all only: no end-pinned pattern, no `rx_match`, no `\w`
   under `--ucp`. It prints for the owner every cell over 4 times slower than today. D227's quoted 1.2-1.65 came from a
   hand twin whose stop and set test differ from the shipped walk's: the two are not one series.
9. **Stamps** (S15): whether a declined attempt is named, with the attribution rule and the `abi` step that costs.
10. **The public off switch** (S7). D195 owes one, since the form can be slower on real input. The design picks the
    spelling and the bit (26 are free), or argues that `--tune=2`, which moves other cells too, is enough.
11. **Checks to re-aim.** The list is the output of `scripts/anchor_map.py` over the functions and tables this note names
    (C-24), not a hand list; the rows on `decline-product` are the model for the new ladder row's own. Tests that use
    `\p{L}` to reach the byte DFA, its ladder or its pre-filters need K-form set; C-15's files are the start.
    tests/ucp/run_charstep_tests.sh pins who takes this route.
12. **Spec places** that state today's rule: `cli.md` §1.9¶7, §2.10¶1; `facts_listing.md` §4.1.2¶12, §4.1.3¶3;
    `limits.md` §3.3.3¶1, §3.3.4¶3, §3.3.4a¶1, §3.8¶2, §3.9¶3a-¶4, §8.4 (each new rung and its D135 class);
    `match_api.md` §3.2¶6, the `scan` member's row, the `"char-step"` and `"reverse-pass"` rows, §9.5¶2a; `tuning.md`
    §2.11¶8, §2.32¶5, §2.46¶2, §2.55¶2, §5.4 (a new row, and ¶4's "`+2` differs from `+1` only on λ's row").

## Open questions for the owner

`which-classes` is answered (D227 addendum 1). One is left, to be put after tonight's timing, since its leaning rests on
one (r327's wording):

- **`hybrid-prefilter`.** Some patterns with `\p{L}` stay on the backtracking VM, because the stepped form lacks something
  they need or would lose what is fast today. Many have a byte DFA in front that skips to likely starts, and that DFA is
  the large table again. Should it, too, exist only at the fastest setting? EXAMPLES: `\p{L}+(?=ab)` is 559 KB of C with
  it and 40 KB without. Without it the search took about a fifth to a quarter fewer instructions on English and Russian
  words, since every letter is a possible start. `(\p{Lu}\p{L}+)(?=ab)` is 692 KB and 44 KB; without it, 4 times more
  instructions on lower-case Russian, about a quarter fewer on capitalised English. `\p{L}{2,30}$` (509 KB) is in this
  group too: it is fast because it reads from the end. A YES COSTS speed where likely starts are rare, up to about 4
  times in what was measured, and more for a pattern read from the end. A NO COSTS the large file at every setting. This
  does not touch `\p{L}{2,30}@`, which your ruling already moves. LEANING: no for now; decide after these patterns are
  timed.

(Worded before D227 addendum 1: the pre-filter's table could follow the same thresholds by position.)

## Appendix A: commands at T

`GG P -- PATHS` is `git grep -nE P $T -- PATHS`; hits include comments.

C-1 `GG 'island_route' -- src`: 11. C-2 `GG 'pcrec_island_node|pcrec_island_needed' -- src`: 11. C-3 `GG
'(\.|->)island\b' -- src`: 49. C-4 `GG 'forces_island|island_excls|IslandVerdict|island_refuse' -- src`: 16. C-5 `GG
'PCREC_MAX_CHAR_STEP_(SETS|ATOMS)' -- src`: 13. C-6 `GG 'DK_ISL_(SETS|ATOMS)|ROUTE_ISLAND|ADVICE_ISLAND' -- src`: 13. C-7
`GG 'A_WCLASS' -- src`: 130. C-8 `GG 'vm_wcls_bytes|vm_wcls\(|pcrec_clskit_select\(' -- src`: 16. C-9 `GG
'^PCREC_XAXIS\(' -- src/core/axes.def`: 21. C-10 `GG 'char-step|character-stepped|CHAR_STEP' -- docs/spec`: 20. C-11 `GG
'\(\?aW\)' -- src docs/spec`: 19. C-12 `GG 'PF_WHY_ISLAND' -- src`: 4. C-13 `GG 'PcrecDenyWrite|xdeny_or' -- src`: 10.
C-14 `GG 'pcrec_select_engine\(&cx|pcrec_lower_enc\(&cx|pcrec_facts_seal_e2\(&cx' -- src/core/compile.c`: 3, in that
order. C-15 `git grep -lE 'char-step|char_step|CHAR_STEP' $T -- tests`: 19 files. C-16 `GG '_isl_seg' --
src/gen/emit_dfa.c`: 3. C-17 `GG '^DELEG_SITE\(' -- src/gen/memfn_sites.def`: 12. C-18 `git log 5d64bafaa..$T -- src cli
lib memfn/src shared`: empty. C-19 `GG 'pcrec_nfa_lower_(erase|product|island)' -- src`: 16. C-20 `GG 'end_seeded' --
src`: 10. C-21 `GG 'T4 row 1' -- src`: 10. C-22 `GG 'fit\.engines|fit->engines' -- src cli`: 1, the write. C-23 `GG
'fit_fired|find_union|meas_union|raise_any' -- src/core/compile.c`: 31. C-24 `python3 -I scripts/anchor_map.py --tree TREE
FILE:FUNC...`; with no target it lists every row, and its last column names the enclosing table.

## Appendix B: compile PROBES

`-e utf8 --features all`; emitted bytes with default comments. `today` is a compiler built from 5d64bafaa, whose product
code equals T's (C-18). `step` is the same commit plus docs/dev/lanes/wclass_evidence/force_charstep.patch, an instrument
and not a draft of the build: PROBES 5-7 are what a preference without a way back does.

| # | pattern | today | step |
|---|---|---|---|
| 1 | `\p{L}+` | byte DFA, 815,910; a byte DFA at every dial position | 31,207; match-here `search-filter` (today `unwrapped`) |
| 2 | `\w+` with `--ucp` | byte DFA, 613,395 | 36,338 |
| 3 | `\p{L}{2,30}@` | VM with a collapsed DFA pre-filter, 761,499; at `--tune=2` the same, 768,138 | 34,073 |
| 4 | `x\p{L}+y` | 472,210, required byte tested in front | 31,886, not tested ("dominated") |
| 5 | `^\p{L}+`; `(\p{L}+)x`; `(?>\p{L}+)x`; `\p{L}+(?=ab)` | all compile (attempt DFA; VM; VM; VM with a byte-DFA pre-filter, 559,369) | all refused |
| 6 | `\p{Greek}\p{Cyrillic}\p{Hebrew}\p{Arabic}\p{Thai}\p{Armenian}\p{Georgian}\p{Devanagari}\p{Bengali}` | compiles, 426,453 | refused: more than 8 sets |
| 7 | `(?:\p{L}+)&(?:.*ing)` (`bool-ops` on); `\p{L}+` with `--engine=vm` | both compile | both refused, with the word-boundary text |
| 8 | `\p{L}{2,30}@` with `--engine=dfa`, at `--tune=0` and `2` | refused at both | compiles at both |
| 9 | `[^a]+b`, `[α-ω]+`, `\p{Nd}+` | 26,372; 20,703; 67,404 | 17,748; 17,397; 18,813: the patch has no line, so small ones move too |
| 10 | `\p{L}+$`; `\p{L}{2,30}$`; `\p{L}+$a` | DFA `rev-end`, 779,459; VM whose pre-filter is `rev-end`, 508,827; `empty`, 11,813 | all `char-step` |
| 11 | `^a\|\p{L}$` | compound `split`, 941,953 | refused (start anchor) |
| 12 | `\p{L}+[\x80-\xff]` | 471,912 | 31,791: `island_ascii_only` not reached |
| 13 | `\p{Nd}+:`; `\p{L}+@` | `landmark-walk`; the same with `--max-emit-bytes=20000000`, at the default cap the ladder drops it (729,380) | both `char-step` |

## Appendix C: GROWTH, instructions per call

`perf stat -e instructions:u`, gcc -O2, 200 calls less 0 calls, divided by 200. Search: ASCII words, no match before the
end. Match-here: `rx_match` at offset 0 of spaces, letters only at the very end.

| # | entry, pattern | today at 10,000 / 20,000 / 40,000 bytes | step |
|---|---|---|---|
| G-1 | search `\p{L}+$` | 136 / 149 / 175 | 190,258 / 380,280 / 760,324 |
| G-2 | search `\p{L}{2,30}$` | 617 / 695 / 851 | the same as G-1 |
| G-3 | search `\p{L}+@`; `\p{Nd}+:`; `\p{L}{2,30}@` | 1,029 to 1,058 / 1,970 to 1,999 / 3,845 to 3,874 | 160,052 / 320,052 / 640,052 |
| G-4 | search `\p{L}+$a` | 15 / 15 / 15 | 170,073 / 340,073 / 680,073 |
| G-5 | match `\p{L}+` | 41 / 41 / 41 | 160,184 / 320,184 / 640,184 |
| G-6 | match `\p{L}{2,30}@` | 85 / 85 / 85 | 160,071 / 320,071 / 640,071 |
| G-7 | match `\p{L}\d`; `\p{L}+\s` (anchored machine dropped for size) | 60,112 / 120,112 / 240,112 | as G-6 |
| G-8 | match `\p{L}+@` (dropped too; the required-byte check answers) | 1,048 / 1,989 / 3,864 | as G-6 |

## Appendix D: census of declared tables

Command: `git grep -nE '^[[:space:]]*(static |extern )*const [A-Za-z_][A-Za-z_0-9 ]*[ *]+(const )?[A-Za-z_0-9]+\[[^]]*\]( |=|$|\[)' $T -- src cli lib memfn/src ':!*.md'`:
536 hits, a floor (it reads one line at a time). Classed against the general form:

| class | tables |
|---|---|
| the form's own home | no table; a record family, `NfaLower` (S11); T4 on paper |
| same question, other scope | `pcrec_look_rows` (ctxnode.c), `ROWS`/`TAB_ROWS` (clskit.c), `pf_admits[]` (select_engine.c), `dfa_reprs[]`, `dfa_views[]`, `dfa_edges[]`, `revend_forms[]` (emit_dfa.c: the EMITTED form of a machine already built), `vm_ctx_forms[]` |
| read or extended by this feature | `analyses[]`, `island_excls[]`, `span_refusals[]`, `ir_refusals[]`, `fit_rungs[]`, `fit_seq_legal[]`, `pcrec_xaxis_rows[]`, `decline_kinds[]`, `cand_rows[]`; `split_conj[]` through a part's facts |
| read, unchanged | `TUNE_TABLE`, `lmwalk_conj[]`, `cover_conj[]`, `engine_answer_rows[]`, `esel_ends[]`, `pflw_rows[]`, `st_whys[]`, `build_kinds[]`, `ctx_rows[]`, `acc_admit[]`, `dfa_seeds[]`, `dfa_accs[]`, `cand_nodes[]`, `site_kinds[]`, `acc_value_kinds[]`, `iter_retry_rows[]`, `lower_ops[]`, `limit_reads[]`, `stamp_rows[]`, `AXIS_DESC[]` |
| other decisions, no contact | the remaining row tables of src/core (frame, findings, measures, namespaces), src/facts, src/gen (entries, layout, targets, call sites, VM records), src/opt (`tree_rows[]`, `co_culprit_rows[]`), and all of memfn/src |
| data or text | Unicode, case and fold tables, the registry's construct rows, class bitmaps, encoding entry texts, dump word lists |

`DELEG_SITE`: 12 rows (PRE, OFS, VMRUN, PF, STAY, EDGE, VMSPAN, VMSTRIDE, MLINE, N7, COVER, LMHIT); all step bytes,
none touched. `MF_H_*`: 7 values (RETURN, ASSIGN, BOOL, ON_MISS, ON_DIFF, ON_CAND, ADVANCE); none touched.
