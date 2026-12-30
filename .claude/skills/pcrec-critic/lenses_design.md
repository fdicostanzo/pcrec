# Lens rules: DESIGN lenses

One heading per lens of SKILL.md section 4's file **D**. Read the headings you picked. Each rule names the shape that
triggers it: brief the triggered ones; the rest are not in scope. Lenses shared with code rounds are in `lenses_code.md`.

## goals

- **GOAL-1** Judge whether the subject serves its stated goals in their order. No goals stated is a DOC finding: review against the goals the design implies, and say so.

## owner criteria

- **OWN-1** Grade the subject on the owner's stated criteria in force at the FREEZE, in his order.

## site census

- **CEN-1** BEFORE reading the case analysis, re-derive the site list by grep (every emitter that writes the family's rows), commit it to your file, then map each site to the theory's case; a site in no case is a finding.
- **CEN-2** A model classifies emitted text by TOKEN: plant "same token, other order" forms.

## premise

- **PREM-1** Name every assumption and test each (grep, measure, read the data). "Do we really need this?" and "is this really constant?" are this lens; so is every sentence "the existing X already does Y": find X by file:line.
- **PREM-2** Every "today the tree does X" number re-runs from the command the design must cite beside it; a number with no command is a finding. For each function the design KEEPS, ask whether the new text requires a property it lacks.
- **PREM-3** The design picks between shapes by a COUNT: re-score the rival by the ACCEPTED note's definition, not the design's restatement. By a COST: is it a property of the shape, or of where today's code happens to allocate?
- **PREM-4** Read the subject's own definition of each term a tested sentence uses before building a counter-model.
- **PREM-5** A replay against a part map reads type, enum and table hunks in full, never classifying by hunk-header function names.
- **PREM-6** Each new LIMIT: find the existing limits on the same object (grep `src/core/limits.def` for its producer) and run the limit's witness through the build tree: does the object exist at that size?
- **PREM-7** A builder or walk REUSED on a sub-machine (body, checker, part): grep it for reads of compile-global facts and superset (erasing) arms.
- **PREM-8** ONE writer or source said to be shared by N render paths: trace EACH path's actual writer and term source at the build tree, and the gate's field contracts (`serves` cells) on each. The other lenses cite this answer.
- **PREM-9** Each REFUSAL row: run its premise (does today's compiler really send this construct where the row says?) and its advice (does the program compile and answer after following it?).
- **PREM-10** "Answer every fact from X": read the fact list; some facts say which constructs are present, not what the text is.
- **PREM-11** A design that adds a node with no fallback traces compile.c's retry ladder as well as engine selection.

## simulate

Selection and verdict tables:
- **SIM-1** Implement the rule from the design TEXT before reading the design's own drill or decide script, then diff the two (docstring AND code). Recompute every outcome the design QUOTES from its OWN formula; a number borrowed from an evidence study's arithmetic is a finding.
- **SIM-2** A verdict table over measured outcomes: drill it first-match on CONSTRUCTED outcomes, the design's own predicted outcome first, then adversarial ones.
- **SIM-3** Two standing drills: ADD A NEVER-PICKED CANDIDATE (a normaliser over the candidate set must not flip the pick), and RE-SWEEP every quoted region boundary finer than the study's grid (a boundary on a grid point is unproven).
- **SIM-4** A COMBINING table (every row offers, a running best): drill "two rows offer at once, the first displaces".
- **SIM-5** A rewrite run to a fixpoint and called a NORMAL FORM: a confluence drill, every merge order over small exhaustive grids plus the real widest inputs.
- **SIM-6** A DECLARED MOVER LIST is checked on the whole artifact: diff each mover's full emitted text and classify every changed line; a stamp-only list misses a second axis.
- **SIM-7** A design that ADDS A ROW to a table that checks enumerate (levels, targets, sites): ONE lens runs every enumerating check over the new row.
- **SIM-8** A rule that compares a state "at" a point must also say where the compared stretch BEGINS: a reset inside it hides the difference.

Handles and APIs:
- **SIM-10** Marks that are record pointers into reused records: a STALE-HANDLE drill (close, reopen at the same depth, close the stale handle) and a FREE-THE-MARK drill.
- **SIM-11** A fix guards some entry points of a handle-taking API: list EVERY function taking the handle and check each runs the guard. A drill whose witness needs allocator address reuse asserts that precondition and also runs under ASan quarantine.

Worked examples:
- **SIM-20** Apply each ACCEPTANCE CASE and every worked table the revision adds in the program's REAL MODE (searched vs whole value), on every re-check. A re-check that FOLDS a ruling re-applies EVERY SAME look-alike row under each ruling folded.
- **SIM-21** A ruling stated by POSITION ("the filter side of X"): test its trigger against the operator's symmetry and against nesting.
- **SIM-22** A diagnostic whose message makes a semantic claim ("adds nothing", "never matches"): plant a counter-case for the CLAIM in each place it fires, not only the evidence's population.
- **SIM-23** Recompute every worked count with the DOCUMENT's own set-membership rules (literal domains, canonical numerals), never the check script's lambda.
- **SIM-24** Values that are SETS: two spellings of the same set (the empty set above all) give the same answer in every mode.
- **SIM-25** DOMAIN drill, for any existential "some value" reading: a complement set, a dead branch, a lookbehind-restricted group in two spellings of one pattern, and an equal-behaviour pair built by a CONDITION or a second `&` operand.
- **SIM-26** A fold that introduces a NESTED program: drill every monotonicity or "adding X never ..." claim at three insertion points: the outer chain, inside the nested program, and through a binding both share.
- **SIM-27** A rule proved on one witness whose FIRST item is already the edge case cannot be told from its rivals: drill the edge case in SECOND place and at `min >= 2`.

The evidence engine:
- **SIM-30** Read the engine's HEADER for the readings IT implements, and diff its tokenizer and parser predicates against the subject's parse-rule sentences: a reading or predicate with no sentence is a finding even when every count agrees.
- **SIM-31** An evidence row that shows a refusal or error names the MECHANISM that refuses; an emulator's own `raise` is not evidence.
- **SIM-32** An engine that implements a rule by TRAPPING a poisoned value: swap the operand order inside every lambda and re-run; quote a count only after the swap leaves it unchanged, since a trap-based rule is order-dependent unless proved otherwise.
- **SIM-33** An operator said to match an operand "whole on the stretch", backed by a regex model or a PCRE2 control: drill the operand with `$`, `\b` and a lookahead.
- **SIM-34** Evidence that prints "(labels compared)": check each MODE's comparison key; a WHOLE key that is a bool compares holding only.
- **SIM-35** A callout model of a TEMPORAL rule: drill with a group set by a lookaround inside a pass.
- **SIM-36** Each CHECK cited as support: mutate one arm; a check no mutation of its arm can move shares its source.
- **SIM-37** Assign each gap the evidence DECLARES it does not model to one lens as its drill. Before launch, list the model's node kinds; each kind the subject's language has and the model lacks goes to ONE lens.
- **SIM-38** Before a size sentence is accepted, pair the exhaustive short pool with a growth sweep of the same rules.
- **SIM-39** The model's definition arm and machine arm have one author: a real engine is the only independent arm, and its families need every loop shape, counted loops with empty bodies included.

Machines:
- **SIM-40** A design claiming SYMMETRY under direction: simulate the reverse machine as its own case (accept value, scan rule, scan bounds) at nonzero start offsets.
- **SIM-41** List every site where the design ENTERS a machine and every mode the model's case generator drives; one lens drives each site the generator misses.
- **SIM-42** A retry-only or seed site reached after a caller event: drive the caller's find-all LOOP to completion beside the per-site check. A decline row claiming today's stamps: put a moving construct BEFORE the declined node and a capture before it, under `--engine=dfa`.
- **SIM-43** A unit check that simulates a machine is a second reader of the design: one lens drills its reading of EVERY view the emitter selects (START / END / EDGE and each POSITION view such as EOL; the brief names every view) at BOTH subject edges, with an anchored host (`\z`, `^`) each way and a checker-free control row each.
- **SIM-44** A design PROVED ON A STUDY HARNESS (its own loop copies): one lens SPLICES the design's text into the REAL emitted artifact of each site class it claims and runs the oracle there, with an unspliced control. Census the REASONS of the battery's DECLINE lines: a parser limit that prints as a decline hides a whole size range.
- **SIM-45** A rule KEYED BY NODE (a branch choice, a width group): drill it under an EXACT repeat (each copy chooses on its own) and at a MERGED description position (same-width branches sharing a byte position).
- **SIM-46** Each row of a choice table: craft a subject on which the OLD choice ended the search early, and count loads at n, 2n, 4n under the new one; a census over the corpus sizes a population and clears no row of growth.
- **SIM-47** "The engine did not change" is not "the matcher did not change": an engine census compares the prefilter and selection stamps too (r321 F7, F8).
- **SIM-48** A design that promises "the next X is a row": one critic ADDS that row in a borrowed tree, runs a pattern that takes it, and lists every other edit it needed.

## census (grammar)

- **GRAM-1** For each mark and key word, classify every occurrence's meaning over every code span; report any with two.

## soundness

- **SOUND-1** Build the base tree and APPLY the documented rule, as written, to the emitter's real output for crafted witnesses, and to every seam where two documents' rules compose.
- **SOUND-2** A design that reads a RECORD of the program: enumerate every statement the emitter prints inside a matcher and check each is recorded or a declared no-effect form; build one MIS-TYPED record per kind class (a conditional fail typed FAIL, a guarded write typed SET) and check the design's checks catch each; list every post-render rewrite of the text and each check's domain, and ask whether each analysed operand prints.
- **SOUND-3** A design that REMOVES a frame push: list every path that frame's pop reaches (later branches, the next row), not only the removed piece's own retries.
- **SOUND-4** Each sabotage witness the design proposes: does its fact clear every floor and domain test in BOTH the correct and the sabotaged build? One under the floor in both cannot fail.
- **SOUND-5** PSEUDO-CODE over the machine's real primitives: hand-execute it LITERALLY over multi-branch witnesses, with every kept caller guard in force. What does each saved frame restore?
- **SOUND-6** Compile every emitted-shape claim at default flags, at `-march=native` and under the second supported compiler.
- **SOUND-7** A memo or visited mark: list every way two walked NODES share the mark's KEY (duplicate numbers, names, calls vs inline) and drill each. Run a "why not the mutant" mutant through the design's own later checks: one caught downstream does not discriminate.
- **SOUND-8** A design that DEFERS a write: one lens greps every in-function reader of the deferred field; COMMON names them.
- **SOUND-9** The subject DEFERS a question about the DEFAULT population as a census or trace: this lens RUNS it, with a reaching drill, before the round closes.
- **SOUND-10** A rule that lives in a SHARED emitted body: run the prototype in EVERY loop shape that body is emitted into (plain order, view/by-class order, scan-edge entry).
- **SOUND-11** A revision that REPLACES a reader's input with another producer: list every property the OLD input encoded implicitly (polarity, optionality, branch path, domain cut) and drill each on the new input.
- **SOUND-12** A new walk with a BOUNDED WORK STACK or queue: drill its OVERFLOW at cap-1, cap, cap+1 against the oracle, with a witness whose NEAREST material differs from its farthest.
- **SOUND-13** A fix that is answer-equivalent by design (a bound, a complexity claim) ships with a non-answer detector (reads, steps) in the same revision.
- **SOUND-14** A pass placed relative to a hook or pass LIST: read every member (one can be an optimization that assumes whole-pattern anchors) and drill one witness per member that rewrites what the new pass reads.
- **SOUND-15** An attempt that can now END EARLIER: for every retry row, ask what it does besides shrink the artifact (such as restart the ladder), and whether the field it reads is set before the new exit. Grep the "first attempt" tests when a driver gains an outer run.

## fix-induced

- **FIX-1** Trace each addition of each claimed fix in today's code: read cycles, new take cells, checks that now fire.
- **FIX-2** A fix adds or changes a FIELD: list the SIBLING fields it leaves unstated and trace every reader of them.
- **FIX-3** For every PAIR of fixes touching one check or directory, recompute that check's population at the build tree.
- **FIX-4** Trace every NEW slot write, trail entry and frame to the pass that SIZES its storage (`vm_cost_*`).
- **FIX-5** Quote the DEFINITION, and trace every reader, of any existing record a fix names as a fact's home.
- **FIX-6** A walk RESTRUCTURED into numbered per-depth rules: map every conjunct it absorbs to the depth range it reads today (0..k, k, 0) and check each at the boundary depth `k`; grep each kept guard's test against the conjunct table for duplicates.
- **FIX-7** "Witnesses move with X by construction": drill per row KIND (verdict, facts, answer, mech REACH) at X's extreme admissible values.
- **FIX-8** A revision RESTATES an earlier decision: diff the two sentences; a dropped exclusion is a finding.
- **FIX-9** A fact's PRODUCER moves from library text to the author's input: re-run every derived form using `!` over inputs with an OPTIONAL, a REPEATED and a NON-CONFORMING field.
- **FIX-10** A revision RE-ALLOWS an operator: list every SAME row, warning predicate and compile error whose stated reason assumed it absent, and re-run each.
- **FIX-11** Diff every count the PREVIOUS ROUND'S VERIFIER printed against the number the revision publishes: a mismatch is a finding, and the fix-lane brief quotes the verifier's number beside the critic's.
- **FIX-12** A re-check that WITHDRAWS rules: grep every term of each withdrawn rule over the WHOLE subject and list the unmarked hits.
- **FIX-13** Prose or a table REPLACED by a new table that is "the statement": map every fact of the replaced text to a cell or a kept sentence, and check each cell against the subsection it summarises.
- **FIX-14** A fix that names a PREDICATE's readers: grep the predicate's NAME over src/ and classify every hit; a list built from call sites misses a guard inside a callee.
- **FIX-15** A new ACCESSOR substituted into an existing reader under a byte-identity claim: state the reader's question beside the accessor's, then run it over the reader's whole population (every handoff, every layout).
- **FIX-16** A render that READS a recorded decision: list the emission ORDER of every writer on that sink (comments, functions, tables) and check each decision is written before its first reader prints.
- **FIX-17** A revision that SPLITS or moves a function: grep the tests/mech SAB_BEFORE anchors on the split lines and name every moved row in the unit's gate.
- **FIX-18** A ruling that MOVES a piece between units gets its "what moves" sweep from ONE lens.
- **FIX-19** A computation moved to an EARLIER row of a first-match table now runs on inputs the skipped rows used to stop: what was the later position protecting, for answers and for cost?
- **FIX-20** A fix that switches a rule OFF at some setting is run on every client of that rule at that setting (r337 G9: a compound that lived on it turned quadratic).
- **FIX-21** A design that moves patterns to ANOTHER search form lists each quick test the old form has and the new one drops, and measures a text that needs it; "largest loss" over our own list is a fact about the list (r336 F1, F2).

## readiness

- **READY-1** Staff ONE critic PER BUILD UNIT; when the check plan spans units, the sabotage and witness rows go to ONE of them. Output: a verdict per unit and overall: ready / ready with listed text fixes / not ready.
- **READY-2** Per unit, "complete" means every reader of what it changes is listed: re-run the design's own reader-finding greps and diff their output against its hit lists, and re-derive readers by ROLE as well as by symbol (grep the sentences naming the function's role: "consumer", "caller", "only reader").
- **READY-3** First act: compile one small mover under the lever in EVERY pinned arm.
- **READY-4** Run the build tree's LOADER refusal paths over every new data-row shape, and list every check that compares an embed or copy with its source. Trace a new record through BOTH the check's own feed and the production collector the census reads.
- **READY-5** Run a census on the unit's BASE: which population does its STOP read (model vs observed)?
- **READY-6** A new legal range coupled to a BUILD_D/FLAG_D row: grep every `-D<row>=` reference build in tests/ and check the range's default stays legal there.
- **READY-7** A design that LOWERS a budget: re-time EVERY cell under it, not only the calibration cases.
- **READY-8** A design that predates a ride-along register row naming it as its event: run the register question (REG-1) on the re-check.
- **READY-9** Sabotage rows the subject cites are this lens's to check; other lenses report only a false premise sentence. The per-FUNCTION anchor map (`scripts/anchor_map.py`, row -> enclosing function) is a standard kit item.
- **READY-10** A timing or verdict table for a NEW unit is named in one lens's brief as its own sub-part.
- **READY-11** A frozen verdict table is first run on the figures already known: a table they decide is not a test (r336 F4).
- **READY-12** A section addressed to the OWNER is read sentence by sentence against the RAW evidence, not its summary, and each question shows its price beside its gain (r337 G1 to G4).
- **READY-13** A change that makes emitted text SMALLER: every witness that exists because a text was too big (a size stamp, a retry) is asked again.
- **READY-14** An exception proposed to a frozen rule is run through the rule's own program on the committed rows before it is offered.

## mode closure

- **MODE-1** Run every operator in EVERY mode (whole value, searched, the nested filter role), whatever modes the evidence covered; a property stated without its mode is a finding. FIND-ALL places (a `contains`/`occurrences` argument, a `records` item) are a mode of their own.
- **MODE-2** CAPTURE-STATE drill for every regex-model claim: an OPTIONAL label inside a looped place, a label looped at two depths read from outside, a place inside a place. Top-level models that set every label on every path cannot see carry-over.
- **MODE-3** The drill also covers a NULLABLE loop body (PCRE runs and keeps a final empty iteration) and the PASS FORMS at two depths, literal vs hole spelling of one pattern.
- **MODE-4** SIM-27 and SIM-36 apply here too.

## name grid

- **NAME-1** One lens per name-resolution root: every cell of spelling kind x number of occurrences x read kind gets its deciding sentence and a run; an undecided cell is printed, never skipped.
- **NAME-2** Name the ROOT CONCEPT the revision changes and give its definition-completeness question to ONE lens.

## change-table completeness

- **CHTAB-1** Re-derive the client's site list by grep over every term the folded rulings touch; every hit no row covers is AFFECTED or UNAFFECTED with a reason; every row's cite lands on its WHOLE item.

## main's reader

- **READER-1** Grep decisions.md for the subject's vocabulary (a ruling it contradicts or omits), and read today's `src/` site for EACH part the document describes.

## cost and overlap

- **COST-1** A costlier proposal must prove more.
