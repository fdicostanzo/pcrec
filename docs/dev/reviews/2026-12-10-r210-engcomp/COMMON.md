# COMMON brief — critic round r210 `engcomp` (ARCHITECTURE mode)

## Scope mandate (binding)
- You work ONLY inside the pcrec repo (/home/pcrec/projects/pcrec) and its sibling pcrec-bench, both READ-ONLY, and
  the round dir `R=/var/tmp/pcrec-pcrec/scratch/crit-engcomp/`. Write scratch ONLY under `$R/<your-lens>/`. Your
  findings file is `$R/<lens>.md`. Create, modify or delete nothing else anywhere (no other directories, no
  home-directory or system config, no other repos).
- NEVER run `make`, `make test`, a suite, `scripts/boxlock`, `scripts/boxqueue`, or the sabotage matrix. You may run
  the prebuilt `$R/tree/build/pcrec` on single patterns (it is not needed for most questions: this is an
  architecture review). Any compile of a generated or growth family runs under
  `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...`. Never detach a process
  (`setsid`, `&`, daemons). Never `pkill`/`pgrep -f`. Never `cd` in a compound command; use absolute paths or a
  `( cd X && ... )` subshell. Compile cap: 200 pcrec compiles per critic.
- `--emit-facts` prints to stdout and takes no `-o`.

## What an architecture round reviews (and does not)
The note answers "where does this feature live in TODAY's tree, and what must change shape first": a site map found
by grep, the ride-along register rows it touches, the remodels that land first, the general form and siblings, the
seams, what is deleted, what the design step must decide, the owner questions. Do NOT review an algorithm, code,
measurements or build cost: those belong to later rounds. A note that DECIDES something the design step owns (an
algorithm, a layout, a schedule) is itself a finding.

## Subject (frozen)
- The note: `docs/design/eng_compose_arch.md` at commit 4276d2cec (branch `lane/engcomp`). READ-ONLY COPY:
  `$R/R/subject/eng_compose_arch.md` (read this, not the branch).
- The TREE the note was written against: T = 537d1af225d0b47a469b893ac2d296ba5c020960 (U3 3d-B's tip; NOT yet on
  main, lands tomorrow; U3 step 4, the default flip, has NOT landed). A `git archive` export of T is at
  `$R/tree/` (built: `$R/tree/build/pcrec`). Read code there with plain `grep -rn` / `sed -n`, or with
  `git -C /home/pcrec/projects/pcrec grep -n -E PATTERN 537d1af22 -- PATHS` and `git show 537d1af22:PATH`.
  The note's appendix commands (C-1..C-27) use `git -C $W grep ... $T`: substitute W=/home/pcrec/projects/pcrec.
- main HEAD at the freeze: cf8cf3980. Coordinator setup fact (not a finding): main is BEHIND T in src/ (T adds
  3d-B: internal.h, emit_dfa.c, dfa.c, dfamemo.c, scanedge.c, facts/req.c); every cited site exists at both, at
  drifted line numbers (CAND_ROUTE_VM: 92 at T, 91 at main). Review against T.

## Requirements the note was written against (read these FIRST if your brief says so)
READ-ONLY copies in `$R/R/subject/` (requirement files at T; rulings at the freeze, main cf8cf3980):
- the plan row: `grep -n '^- \[ENG-COMPOSE\]' $R/R/subject/plan_at_main_cf8cf3980.md` (read that row and its
  indented field lines only; refs rows likewise by their own `^- \[TAG\]` line: [ENG-ISL], [SIZE-ISLANDS],
  [ISL-PRICE], [PRIME-SPAN], [FIT-RUNG-ORDER], [ALT-ISL-HOPELESS], [UCP-LOOKBUDGET], [UCP] (its U4)).
  The row's `next` field (main cf8cf3980): "AFTER U3's flip, main's FIRST item (owner compose-first: agree (a),
  2026-12-10): a pcrec-architect lane writes the note with the predicate building blocks
  (docs/dev/pred/building_blocks.md) as requirements; arch critic round; then tagged-dfa-registers".
- `docs_dev_pred_building_blocks.md` (§3.1, §4, §5, §7; §8 items 2 and 10); `docs_dev_pred_to_main.md`;
  `docs_design_checkers.md` (the U3 size policy's GENERAL FORM bullet; Part 8; "The units, in dependency order");
  `docs_design_cls_tree_design.md` (§3.3-§3.4, §9); `docs_dev_guide_architecture.md` (tiers 1-4, "Judgement",
  the ride-along register at "# The ride-along register"); `docs_design_checkers_arch.md` (the accepted note
  this one sits beside); `docs_design_stream_roadmap.md`; `docs_dev_lanes_archbackflow_facts.md` (6c facts sheet);
  `decisions_at_main_cf8cf3980.md`; `plan_at_main_cf8cf3980.md`. Also `$R/tree/APPROACH.md` ("DFA islands inside
  the VM engine"), `$R/tree/docs/design/plan_row_bodies/{PRIME-SPAN,UCP}.md`.
- THE OWNER'S DIRECTION (2026-12-10). The launcher quotes it verbatim (its only record is the gitignored owner.md,
  which you do NOT open): "We had a set of shared blocks with predicate development. The U work was the first
  block. I want to eventually get back to that. I recognize that various changes maybe are needed like the arch
  note but I want that to be our guiding light. I don't disagree with these works and getting the steps right but
  big picture we should strive to that architecture." and his ruling "compose-first: agree (a)". The two owner.md
  lines that record them (manager's wording, snapshot): `$R/R/owner/owner_md_lines_18_168.txt`.
  ONLY the `ruling` lens checks owner quotes word for word against these records; other lenses cite them as given.

## Kit (`$R/kit/`)
- `anchor_map.py TREE [FILE...]`: per sabotage row and edit pair: row, pair, file, count of SAB_BEFORE in the
  file, first line, the enclosing top-level definition (heuristic). Precomputed over compile.c, dfa.c, emit_vm.c,
  emit_dfa.c, internal.h, select_engine.c at T: `$R/kit/anchor_map_touched_files.tsv` (658 rows). Run
  `python3 -I $R/kit/anchor_map.py $R/tree FILE...` for others.

## DENYLIST (never open, grep or diff these; exclude them from EVERY git diff/grep)
- `docs/dev/lanes/engcomp_*` (the architect's report, deliver and rulings files). They are not in `$R/tree/`;
  in the repo use the git pathspec `':!docs/dev/lanes/engcomp_*'`, plain grep `--exclude='engcomp_*'`.
- `docs/dev/owner.md` (use the snapshot above), `git log` bodies (subject lines only), job logs, the box queue
  (`worktrees/.boxqueue`), other worktrees, `$R/.coord/`, other critics' files until you are done.
- Your deliver file and any `*.deliver` are INPUTS; never write them.

## Output format
- Your findings file `$R/<lens>.md` is PRE-CREATED with headings. APPEND to it (Edit tool or `cat >> file`); never
  overwrite it with Write. Append each finding THE MOMENT you have it, one append per finding.
- Each finding: id `<LENS>-n`; CONFIRMED (evidence: the command you ran and its output, or the quoted lines with
  file:line at T) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc /
  design); effort; blast radius; the note's section/row (S-number, RM-n, PR-x) or file:line. A finding against a
  ruled D-row or an owner ruling cites it and argues, or drops.
- A deviation that has a register noted-deviation row AND is small (architecture.md "Judgement": one site, no new
  reader of another unit's structure, no seam changed) is reported NOTED with its row, not as a finding.
- Findings go under `## Findings`; `## PROBED-AND-HELD` (what you checked that held, with counts) below it; then
  under `## End` the single line `CRITIC COMPLETE`.
- Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir $R --deliver $R/<lens>.deliver <lens>` and end only
  when it prints `lanecheck: DONE rc=0` (rc=1 is a failure: fix the file and re-run).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation; the
  CRITIC COMPLETE line is the delivery. If a harness rule refuses your file write, SendMessage your findings to the
  coordinator (`crit-engcomp`) at once, marked relayed.
