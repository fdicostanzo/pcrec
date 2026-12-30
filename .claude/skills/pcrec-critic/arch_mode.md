# ARCHITECTURE mode (A)

Read whole by the coordinator of an `arch` round. `R` = the round dir; `T` = the TREE commit in the note's header.

Runs after the requirements are stable and BEFORE the design step; the design round later checks the design against the ACCEPTED note (leaving its site map or skipping a first unit is a finding there). It does NOT review the algorithm, the code, the measurements or the build cost: those belong to the design and code rounds.

## Setup

- **AR-1** Freeze the note path AND its commit, plus `T`. Diff the note's cited sites between `T` and main HEAD; a moved site is a finding.
- **AR-2** Borrow the review tree (`scripts/borrowtree --ref <T> --keep review`, SKILL.md "Trees"), the denylisted files left out, and point EVERY lens at it; critics do not `git grep <T>` the repo. Build `build/pcrec` ONCE there before briefing; critics probe with it and never build.
- **AR-3** Copy the note and its requirements read-only into `R/subject/`, pre-create the findings files (BR-22), give the site-map critic the requirements first, and deny the architect lane's report.
- **AR-4** Build one compiler with the rule under review FORCED OPEN and put it in the kit. A stand-in flag used for a census is checked for what else it switches.
- **AR-5** The note widens an existing search or re-entry path: run its witnesses at n, 2n, 4n on the forced-open build. The witness text must bring the machine back to its start state each time, or a quadratic reads linear.
- **AR-6** COMMON notes that `--emit-facts` prints to stdout and takes no `-o`; compile separately for RX_ENGINE.

## Staffing

- **AR-10** Usual: aggregation, site-map completeness, register (always), plus first-unit identity when the note lists remodels; 3-5 critics. The RULING lens is STANDARD whenever the note cites rulings, revisions, deliveries or owner questions; its brief adds: grep decisions.md for every D-row citing the feature.
- **AR-11** "Does a producer or home of this new fact already exist (a ruled producer, a plan row)?" goes to the RULING lens ONLY; the others cite its answer.
- **AR-12** Aggregation carries the two standing questions, checked against the note's "general form and its siblings" section.
- **AR-13** RE-CHECK: COMMON hands each lens the prior round's finding ids and requires a status line per id (FIXED / PARTLY / OPEN). The ruling lens greps ALL addenda of every cited D-row and finds plan rows with an indent-tolerant grep (`^\s*- \[TAG\]`).
- **AR-14** Re-check with no first-unit lens: before drafting, the COORDINATOR runs `scripts/anchor_map.py` over every remodel unit's line ranges at `T` and diffs the rows against each unit's stated binding list.
- **AR-15** SECTION review (existing sections, not a feature): each suggestion's SIZE and GATE go to first-unit identity ONLY. On its re-check, a NEW unit's claimed effect goes there too; the row-kind checks (state, trigger, register columns) go to ONE lens; every sentence of the owner-questions section goes to the ruling lens only.

## Lens: goals (in A)

- **GOAL-A1** Apply each architecture.md tier-1 rule's CHECK line to the note; raise a FINDING against tiers 1-3 and a NOTE against tier 4 (a consideration not followed needs no register row). Ask whether the note decides anything the design step owns (an algorithm, a layout, a schedule).

## Lens: aggregation

- **AGG-1** Read today's code at EACH site the note names, AND grep for sites it does not name: would building as described add a branch to an existing chain, a second mechanism beside a first, or a private copy (or narrowed enum) of a declared table? Each such site the note classes AS-IS or omits is a finding (architecture.md goal 1; rules "Decisions are declared tables", "One table per slot", "One question, one primitive").
- **AGG-2** A deviation that HAS a noted-deviation row and is small (architecture.md "Judgement": one site, no new reader of another unit's structure, no seam changed) is reported NOTED with its row; it is a finding only with no row, or not small.
- **AGG-3** Before reading the note, census every declared table in src and the kit's site table (`src/gen/memfn_sites.def`) for an existing home of each column of the note's general form; greps limited to the note's own tables miss families in other files.
- **AGG-4** The census regex covers `^static const T name[]`, SIZED arrays (`name[N]`), arrays without `static`, non-static const local arrays, multi-word element types (`unsigned char`, `unsigned long long`), names in `[A-Za-z_]`, ROW-PREFIX families (structs sharing a leading row type, e.g. the DfaCand prefix), and every DELEG_SITE row and MF_H_* value.
- **AGG-5** Before classing an array TEXT, grep its readers for a gating strcmp or loop: a by-name copy of another table's rows is a column home.
- **AGG-6** The note calls two halves INDEPENDENT: run each half alone against every hazard listed for the other.
- **AGG-7** "A contains B, so no choice is left" is a premise: probe it with B placed away from the shared edge.
- **AGG-8** For each table row whose population the feature widens, list the rows it now outranks and probe one witness of each (r325 W1: a row placed first because it was alone on its population). For each SLOT inside an outranked row, list also what it skips (r327 X2).
- **AGG-9** A ladder row that must undo an earlier row's effect is traced against every value that survives an attempt: setting a key is enough only if all of them can be unset (r327 X3).
- **AGG-10** The growth test (architecture.md, rule "A new way of doing a job adds rows and one module"): take the next way named by the plan (a new engine form, writer or search), list every file and test it would have to edit under the note's shape, and report each edit outside the question's one home and the new module (r419).

## Lens: site-map completeness

- **SITE-1** BEFORE opening the note's site map, re-derive the site list by grep at `T` from the REQUIREMENTS' vocabulary (and the note's vocabulary list, as a second source) and commit it to your file. Then diff: every site the note lacks, every note row whose command does not print what it claims, every class you would give differently.
- **SITE-2** A plan STATE tag is not evidence: for every row the note calls PLANNED or not-started, grep its names in code at `T` and `git log --grep=TAG`.
- **SITE-3** Re-run every C-n grep over ALL of `src/`, not the file the note scoped it to, and grep each reader both as a `switch` and as `==`/`!=` tests.

## Lens: register

- **REG-1** Grep architecture.md's ride-along register (at `T`) for every file, function and tag of the site map: is every matching row cited with rides first / joins / not carried + a reason?
- **REG-2** Which touched sites show a tiers 2-3 rule's shape with no row, so the note should have PROPOSED one? Are proposed rows in the register's columns, each with an event that can fire for the shapes the note foresees?
- **REG-3** Are the noted-deviation rows on touched sites cited (corrected first, or not carried with a reason), and does a note that goes against a goal for now propose its own row? Report by AGG-2.
- **REG-4** Quote each roadmap area's "Ride-along triggers" line and dispose against IT, not its Prerequisites.

## Lens: first-unit identity

- **FIRST-1** Per remodel unit: what would its gate be (which byte-identity sweep, which abi or kit event), can it land without the feature, and does the feature then add only rows to it? Does any unit smuggle a mover or a piece of the feature?
- **FIRST-2** A remodel the feature does not need yet is a register row with its trigger, not a unit. Name the EVENT that carries each unit: "if the owner adopts the shape" is not an event, and a unit whose source row's trigger is unmet is a register row.
- **FIRST-3** Does each unit name the checks that bind the code it moves, and every generic writer of a shape it changes? Find binding checks by anchor LOCATION: `scripts/anchor_map.py FILE:FUNC...` over EVERY function the subject moves or splits, not only the note's ranges; its output goes in the kit. An identifier grep is a floor.
- **FIRST-4** A row that MOVES A WALK between passes: list every pass in the window that rewrites or DELETES what the walk reads, and probe one witness each.
- **FIRST-5** Build a throwaway PROTOTYPE of an answer-identical unit and sweep it: it settles identity, call order and separability at once. The brief grants it a compile budget and a worker count.
- **FIRST-6** After the identity sweep, add a TOY row of the feature to the prototype and run the patterns the feature will take: identity cannot see a question asked in the wrong place (r325 W3, W4). For a split of a double-meaning field, quote each reader's question from its own text. The toy row asks every fact the note calls "known" at that place (r327 X1).

## Moves and splits

- **AR-20** MOVE design (a file split, a code relocation): the kit carries a CUT ASSEMBLER that builds each proposed file from the design's ranges, and a readiness lens runs `gcc -fsyntax-only` on every assembled file. The gates lens asks which gate EXECUTES each re-pointed binder and checks that every identity-gate arm REACHES the moved code.
- **AR-21** Every gate a design lists FOR A BOX is checked GREEN at the base ON THAT BOX before the design is called ready; one that cannot be green there is a finding.

## Evidence (r329)

- **AR-22** Re-run each evidence script under a second PYTHONHASHSEED; a headline number that moves is a finding. A "worst case" is the largest RATIO over all texts, never the ratio on the costliest text.
- **AR-23** Inputs refused today that the note UNLOCKS run on the forced-open build against libpcre2: a before/after comparison skips them (a wrong answer on the character-stepped form was hidden that way).
- **AR-24** "These patterns stay" is a claim: compile the staying population with the feature in and compare bytes.
- **AR-25** Read a two-compiler comparison in BOTH directions against the oracle: it checks today's compiler as well (it found K243).
- **AR-26** Read every filter in a cost script (a floor, a skip, a cap) and re-run with it removed: the texts it drops can hold the largest loss (r332 G4: 3.00 became 254).
- **AR-27** An oracle script sets a known bug apart only by its witness, never by the artifact's shape, and its texts include the pattern's own matches (r332 G1).
- **AR-28** A gate that says "no pattern goes from X to Y" is run near every limit and under every public forcing option, on patterns made for it; a corpus count of 0 is no evidence (r332 G2).
