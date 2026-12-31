LANE k279 (sonnet): is a prefilter with collapsed counts worth keeping?
Read docs/dev/lanes/BOILERPLATE.md FIRST and follow it.
Scope: only /home/pcrec/projects/pcrec (your worktree) and scratch under /var/tmp/pcrec-pcrec/scratch/k279/. Worktree: /home/pcrec/projects/pcrec/worktrees/k279 (branch lane/k279). First command there: `git rev-parse --show-toplevel`.

TASK: measure, build nothing. When a pattern's exact machine is too large, pcrec builds its prefilter with the counts collapsed (stamp RX_VM_PREFILTER_LANG "count-collapsed": `{1,50}` becomes "one or more"). On `(?:\p{L}{1,50} ){3}` that filter makes the search grow with the square of the text (57,842 M instructions against 213 M without it, 60,000 letters and one space). Answer: on which patterns does a collapsed filter pay, on which does it lose, and does one fact known at compile time separate them?
TIER: sonnet.
INPUTS: K279 and K195 in docs/dev/known_issues.md (main's copy is newer than yours: read it at /home/pcrec/projects/pcrec/docs/dev/known_issues.md); docs/design/search_reread.md; where the collapse is chosen: grep "count-collapsed" in src/. docs/spec/tuning.md on the prefilter's language.

RULINGS ALREADY MADE:
- K195's general cure by counters or budgets is closed after three versions. Do not design one, and none with a memory ([SCAN-MEMORY] is parked).
- D203: a bug's fix is stated for its class. A loss is reported with its exact cause (D233). Numbers in absolute units (instructions a text byte), before and after, never percentages alone.
- No answers may move; speed of an existing pattern must not get worse without the owner's word.

NO BUILD GO: measure only. src/, cli/, lib/ and memfn/ stay untouched.

STEPS
1. Census: compile every distinct corpus pattern and every pcrec-bench pattern, byte and utf8, default options, `--features all`. List those stamped count-collapsed, with the collapsed counts and what follows them. Say how many there are of how many. (tests/ has listing tools: `build/pcrec --list-source`; `scripts/INDEX.md`.)
2. For each (at most 60; if more, a stated sample) three programs: default, `-fno-prefilter`, and where it exists the exact filter with raised limits. Instructions a byte (`perf stat -e instructions:u`) on: a text without a match, ordinary prose, a text with matches, and the text that hurts (a long run of the repeated set, with every byte the pattern needs present at the end). Two sizes each, so growth shows.
3. The rule: does a fact known at compile time (a bounded repeat became unbounded; the set repeated is wide; a separator follows) separate the winners from the losers? State the rule, then test it on patterns you did not use to find it. If none does, say so.
PREMISE TEST: reproduce the table in K279 for 7,500 and 15,000 letters (930 and 3,661 M; 27 and 53 M). If not, stop and report. Note: the text must hold a space, or both programs stop at once.
STOP RULE: fewer than 5 collapsed patterns in both populations: report that and stop after step 2.

IDS: none.
ARCHITECTURE NOTE: none: a measurement.
BOX: R-1 in your rulings file: nothing computes from 00:55 to 02:00. At most 4 niced processes otherwise. Every command of uncertain length under `timeout`. Instruction counts only, no timings.
OWED RUNS: none.
DELIVER: docs/dev/lanes/k279_report.md (at most 90 lines, answer first, plain words), evidence in docs/dev/lanes/k279_evidence/ (scripts and result tables, under 300 KB), the CLAUDE.md or index lines BOILERPLATE.md asks for, `Patterns for the suite` listing every pattern worth a test. Check with `scripts/lanecheck k279`, commit, then report in at most 10 lines and end.
