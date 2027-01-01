LANE wordcause (opus): why unit C's text is slower than main's on word lists in varied prose

Read docs/dev/lanes/BOILERPLATE.md FIRST and follow it.
Scope: only /home/pcrec/projects/pcrec (pcrec-bench read-only); scratch only under $PCREC_TMPDIR/scratch/wordcause/. Worktree: worktrees/wordcause (branch lane/wordcause, from lane/walkerc 24dba90f4).
OWNER, 2027-01-01, asked whether to hold unit C (the DFA writer's third part) until the cause of the word-list slowdown is looked for: "Yes let's look for the cause." D233: a timing loss goes to him with its
exact cause, read from the emitted code and checked by changing ONE thing.
THE FACTS: docs/dev/lanes/walkerfix_wide.md, section "Timed", and walkerfix_evidence/wide_cycles_gcc.txt (text W3 = 64 different pieces of prose, S = short). gcc -O2, cycles a byte on W3, main / unit C:
`^.*(..)` 8 words 13.2 / 14.4, 20 words 17.1 / 15.2, 80 words 16.3 / 19.3; `\G.*?(..)` 80 16.1 / 19.0; `^[a-z]*(..)$` 8 17.2 / 18.9, 20 17.9 / 20.8, 80 19.6 / 22.6. Wrong guesses a call at `^.*(..)` 80: 1248 / 1474.
Form `table` (main's address tables inside the new writer) does NOT bring it back (18.9): so the jump's kind is not the whole cause.
QUESTIONS, in order:
 1. What differs between main's text and `table`'s, and main's and unit C's, on `^.*(..)` at 80 and at 8 words? Read the emitted C and gcc's assembly for the hot states: the shared skipping loop (`while (at < end && set[..]) at++`, which main's walker has no line of in the
    8-word text I read), number of jumps a byte, where the end test and the accept record stand, state order, what gcc merged or duplicated. Main's states look like one indirect jump each, with the accept and end tests in the state.
 2. Which ONE difference carries the loss? Hand-edit the emitted C, one change a variant, answers checked against the unedited text; time main, unit C and the variants in the same run, with a twin of each for noise, `perf stat` cycles and branch misses beside. Write the prediction for each
    variant BEFORE its cycles. A cause is accepted only if undoing it in unit C's text gains, and doing it to main's text loses, each by more than the noise. Why is 20 words a GAIN while 8 and 80 lose: the cause must explain it.
 3. If the cause is found: what would mend it in the one writer, as a row of way_forms[] or stay_forms[] (src/gen/state_code.c) with a condition read from the state? What does it do to the short texts, which unit C wins, and to the other patterns with a wide state (`^\p{L}+`, `.*&~.*healthcheck.*`)? Lines, range, gcc time.
    DESCRIBE it; build nothing under src/. If it is not found, say what was ruled out and by which number.
NO BUILD GO. Nothing under src/, tests/ or docs/spec changes; lane/walkerc is not touched. gcc decides; clang is a side line.
BOX: shared, by day; lane mechblind runs heavy jobs under scripts/boxlock. Time on one core, short runs (each script about a minute), twins in every run; drop a run whose twins differ by more than half the effect. Nothing of yours runs after 19:45 (the owner's evening); what needs a quiet box is named in the
report as one job for after 01:30. Trees through scripts/borrowtree, never a hand-made export.
POPULATION: the ten lists above plus two with an intersection (`A&B`) whose states are wide.
STOP RULE: a wrong answer in either text: stop and report at once. TIME: a first answer by 15:00, even if it is only what was ruled out.
DELIVER: docs/dev/lanes/wordcause_deliver.txt (written). End only on `lanecheck: DONE rc=0`.
REPLY: under 1.5k chars, a SendMessage to the manager, complete on its own, then END.
