LANE k287 (sonnet): every temporary file of the test scripts goes under the temp root, and a check refuses a bare mktemp

Read docs/dev/lanes/BOILERPLATE.md FIRST and follow it.
Scope: only /home/pcrec/projects/pcrec; scratch only under $PCREC_TMPDIR/scratch/k287/. Worktree: /home/pcrec/projects/pcrec/worktrees/k287 (branch lane/k287,
from main c51bc6c0a). TIER: sonnet.
TASK: K287 (docs/dev/known_issues.md), as a CLASS (D203). On the Mac `mktemp` without a template ignores TMPDIR and writes under /var/folders, outside the temp root.
DO:
1. CENSUS by grep over tests/, scripts/, memfn/, tools/, examples/, the Makefile and .github/: every `mktemp` with no template under the root, every python `tempfile` call
   and `mkstemp` whose directory can fall back off the root, every script that runs mktemp before scripts/tmpdir.sh is sourced. Count per kind and directory; today about 158.
2. ONE helper or ONE spelling, from what scripts/tmpdir.sh already gives; say which and why in one line. A script run on its own, TMPDIR unset, must land under
   the root too (the kit's slip of 2027-01-01: one section of run_landmark_walk.sh run by hand used /tmp).
3. Convert every site by a small script, not by hand; the diff changes nothing else. Traps and clean-up lines keep their exact variable (D216: no new `rm` on a
   variable or glob; where one stands today, leave it).
4. THE CHECK: the temp-root census of `test-gentimeout` (read how it works first) refuses a bare one; planted controls for each kind, and one sabotage row from S6125.
5. PROOF on this box: run the touched sections with a fake `mktemp` first in PATH that behaves as the Mac's does (ignores TMPDIR without a template and writes into a marked
   directory of yours); after them that directory is EMPTY. Name each script the proof did not reach.
6. K287 FIXED in known_issues.md; NOTES.md or docs/testing.md where the rule for a new script belongs, in one sentence.
RULINGS FILE: docs/dev/lanes/k287_rulings.md (gitignored; re-read before every run). IDS: K287, S6125, S6126. BUILD GO: a bug, standing (D203).
LANDING NEIGHBOUR: lane/walkerc edits tests too (tests/partlayout, tests/mech, tests/codegen): whoever lands second merges; do not touch logic, only temp paths.
STOP RULE: a script whose behaviour would change on Linux. PREMISE TEST: the count of step 1 is over 100.
BOX: shared, at most -j6; a timing may come between 01:00 and 05:00 of the next night, never before.
OWED RUNS: local: strict, codegen, gentimeout, doc-lint, the sections of step 5. Cloud from the final commit, owner k287, explicit sha: test, mechrows (your row). Prove
each by its `git ls-remote` line; do not wait for verdicts.
DELIVER: docs/dev/lanes/k287_deliver.txt (written). End only on `scripts/lanecheck` printing `lanecheck: DONE rc=0`.
REPLY: under 1.5k chars, a SendMessage to the manager, complete on its own, then END.
