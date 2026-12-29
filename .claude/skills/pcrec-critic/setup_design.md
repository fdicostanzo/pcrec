# Setup of a DESIGN-mode round

Read by the coordinator before re-running evidence or briefing. SKILL.md section 3 comes first. `R` = the round dir.

## Freeze and copies

- **SD-1** The subject has CLIENT design docs (designs it serves or is served by): check each client's ancestry against the subject commit and brief critics on the client version IN FORCE at the freeze.
- **SD-2** At hand-back also diff the BUILD tree's code (`git diff --stat <build commit> main -- src cli lib memfn/src tests`) and run the subject's own static checks (scanner, anchors) on main HEAD; a family member landing mid-round is FREEZE DRIFT.
- **SD-3** Copy the frozen subject and its rulings record READ-ONLY into `R/subject/` and point critics at the copies. When scripts read the draft or each other by RELATIVE path, also build a read-only runnable `R/tree/` mirroring docs/dev/lanes + docs/design.
- **SD-4** Multi-revision re-check (the last reviewed revision is not the previous one): ship the diff from the LAST REVIEWED revision as a file in `R/subject/`, named in COMMON.

## Evidence

- **SD-10** RE-RUN every committed evidence script of the subject (models, drills, lint) BEFORE briefing and record each verdict in `R/.coord/`, blind to critics. Run the subject's own commands bare as well: a model that needs an undocumented variable is a finding.
- **SD-11** A re-run's verdict is the model's LAST LINE; an exit code is not evidence. COMMON states each verdict and says so. Committed evidence that is red at the freeze is a finding even if no critic reports it.
- **SD-12** Before the re-run, check where every script writes; redirect writes out of denied dirs and the main tree (`PCREC_TMPDIR` to the critic's own dir, `LANEWATCH_LOG` under `R/.coord/`) or forbid the mode.
- **SD-13** Before the re-run, grep the evidence (the successor chain's models included) for branch refs read by name and create each at the freeze in the clone; a ref read by name is a finding, since models pin commits. When a script `git show`s older commits, tell critics the round's copy is a shared no-checkout clone at the freeze.
- **SD-14** Check FIDELITY as well as reproduction: one lens diffs each formula the subject states against the script's computation, and a budget is scored with the counter's own instrument at its own site.
- **SD-15** A revision re-ran only a SUBSET of its evidence population: re-run the FULL population at the revision and diff every count, not only the headline.
- **SD-16** An evidence driver whose counts end in no verdict is not a check: ask for one.
- **SD-17** Evidence whose home is INSIDE the launcher's denylist: record a FREEZE NOTE and give critics a two-script oracle/pcrec kit to re-derive cells instead of a re-run.
- **SD-18** A drill's CONTROL is checked for reach before briefing: a row whose subject and control outputs are identical is unreachable for that control, and a PASS resting on it is a finding.
- **SD-19** Committed or scratch RAW data of a sweep: copy it read-only into `R` and name it in COMMON as the population.

## Prototypes and kit

- **SD-20** The design declares new rows or REACH witnesses: build their PROTOTYPES from the design text at setup so critics can run them.
- **SD-21** Small unit (one table row, one cell): build a PROTOTYPE from the design TEXT in an archive copy under `R`, granted to ONE lens; every plant the text names is built and run there; a choice the text leaves open is a finding.
- **SD-22** A design that changes a walk over a built machine: the kit holds a script that applies the UNBUILT rule to the emitted machine at any bound, and a trace compiler whose decision record critics read.
- **SD-23** A design that renders a filter or check into emitted text: the kit ships a SPLICE helper and a two-sided guard-page find-all driver.
- **SD-24** Re-check with `src/` unchanged since the previous round's review tree: REUSE that round's kit and trace compiler, repointed, and sanity-run one known row before briefing; if its tree was pruned, rebuild the tree once.
- **SD-25** A subject that is a timing harness or writes measurement sets: HARN-4 to HARN-6.
- **SD-26** Count the classes, regimes and arms in each evidence LOG against those in the document's table; one the document leaves out is a finding.
- **SD-27** The subject proposes a table row but its evidence comes from a flag or another stand-in: build the row from the text at setup and compare the two over the corpus in every setting before briefing.
- **SD-28** Before briefing, grep decisions.md and docs/design for an earlier ruling on the same piece (r321 F10: the owner had dropped it).
- **SD-29** When the design quotes figures of a PROTOTYPE, one lens lists every rule where the prototype's code differs from the design's text (r330: that gap gave several of the findings).
- **SD-30** An evidence re-run that does a different COUNT of work than the committed file is stale evidence, even when the conclusion agrees (r330).
- **SD-31** On a re-check, list the trial patch's hunks; one lens maps each hunk to a row of the design's site table (r337: r330's F13 came back as G13).
- **SD-32** The evidence is a MODEL of a machine pcrec will build: before briefing, list what the real machine has and the model lacks (views, start states, node kinds, which machine each search form uses) and give the list to ONE lens (r412: all five answer-level or cannot-build findings sat there). A frozen verdict table is run on the design's own EXPECTED outcome at setup (r412 F10: it could never say yes).
