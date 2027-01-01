LANE walkerfix (opus): review r453's findings on unit C, the loop row for few bytes, and a study of states with many ways

Read docs/dev/lanes/BOILERPLATE.md FIRST and follow it.
Scope: only /home/pcrec/projects/pcrec; scratch only under $PCREC_TMPDIR/scratch/walkerfix/. Worktree: /home/pcrec/projects/pcrec/worktrees/walkerc,
branch lane/walkerc at 10862f3e1 (the earlier lane has ended; its report is walkerc_report.md, its scripts walkerc_evidence/). TIER: opus.
INPUTS: review r453 with main's rulings at its end, in the MAIN checkout: /home/pcrec/projects/pcrec/docs/dev/reviews/2027-01-01-r453-walker-unit-c.md, critic
texts beside it, plants in /var/tmp/pcrec-pcrec/scratch/crit-walker-unit-c/plants/ (`coord-fewstay` is the trial of part 2). Design: one_writer_design.md rev 3.

TASK, in this order, a commit for each part:
1. F4 to F9, F11 to F18 as ruled. F4's five patterns and the start's text check; a sabotage row each for the newline's atom, the matcher's compare, the
   start's dropping. F19 and F20 as PLAN rows with their triggers.
2. F1(c), first half: a stay of one or two bytes beside three ways or more is a plain way, no loop. A row of the loop's choice with its reason, not a special
   case; the two numbers are suspect constants: say what was tried around them (1, 2, 4 bytes; 2, 3, 5 ways) in instructions on F1's family and on the
   corpus walkers, and what the corpus texts that move gain or lose. Answers equal as the gate asks (`movers.py`, `arms.py --check`, hard patterns).
3. F1(a): the family `^.*(?:w1|..|wN)`, `\G.*?(..)`, `^[a-z]*(..)$` at 8, 20 and 80 words, two texts each, joins the timing cells, the frozen rule (as a dated
   addition, committed BEFORE any cycle is read) and section 6's table. F2's cell too. List per form of the text which cells reach it and its widest case (SC-65).
4. F1(c), second half, a STUDY, no build in src/: a state of many ways. At least two forms: (i) today's address table, as a row of the ONE writer, chosen
   by the number of ways, with row P2's problem (gcc must not copy such a function) answered; (ii) ways that are mostly another state's go through that state.
   Per form: largest N on the DFA, gcc -O2 seconds at 20/40/80/160, text bytes, instructions on two texts, what it costs the other languages later (D254,
   the plan-as-text seam) and how many lines of the writer. A trial lives in scratch. Write it to docs/dev/lanes/walkerfix_wide.md, with a recommendation, one page.
NOT YET: the merge of main, abi 125, count pins, shards, the cloud runs and the timing wait for R-72 on main; a ruling in your file says when. If it comes
while you work, do walkerc_report.md's STATE AT HANDOFF points 1 to 6 after part 4; if it does not, end without them.
RULINGS ALREADY MADE: D255 (the lost range it accepts does NOT cover F1's family: nothing you write may say so), D254, D252 (no decision knows a compiler), D186,
D207, D216 (never rm on a variable, glob or $(...)). RULINGS FILE: walkerc_rulings.md; re-read at every checkpoint. ARCHITECTURE NOTE: docs/design/state_code_arch.md.
IDS YOU MAY USE: S6106-S6109; no D, K, I or R number.
BUILD GO: D255 for parts 1 to 3; part 4 has none.
STOP RULE: a wrong answer anywhere; part 2 losing instructions on more corpus walkers than it gains; a corpus pattern moving to the VM.
PREMISE TEST: `^.*(?:w1|..|w400)` is on the DFA on b7e963b89 and on the VM on your branch.
POPULATION: as r453's answers lens had it: corpus walkers, tests/mixed (`A&B`, `A&~B`), moving and fixed groups, \G, \b, utf8, (*UCP), F1's family. Count per kind.
BOX: shared, at most -j8; no timing tonight: count instructions, never cycles. Long runs detached.
OWED RUNS: local: codegen, core, partlayout, strict and the sections your rows touch. No cloud before the merge.
DELIVER: docs/dev/lanes/walkerfix_deliver.txt (written). End only on `scripts/lanecheck` printing `lanecheck: DONE rc=0`.
REPLY: under 2k chars, a SendMessage to the manager, complete on its own, then END.
