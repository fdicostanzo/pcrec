LANE mechblindfix (sonnet): the fixes of review r456 on lane/mechblind

Read docs/dev/lanes/BOILERPLATE.md FIRST and follow it.
Scope: only /home/pcrec/projects/pcrec; scratch only under $PCREC_TMPDIR/scratch/mechblindfix/. Worktree: worktrees/mechblind (branch lane/mechblind, 26bc0aef7; its lane has ended).
INPUT: the review, /var/tmp/pcrec-pcrec/scratch/crit-mechblind/findings.md (r456, one critic), and its probes beside it. TIER sonnet. IDS none new (K291, K292 get a line each).
RULED by main:
 F1 FIX: score_arm itself: a recorded 124 (or the watchdog's kill code) with no failing line of its own is a timeout, for every script, without a list; and run_window_twin.sh prints the phrase. A selftest row that fails without the fix.
 F2 FIX: the twin's counter must go in exactly once in every artifact stamped VM_SEARCH "vm", else red. Prove it with the critic's misspelled replacement (twin_mut.py).
 F3 FIX: any extracted line that is neither the phrase nor make's `*** [` is a failure; the sections are named when more than one went red. Case in cloud_gather.test.
 F4 RULED: the job's limit moves, not the suites': in cloud_kinds.tsv `test` 240 min, `ubsan` and `asan` 150 min (a limit costs nothing when it does not fire). Add to the kinds' existing check that each kind's step is above the sum of the suite limits named in its shards, if that is a few lines; if not, a comment at both ends.
 F5 FIX: the rc=none branch prints the FAIL lines it holds.
 F6 FIX, small: a floor in the form census on artifacts with prefilter hybrid AND VM_SEARCH "vm"; utfcheck's hybrid config gets the deny as a second config, or its name corrected.
 F8 DOC: say which figures are cut runs. F11: S3077's REACH also shows an admitted handoff. S4481: a line in its header. F10 NOTED.
 F7, F9 NOT YOURS (F7: one shared helper later; say so in K292's entry as open).
NEIGHBOURS: lanes r69pins and freshtext use the box; job 105 of the queue compiles on 12 cores today.
PROOF: every changed check red on its plant and green clean; S4481, S3077, S780 DETECTED again; strict; lints; cloud_gather.test; the matrix's selftest. At most 6 cores, heavy runs under scripts/boxlock; nothing of yours runs after 19:30.
OWED RUNS: cloud from the final commit, owner mechblind, explicit sha: test, mechrows (the same eight rows). The old two runs are cancelled. Prove each by its `git ls-remote` line.
DELIVER: docs/dev/lanes/mechblindfix_deliver.txt (written). End only on `lanecheck: DONE rc=0`.
REPLY: under 1k chars, a SendMessage to the manager, complete on its own, then END.
