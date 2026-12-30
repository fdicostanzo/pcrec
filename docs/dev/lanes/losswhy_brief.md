LANE losswhy (opus): the exact cause of each remaining group-timing loss
Read docs/dev/lanes/BOILERPLATE.md FIRST and follow it.
Scope: only worktrees/losswhy (branch lane/losswhy) and /var/tmp/pcrec-pcrec/scratch/losswhy/. No `rm` on a variable or glob, no `rm -r`.

TASK: the night of 2026-12-30 timed groups on the DFA two ways. Name the cause of each loss below, read from the emitted C and the machine
code, and SHOWN by changing one thing in the emitted text (D233). TIER: opus.
 A. moving groups (`--engine=dfa`), docs/dev/lanes/groups1_evidence/table.txt: email-loops 2,325 -> 4,173 ns and iso8601-moment 3,660 -> 4,767
    (spoiled text); comma-8-lazy 3,175 -> 5,175 and log-class 1,610 -> 1,744 (one match behind prose); comma-8 2,643 -> 3,138,
    comma-8-lazy 2,544 -> 2,988, dots-any-8 1,095 -> 1,352 (no match). The DFA without groups is as slow in all but dots-any-8.
 B. fixed places, docs/dev/lanes/capnight_evidence/night_2026-12-30/verdict1.txt: `(b|c)` and `([+-])\d` on dense text, `(a)++` dense,
    `(\p{Lowercase}+)\p{Uppercase}`, `((?:a(?!b)|ab)(?:cd){0,3}b)` (5 %), and the rest of `\b(\w\w)\b` (the hop is only part of it).
INPUTS: capnight_evidence/cure_2026-12-30/ (README and the scripts: the method, and what is already explained: do not redo it);
loopwhy_report.md; groups1_evidence/ (build.py, drv.c); the night's built programs in /var/tmp/pcrec-pcrec/scratch/capnight/night2 (READ ONLY).

RULINGS ALREADY MADE: D233 (a loss goes to the owner only with its exact cause); absolute units (cycles and ns a match, before and after, noise
beside). One bounded effort: 90 % is enough, name what stays open.
RULINGS FILE: worktrees/losswhy/docs/dev/lanes/losswhy_rulings.md
IDS YOU MAY USE: none. ARCHITECTURE NOTE: none: not a feature.
NO BUILD GO: measure only; no edit under src/, cli/, lib/, memfn/src/.
STOP RULE: a cause that needs a design is named, not designed.
PREMISE TEST: rebuild one program of each group and read the night's figure again within 15 %.
BOX: free until 20:00 on 2026-12-30, shared with two lanes: at most 6 niced processes; timings on one pinned core, layouts at least 5; each
script about a minute. No full suite.
DELIVER: losswhy_report.md, at most 90 lines: a table (pattern, text, before, after, cause, the one change that shows it, cycles after it),
then for each cause: does the pattern WITHOUT groups pay it today, how many corpus patterns have that shape (counted by compiling), and what
would repair it in one sentence. Plain words. `scripts/lanecheck losswhy` passes, committed, then end.
