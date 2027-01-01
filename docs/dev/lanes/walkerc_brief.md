LANE walkerc (opus): the `^` walker moves to the one writer (unit C)

Read docs/dev/lanes/BOILERPLATE.md FIRST and follow it.
Scope: only /home/pcrec/projects/pcrec (and pcrec-bench, which this lane does not touch); scratch only under
$PCREC_TMPDIR/scratch/walkerc/. Worktree: /home/pcrec/projects/pcrec/worktrees/walkerc (branch lane/walkerc, from main 51e381969).

TASK: build unit C of docs/design/dfa_engine/one_writer_design.md (rev 3, sections 2 to 9): `emit_attempt` gives records to
src/gen/state_code.c and its own printer, tables, columns, `uncopyable` and P2 go; section 3's spelling and the shared matchers
for both customers; the test-only lever `walker-loops`; every reader of section 9; spec, abi, register. TIER: opus.
INPUTS: the design; docs/dev/lanes/onewab_report.md "What unit C needs" (seven points); register row 64, src/gen/CLAUDE.md;
docs/dev/lanes/onewriter2_evidence/ (`trial.diff` is the trial compiler, `ana.py`, `VERDICT_RULE.md`) and onewriter3_evidence/;
review r445 (F9) in docs/dev/reviews/. The trial was cut from an older tree: read it, do not apply it blind.

RULINGS ALREADY MADE:
- D255 (Frank 2026-12-30), points 1 to 4, in decisions.md: the 13 cells named in `ana.py` may lose up to 1.5 cycles a call, median less the
  twin's; the lost range is accepted, no corpus pattern may move to the VM; combined passes, match-here as code and islands are NOT in the go.
- D254: combined passes are a named future customer: leave the records room, build nothing for them.
- D252: no decision reads which compiler will be used. D186: the text change is a choice change, timed per regime.
- r445 F9: FIRST, a field of `CodeMachine` that says every byte can come, read by the record check alone.
- The group step stays ONE function; the entry `switch` is withdrawn.
RULINGS FILE: docs/dev/lanes/walkerc_rulings.md in this worktree (gitignored: `ls`). Re-read at every checkpoint.
IDS YOU MAY USE: abi 122 (121 on main); sabotage S6090-S6119; no D, K, I or R number (ask).
ARCHITECTURE NOTE: docs/design/state_code_arch.md, ACCEPTED (r419).
BUILD GO: Frank 2026-12-30, D255: "walker-build: yes. And congrats!", to units A, B and C.
STOP RULE: if the design or a measurement contradicts this brief, or a premise fails, stop and report. A wrong answer anywhere is a stop.
PREMISE TEST: at the branch point, `emit_attempt` is the only printer of `%s_s%d` beside state_code.c (tests/core/label_printers.tsv), and
492 or more corpus artifacts carry `RX_DFA_SCAN "attempt"`.
TODAY NUMBERS: every "today" number carries its command.
POPULATION: the design's walker patterns; `hard.py`; tests/mixed/ (`mixed_set.py --list`); AND new `^(?:A&B)$` and `^(?:A&~B)$` shapes, `\G`
with both, groups at fixed places, moving groups, no groups, `\b`, counted repeats, utf8 and (*UCP). Count per kind BEFORE the run; 0 is
named with its reason or gets patterns. The same set goes to the timing, not only to the answers.

GATE: the design's section 8, "Unit C's gate", all of it except the speed run. Parallel where the parts do not depend on each other.
For the SPEED run prepare everything and do NOT time: new seeds, the rule text with D255's exception committed BEFORE any cycle is read, one
command per leg, a dry run, an estimate of its minutes; the manager runs it in a night window.
BOX: shared. Use at most -j8. A timing of another lane runs tonight, some time between 00:30 and 04:00: a ruling in your file names the quiet
window about 30 minutes ahead; then nothing of yours may run until the lifting ruling. So re-read the file before each run over 2 minutes.
LANDING NEIGHBOURS: the kit's U3 and two test branches land on main tonight; merge main once before your final commit, then re-run what it touches.

OWED RUNS: none on the box. Cloud, from the final commit, owner walkerc, explicit sha: test, recidentity, axes, asan, ubsan, mechrows (new and
re-aimed rows). Prove each with its `git ls-remote origin 'refs/heads/cloud/walkerc/*'` line; do not wait for verdicts.
DELIVER: docs/dev/lanes/walkerc_deliver.txt (written): report docs/dev/lanes/walkerc_report.md; sections Summary; What changed; Movers and answers;
Population; Checks and planted bugs; Limits; What the timing needs; For the landing; STATE AT HANDOFF; commit yes; owed none. End only on
`scripts/lanecheck` printing `lanecheck: DONE rc=0`. Commit work in progress often.
REPLY: under 2k chars, a SendMessage to the manager, complete on its own, then END. No compiler or suite time in the manager's session.
