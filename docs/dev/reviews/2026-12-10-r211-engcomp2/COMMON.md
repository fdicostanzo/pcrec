# COMMON brief — critic round r211 `engcomp2` (ARCHITECTURE mode, FIX-UP round)

## Scope mandate (binding)
- You work ONLY inside the pcrec repo (/home/pcrec/projects/pcrec) and its sibling pcrec-bench, both READ-ONLY, and
  the round dir `R=/var/tmp/pcrec-pcrec/scratch/crit-engcomp2/`. Write scratch ONLY under `$R/<your-lens>/`. Your
  findings file is `$R/<lens>.md`. Create, modify or delete nothing else anywhere (no other directories, no
  home-directory or system config, no other repos).
- NEVER run `make`, `make test`, a suite, `scripts/boxlock`, `scripts/boxqueue`, or the sabotage matrix. You may run
  the prebuilt `$R/tree/build/pcrec` on single patterns (rarely needed: this is an architecture review). Any
  compile of a generated or growth family runs under
  `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...`. Never detach a process
  (`setsid`, `&`, daemons). Never `pkill`/`pgrep -f`. Never `cd` in a compound command; use absolute paths or a
  `( cd X && ... )` subshell. Compile cap: 100 pcrec compiles per critic. `--emit-facts` prints to stdout and
  takes no `-o`. Pass patterns in single quotes.

## What an architecture round reviews (and does not)
The note answers "where does this feature live in TODAY's tree, and what must change shape first": a site map found
by grep, the ride-along register rows it touches, the remodels that land first, the general form and siblings, the
seams, what is deleted, what the design step must decide, the owner questions. Do NOT review an algorithm, code,
measurements or build cost: those belong to later rounds. A note that DECIDES something the design step owns (an
algorithm, a layout, a schedule) is itself a finding.

THIS IS A FIX-UP ROUND. The previous round, r210, found the note NOT READY. Revision 1 was written by a fresh
architect and carries a by-finding DISPOSITION TABLE at its top ("Revision 1: dispositions by finding"). Your
brief assigns you some of those rows: for each, check the disposition is REAL (the cited fix is in the note where
the table says, it answers the finding as r210 and the manager's ruling framed it, and its new sentences are TRUE
at T). Then review your lens's question AFRESH over the whole revision: revision 1 has a NEW frame (D185's per-stretch
admission rows instead of revision 0's host/guest), new site rows S22-S29, new proposed register rows PR-C..PR-J,
and "Remodels that land first: NONE". New text can carry new defects.

## Subject (frozen)
- The note: `docs/design/eng_compose_arch.md` REVISION 1, commit 1467fd3be (branch `lane/engcomp`, tip
  298245761 adds only the lane report). READ-ONLY COPY: `$R/R/subject/eng_compose_arch.md` (read this).
  Revision 0 (reviewed by r210): `$R/R/subject/eng_compose_arch.rev0.md`; the diff rev0 -> rev1:
  `$R/R/subject/rev0_to_rev1.diff`.
- The TREE the note was written against: T = 537d1af225d0b47a469b893ac2d296ba5c020960 (U3 3d-B's tip, lane
  u3bbfix; NOT yet on main; U3 step 4, the default flip, has NOT landed). A `git archive` export of T is at
  `$R/tree/` (built: `$R/tree/build/pcrec`). Read code there with plain `grep -rn` / `sed -n`, or with
  `git -C /home/pcrec/projects/pcrec grep -n -E PATTERN 537d1af22 -- PATHS` and `git show 537d1af22:PATH`.
  The note's appendix commands use `git -C $W grep ... $T`: substitute W=/home/pcrec/projects/pcrec.
- main HEAD at the freeze: f080f857a. Coordinator setup fact (not a finding): main is BEHIND T in src/ (T adds
  U3 3d-B in internal.h, emit_dfa.c, dfa.c, dfamemo.c, scanedge.c, facts/req.c; main has no src commit of its own
  since their merge-base). Review against T. decisions.md and plan.md last changed on main at c4340a267 (no drift
  since the note was written).

## Requirements (read-only copies in `$R/R/req/`; prefix `main__` = at main f080f857a, `T__` = at T)
- The plan row: `grep -n '^- \[ENG-COMPOSE\]' $R/R/req/main__docs_dev_plan.md`; read that row and its indented field
  lines only. Its refs likewise by their own `^- \[TAG\]` line ([ENG-ISL], [SIZE-ISLANDS], [ISL-PRICE],
  [PRIME-SPAN], [FIT-RUNG-ORDER], [ALT-ISL-HOPELESS], [UCP-LOOKBUDGET], [UCP], [ROWCONJ], [DEC-RUNG], [ENG-TDFA],
  [EFFORT-BUDGET], [PFC-WITNESS-BUDGET], [RUNG-HYB-GROW], [SIZE-KNEE], [FLAG-DEMOTE] ...). Never print a row's
  neighbours with a `sed -n` range around it.
- `main__docs_dev_pred_building_blocks.md` (§3.1, §4, §5, §7, §8, §10); `main__docs_dev_pred_to_main.md`;
  `main__docs_design_checkers.md` (GENERAL FORM and R-3 in the U3 size policy; Part 8; the u1-u9 unlocks);
  `main__docs_dev_decisions.md` (D46, D124, D129, D134, D156, D185, D204 with addendum 1, D206, and any other row
  the note cites); `main__docs_design_cls_tree_design.md` (§3.4); `main__docs_dev_guide_architecture.md` (tiers 1-4,
  "Judgement", the ride-along register; `T__docs_dev_guide_architecture.md` is identical, the register as the note
  read it); `main__docs_design_checkers_arch.md`; `main__docs_design_stream_roadmap.md` (the areas and their
  "Ride-along triggers" lines); `main__docs_dev_lanes_archbackflow_facts.md` (6c facts sheet);
  `main__APPROACH.md`; `main__plan_row_bodies_{PRIME-SPAN,UCP}.md`.
- THE PREVIOUS ROUND: `$R/R/req/r210_review.md` (consolidated findings A1-E4 and its "Manager rulings (2026-12-10
  17:40)", which BIND the revision). The r210 critic texts are in
  `/home/pcrec/projects/pcrec/docs/dev/reviews/2026-12-10-r210-engcomp/` (read only to check what a cited finding
  id asked).
- THE OWNER'S DIRECTION (2026-12-10). The launcher quotes it verbatim (its only record is the gitignored owner.md,
  which you do NOT open): "We had a set of shared blocks with predicate development. The U work was the first
  block. I want to eventually get back to that. I recognize that various changes maybe are needed like the arch
  note but I want that to be our guiding light. I don't disagree with these works and getting the steps right but
  big picture we should strive to that architecture." and his ruling "compose-first: agree (a)". The two owner.md
  lines that record them (manager's wording, snapshot): `$R/R/owner/owner_md_direction_lines_24_174.txt`.
  ONLY the `ruling` lens checks owner quotes word for word against these records; other lenses cite them as given.

## Kit (`$R/kit/`)
- `anchor_map_T.tsv`: `scripts/anchor_map.py` (on main) run over the export of T for compile.c, dfa.c, emit_dfa.c,
  emit_vm.c, dfamemo.c, frame.c, compound.c, lmwalk.c, known.c, select_engine.c, emit_iter.c, scanedge.c,
  ctxnode.c, internal.h, memfn_sites.def, registry.c (775 rows). Columns: row, pair, file, count of SAB_BEFORE in
  the file, first line, enclosing top-level definition (heuristic). For a function or range:
  `python3 -I /home/pcrec/projects/pcrec/scripts/anchor_map.py --tree $R/tree FILE:FUNC` or `FILE:START-END`.
  A binding check is found by anchor LOCATION; an identifier grep is a floor.

## DENYLIST (never open, grep or diff these; exclude them from EVERY git diff/grep)
- `docs/dev/lanes/engcomp_*` and `docs/dev/lanes/engcomp2_*` (the architects' reports, deliver and rulings files).
  They are not in `$R/tree/`; in the repo use the pathspecs `':!docs/dev/lanes/engcomp_*' ':!docs/dev/lanes/engcomp2_*'`,
  plain grep `--exclude='engcomp_*' --exclude='engcomp2_*'`. Do not read lane/engcomp's tip commit 298245761.
- `docs/dev/owner.md` (use the snapshot above), `git log` bodies (subject lines only), job logs, the box queue
  (`worktrees/.boxqueue`), other worktrees, `$R/.coord/`, `/var/tmp/pcrec-pcrec/scratch/crit-engcomp/` (the previous
  round's scratch), other critics' files in `$R` until you are done.
- Your deliver file and any `*.deliver` are INPUTS; never write them.

## Output format
- Your findings file `$R/<lens>.md` is PRE-CREATED with headings. APPEND to it (Edit tool or `cat >> file`); never
  overwrite it with Write. Append each finding THE MOMENT you have it, one append per finding.
- Each finding: id `<LENS>-n`; CONFIRMED (evidence: the command you ran and its output, or the quoted lines with
  file:line at T) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc /
  design); effort; blast radius; the note's section/row (S-number, PR-x, the disposition row's review item) or
  file:line. A finding against a ruled D-row, a manager ruling of r210, or an owner ruling cites it and argues, or
  drops. Cite plan rows by TAG, never `plan.md:<line>`; cite specs by section.
- A disposition you checked and found real goes under PROBED-AND-HELD (one line per review item), not as a finding.
  A disposition that is NOT real is a finding whose id names the review item (e.g. "REGISTER-3 (E1 disposition)").
- A deviation that has a register noted-deviation row AND is small (architecture.md "Judgement": one site, no new
  reader of another unit's structure, no seam changed) is reported NOTED with its row, not as a finding.
- Findings go under `## Findings`; `## PROBED-AND-HELD` (what you checked that held, with counts) below it; then
  under `## End` the single line `CRITIC COMPLETE`.
- Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir $R --deliver $R/<lens>.deliver <lens>` and end only
  when it prints `lanecheck: DONE rc=0` (rc=1 is a failure: fix the file and re-run).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation; the
  CRITIC COMPLETE line is the delivery. If a harness rule refuses your file write, SendMessage your findings to the
  coordinator (`crit-engcomp2`) at once, marked relayed.
