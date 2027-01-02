# Lens rules: CODE lenses, and lenses shared by design and code

One heading per lens of SKILL.md section 4's file **C**. Read the headings you picked. Each rule names the shape that
triggers it: brief the triggered ones; the rest are not in scope.

## adversary

- **ADV-1** As the author of an untrusted input, find every path from your bytes to code, a file read or a terminal escape that bypasses the gate, the test harness and tooling included as entry points. What can an ADMITTED input do to the rest of the output?
- **ADV-2** For a clean-up tool ask who still READS the target, not only whether its writer is done (r320 F1, F3).
- **ADV-3** A tool with a keep list or a hold: build the table PROTECTION x STAGE (list, citation, use, queue against judge, hold, purge, undo, each entry point) and probe every empty cell, the last stage above all (r323 F2, F3).
- **ADV-4** Run every destructive command that takes a NAME with a removable bystander present (r323 F1).

## enumerators

- **ENUM-1** Besides every SPELLING of a moved path, census every ENUMERATOR: globs (`dir/*.c`), listdir/find walks, flat copies, section lists, sabotage rows anchored in UNMOVED files that name the moved path, and globs ROOTED in a variable, a `cd` or a module name (`"$KITDIR"/src/*.c`, python sys.path imports, `"../lib"` depth idioms). For each: does it fail loudly or lose the file quietly?
- **ENUM-2** Does the verify pass read a record a ruling forbids rewriting (provenance, ruled-literal tables)?

## slot tracing

- **SLOT-1** Trace every slot to the table or mechanism the design names for it ("one table per slot"). Is it the third member of a family?
- **SLOT-2** Build units that list readers that move: re-grep every named reader at SUBJECT and report each unmoved one.
- **SLOT-3** A table CONVERSION: ONE lens owns the row-by-row BASE comparison.
- **SLOT-4** A sibling unit grew a column or field in a table this unit adds a row to: COMMON names that column and ONE lens answers which cell the text implies.

## ruling check

- **RULE-1** For each ruling in force, grep the record for EARLIER rulings tagged with the same pieces and check each pair still agrees.
- **RULE-2** Wording the record hands to the round ("the wording is the manager's, to be checked"): diff it verbatim against every quoted copy. Diff each RECORD restatement against the question the owner AGREED TO, list by list: an item dropped or added is a finding. Test every manager restatement against every LOCKED rule.
- **RULE-3** READINGS WRITTEN AFTER THE SUBJECT'S COMMIT get a HAND MAPPING, one per reading, onto the subject's sentences, and each is attacked. On a re-check, add this lens whenever the record hands the manager's readings to the round.
- **RULE-4** A revision WITHDRAWS a reading: re-check every KEPT reading whose stated equivalence rested on it.
- **RULE-5** Grep every "CF hh:mm" citation of an owner quote: each must resolve to a record entry.
- **RULE-6** The record closes with a summary of the ruled state: build the NEXT REVISION'S RULING TABLE (stands / retired / reversed / open, by entry), not a check of the summary alone.
- **RULE-7** A ruling stated as a DERIVATION ("X behaves like any failing piece"): read it literally in every other place its premise applies, and check that against the rulings it must keep.
- **RULE-8** A subject that re-adopts a shape the owner once REJECTED: run the rejection's stated reason under the new rule.

## measurement

- **MEAS-1** Ask the docs/design/CLAUDE.md standing questions. For a comparison, list PER ARM every axis it changes against its reference: an arm that moves two axes cannot be read on either alone.
- **MEAS-2** Drill a named ESTIMATOR or gate like a selection rule, on constructed outcomes: clean, one outlier launch, bimodal, A/A above spread, an equal-effect sweep.
- **MEAS-3** A FROZEN verdict rule: for each verdict row, name an outcome that reaches it AND say whether known data already decides it; extend the committed series one step before calling an outcome open.
- **MEAS-4** A stop rule stated as a share needs its denominator, unit and mode frozen, and a floor.

## complexity

- **CPLX-1** For each new or changed loop nest, walk or fixpoint, state its bound (O(n), O(n log n), O(n^2), ...) in pattern length, NFA/DFA states, nodes, subject bytes or corpus size, from the code by file:line, never from intent. A superlinear bound is a FINDING unless the subject names a cap that binds first AND the time at that cap is measured.
- **CPLX-2** Measure, never estimate: run the path at n, 2n, 4n (a nested-`+` or growth-sweep family reaches NFA-state sizes cheaply) and quote the ratio per doubling (x2 linear, x4 quadratic). One size cannot tell a constant from a slope; a loop that now re-asks a gate always gets three.
- **CPLX-3** A loop whose only exit is a size bound (`j > n`) where a repeat or fixpoint test would end it sooner is a finding. A DFS that enters a shared node per reference with no visited mark is exponential in the DAG: name the memo or the cap.
- **CPLX-4** On a C subject, also run the touched compile stage over the growth sweep's largest compiling cells and report CPU seconds. When a selection row asks the kit or runs a walk, also measure ONE everyday pattern's compile, BASE against SUBJECT: a repeated question is a constant that no growth sweep shows (r293 C1). When the subject adds a CHARGE to an existing budget, build the input that spends the budget by that charge alone and compare BASE's verdict (r297 F1).
- **CPLX-5** Staff this lens on a RE-CHECK whose last round predates 2026-11-22, whatever earlier rounds ran: a walk reviewed only for answers is unreviewed for cost.
- **CPLX-6** The design states a worst case and asks for a witness: the brief quotes that sentence as a sub-question. A fixpoint over a graph the user writes: can a nontrivial component ever reach a NON-refused verdict? If not, the iteration is dead work.
- **CPLX-7** A memory arm with one cap shows only a floor on the regression it catches: ask for the smallest quadratic term that still passes.
- **CPLX-8** A claim that a cost is NEW in the subject is tested with an attack built against BASE's algorithm too.
- **CPLX-9** A fix that gives up earlier is measured on the WHOLE compile, not on the pass: giving up can cost more than finishing.
- **CPLX-10** Vary the REPEAT around the unit as well as the unit's size: "linear in k" also needs how many times the step runs.
- **CPLX-11** A function generalised from one item to k is measured on its OLD callers with many items pending, BASE against SUBJECT; a clean byte sweep says nothing about its speed.
- **CPLX-12** A cap per unit where the user chooses the number of units: state the bound of the SUM, and build the input that keeps each unit just under its cap (r309 F2: 17 KB of pattern, 3.6 GB).
- **CPLX-13** A cost that depends on the ORDER things are visited in is measured with the order they are DECLARED in changed too (helpers before, after, in between), not only the shape (r310: one graph, x0.30 or x1.87).
- **CPLX-14** A change that SHRINKS a counted object is measured just below, at and above every cap on that object, BASE against SUBJECT: a cap is also an early exit (r321 F5, F8).

## contract

- **CONTR-1** Do names describe behaviour (D174, D80)? In code mode probe edges with the built compiler.
- **CONTR-2** A new legal range: run its TOP (and the default) through EVERY `compile budget` cap in `src/core/limits.def`, not only the cap the design names, and check each cap's fallback sentence in the spec.
- **CONTR-3** A restated spec paragraph of MEASURED figures: re-run every figure AND re-read every margin or ratio sentence in the sibling paragraphs and the `limits.def` row text against the new worst.
- **CONTR-4** Probe depth and stack families at the worst POSITION: add a trailing element and a prefix.

## seam round trip

- **SEAM-1** Name every pointer, callback, shared state or target-language assumption that crosses. Trace any NEW state into trace shadows and emitted comments too.
- **SEAM-2** A trace or record added for the seam: construct two inputs with EQUAL records and DIFFERENT picks. Every member of a declared key is printed in the record.
- **SEAM-3** Plant a wrong value in EVERY neighbouring field of the struct a witness record describes, not only the field the design names.
- **SEAM-4** Where a seam is a record, one critic writes an interpreter of the record's words and compares random records with it (r445 F4).

## harness fidelity

- **HARN-1** Trace one cell end to end: the entry the timer calls vs the entry the answer gate calls, the population each counts, the key and hash the cell carries vs the code that ran, and whether the verdict reads the record or a live recomputation.
- **HARN-2** Plant: halve the timed loop only; swap an arm's key; give two identical records different cells.
- **HARN-4** Compile the timed file as the harness does and check the timed site has ONE caller.
- **HARN-5** Readiness LOADS every measurement set the subject writes with the tree's loader.
- **HARN-6** Plant a guard that compares two tables with the CONSISTENT edit of both, not one.
- **HARN-7** A speed run repeated as confirmation uses NEW placement seeds; a gain or loss is called a class only after it survives them.

## general form (bug fix)

- **GEN-1** Is the defect a special case of a house rule, a mechanism or a declared table? Give a grep count of sibling sites. Does the fix rely on a mechanism that actually exists on this path (D203)?
- **GEN-2** A JOINER census (a primitive replacing inline tests): grep the local-variable spelling too (`x = ..tr[..]; if (x == s)`) and the question's words in comments.
- **GEN-3** Grep docs/spec and live comments for every emitted string the fix removes.
- **GEN-4** A new kind that gives an existing FIELD a new meaning takes its reader list from a grep of that field, not of the kind names (r321 F1).
- **GEN-5** A list ruled for one question ("is it there?") is checked at every converted call: does that call ask it, and did it have a right fallback (r324 F1)?
- **GEN-6** An attempt that must not become the answer (a probe, a trial): list EVERY exit of that attempt, not only the failing and the fitting end, and say what each leaves behind.

## parallelism

- **PAR-1** Does a repeated or minutes-long runner use a pool sized to nproc/-j over independent rows, cells or shards? The control is output identical to the serial run. A long serial runner over independent units is a FINDING; name the unit and the expected speed-up.
- **PAR-2** Drill a worker that DIES (os._exit, OOM kill): the run fails promptly and names the unit, never hangs.

## emitted vs replaced

- **EMIT-1** Generate C and asm of the new path AND the path it replaces, and diff every PRE-EXISTING entry BASE vs SUBJECT.
- **EMIT-2** A row moves between tables: compare the gate INPUT each walk hands gate_check; plant the contract's opposite and require a refusal.
- **EMIT-3** A zero-mover unit: cap probes at about 800 compiles and spend the rest READING the equivalence argument. A deletion of fields no kit `.c` reads: a few hundred identity probes, the budget to the check lens's plants.
- **EMIT-4** A RULED loss or decline is re-measured against BASE, on its own population AND on the one BASE optimised; a with-vs-without census cannot see a regression vs BASE. A RULED worst case is also attacked with a random pattern generator against main, over the ruled text classes and BOTH entries (one search, find-all) (r357 F1).
- **EMIT-5** A bounded run in emitted C is probed with a subject of bound + 1, at every entry, under ASan (K224: a crash two months old).
- **EMIT-6** A change to a shared ESTIMATE or price: list what each reader DECIDES with it (which position, which run, whether to search), and probe one flip per decision (r313 F1: only the first was argued for, the second went quadratic). Ask it again for each form that renders the search, vector forms included (r313 F2).
- **EMIT-7** A change that adds a skip, a table or an eligible state: measure ONE search at three sizes (gcc may have deleted the old loop) and a pattern that fills the limited slots; a proposed fix is run on the change's own sabotage witness (r328 F1, F2).
- **EMIT-8** Code emitted as one function: gcc's instructions at n, 2n, 4n of its states (r418 F1, F3).

## trade audit

- **TRADE-1** Cover speed, size and coverage for every pin, floor or count moved.

## check adequacy

- **CHECK-1** Per new or changed check: what input makes it fail, who chose it, does a witness reach the site, is the population counted (learnings §3)?
- **CHECK-2** INVARIANCE check ("the kit never reads X"): plant the reader where the containing object is CONSUMED, and demand a reach control (the varied render differs from the absent-object render on at least one site) and a per-row reach table.
- **CHECK-3** The subject deletes, respells, MOVES or re-indents kit or src text: run `python3 -I scripts/m6read_check_sab_anchors.py` against the review tree (SC-2); a plant may quote a body, not a name. Where a NAME is deleted, run it with `--compile` too: an anchor can hold while the plant's text no longer compiles.
- **CHECK-4** Classify every plant compare as SAME, SILENT-MOVE (rc 0, bytes differ) or LOUD (rc != 0), deleting old outputs first; a LOUD plant is caught by every corpus compile.
- **CHECK-5** Census or backstop: plant a BYPASS whose text contains none of the conforming call's tokens.
- **CHECK-6** Declared map or list read by a check: plant a DELETED line and an INVENTED line; both must go red.
- **CHECK-7** WAIVER list: also plant a FLIP of each waived disagreement; a waiver keyed on the name alone stays green.
- **CHECK-8** Name which site fields a generator family holds constant, and which kit rows that hides.
- **CHECK-9** LINT or CHECKER subject: run a per-clause MUTATION harness (delete or invert each rule clause and each exit path); a mutant the selftest survives is a finding, and the harness becomes the fix lane's acceptance gate.
- **CHECK-10** Mask or scope rule over a FILE FORMAT: DIFF it against the format's own reader (`pcrec --list-source`) over the whole corpus, both directions, counts reported.
- **CHECK-11** A loud-failure guard sits at the FIRST reader in pass order: ask "which reader runs first?" A "single source" claim needs a DELETION plant (remove the row, or make its test false), not only a wrong-answer plant.
- **CHECK-12** An "equivalent mutant" claim in a plant header gets a plant built by the coordinator. A row that plants one member of a compare+hash pair on an interned key also gets a plant of BOTH: a compare-only plant is hash-masked.
- **CHECK-13** A row declared UNDETECTED whose only detector is a unit's ONE-TIME gate: which standing check reads this invariant until the flip, and does it target THIS defect?
- **CHECK-14** Every RE-ANCHORED row: did its class gain a sibling site in the same change? Plant the anchor's shape there too.
- **CHECK-15** After a default flip: which suite arms that "ran the lever" now collapse onto the default, and which witnesses' REFERENCE was the old default? List every UNCHANGED test whose own pattern literals moved, and compile them both ways (r423 F9, F10).
- **CHECK-16** FILTER (reject-only) design: an under-checking plant returns a superset the end-to-end oracle cannot see (the engine re-verifies), so its checker is an EXACT kit-level comparison; COMMON says so. First name the family check's direction (one-sided or exact).
- **CHECK-17** A generated answer file whose header says every subject shows a defect: run it through that defect's plant BLOCK BY BLOCK.
- **CHECK-19** A NEW test section OR script: run every tree-wide test-enumerating audit read-only (the TT-9 san manifest, check_shards, the .PHONY and TEST_SECTIONS lists).
- **CHECK-20** A witness that COUNTS WORK needs a floor beside its ceiling ("few steps" also describes a walk that stopped early) and, for a walk over a machine, a loop of period 2. A case for "take the best of several" has at least two to choose from (r310).
- **CHECK-21** A fix that BOUNDS REPEATED WORK is measured on cells that were linear BEFORE it, and on the shapes it does not cure, not only on the repaired ones. A give-up budget is not a cost meter: list what it leaves uncharged before pricing work with it.
- **CHECK-22** A change behind a SELECTION TABLE gets one generated family PER ROW of the table, with reach counted per row (r286 F1: a lost answer on `adaptive` rows was missed by 370,000 comparisons, mostly `clamped`).
- **CHECK-23** A counter used as a PRICE is checked against a list of every forward read of the metered path and its charge site, repeats that stop short of their minimum included (r286 F2).
- **CHECK-24** A plant that turns off a whole flag is no evidence for ONE clause of it: build the clause's own plant (r286 CHECK-3, refuted).
- **CHECK-25** Before accepting a PRICE or limit, vary each constant of its witness, one at a time (r287 F1: two fixed letters in front of the cured cascade were refused again).
- **CHECK-26** A witness for "reads only its own X" has at least TWO members per X, or a skip for single members hides the pass (r287 F3).
- **CHECK-27** A constant that turns one budget's unit into another is attacked on the shape with the largest ratio that still COMPILES, not only on refused shapes (r289 F1).
- **CHECK-28** A sabotage header names the red LINES, and the critic compares them with the block the header credits (r289 F3).
- **CHECK-29** Open the mech arm each new row's SAB_SUITES names and find the detecting script in it: a row whose detector no arm runs comes out UNDETECTED (r299 F5).
- **CHECK-30** A check that asks a model "where only X is open" prints and pins the count of what it did NOT ask, by the stamp that excluded it (r423 F6). A reach probe asks for a stamp's VALUE, not its presence (r423 F5).
- **CHECK-30** A new EDGE KIND or table cell needs a witness per edge: list the cells, plant each (r299 F6: one of three call-context cells had none).
- **CHECK-31** A sweep that fails allocations lists each nested buffer or carrier it claims, plants each one separately, and its fixture fills each one: a plant in the shared primitive proves the primitive, not its callers (r312 F3). A trial that fails an allocation and still answers whole is a FAILURE unless the row says why (r318 F2).
- **CHECK-32** An expected 0 kept in a table of FLOORS cannot fail: it needs the exact-zero form (r313 F4).
- **CHECK-33** A planted-fault runner first shows the case green without the fault; else any red counts as "caught" (r320 F8).
- **CHECK-34** An excuse or exemption that is counted needs a plant that hides in it, and a ceiling or a stated direction; a floor alone is no bar (r319 F3, F4, F8).
- **CHECK-35** A differential that greps two outputs for a field counts its matches: empty equal to empty passes on nothing (r319 F13).
- **CHECK-36** A stamp that a selection also reads is a selection input: probe a fix to its value on patterns where the ladder has a choice, not on the corpus alone (r322 F1). A check moved ahead of several reads counts every read it now covers (r322 F4).
- **CHECK-37** A refusal that promises several facts (path, reason) has each one compared: one plant with a wrong value of each (r324 F2).
- **CHECK-38** A witness for a largest distance (a longest K, a widest reach) holds a text that USES all of it; a pinned stamp does not test the subtraction (r357 F2).
- **CHECK-39** A table row that gains a cell or a field: grep every loop over the old count, and ask for one NAMED input whose only effect is in the new cell (r416 F1).
- **CHECK-40** A checker's poison value is planted: leave out one initialisation and see red (r416 F3).
- **CHECK-41** A mutant that survives a critic's own shortened runner is run through the real suite before the draft calls it unseen (r418: two of twelve were wrong).
- **CHECK-42** A trace assertion "row A after row B" over a compile that makes several runs asks for the two rows side by side, or counts per run.
- **CHECK-43** A record that a check "was asked" does not show that it compares: plant the dead comparison too.
- **CHECK-44** A subject that puts an interface under code with one customer is planted clause by clause BELOW the customer, by inputs made by hand (r445 F6, F8).
- **CHECK-45** A check that prints several counts, or keeps a floor on one of them: ask which printed count NOBODY READS, and take it to zero in a plant (r450 F2: 601 runs could go without a red). A floor also asks how many can leave unseen once the corpus has grown.
- **CHECK-46** A change that NARROWS the class a row admits: list every witness, null, floor, .rxt file, axes cell and opt-in check written for the wider class, and run each; one that no longer reaches its site is a finding.

## house rules

- **HOUSE-1** Look for duplication (name the shared abstraction), wrong altitude, tables used as if-chains, side effects in predicates.
