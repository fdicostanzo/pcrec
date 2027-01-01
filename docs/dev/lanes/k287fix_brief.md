LANE k287fix (sonnet): review r455's findings on K287, then the cloud

Read docs/dev/lanes/BOILERPLATE.md FIRST and follow it.
Scope: only /home/pcrec/projects/pcrec; scratch only under $PCREC_TMPDIR/scratch/k287fix/. Worktree: /home/pcrec/projects/pcrec/worktrees/k287 (branch lane/k287 at 31ba95571). TIER: sonnet.
READ: /home/pcrec/projects/pcrec/docs/dev/reviews/2027-01-01-r455-k287-tmp-root.md (my dispositions) and its findings.md; k287_report.md.
DO, each as its FIX-NOW line says:
F1 both C files: a helper-free mkstemp under $TMPDIR, unlinked at once, and an error that is seen; grep for tmpfile, tmpnam, tempnam in tests/ memfn/ tools/ cli/ src/ lib/ and add that C kind to the
   census with a planted control (the files pcrec emits are not scanned). F2, F3, F5: the scanner, one planted control each. F4: the blind-spot list. F7: one stderr line when
   keep_tmpdir.sh replaces a caller's directory (check that no test compares that stderr), run_g2.sh's dead guard and header. F8: the sentence.
Keep it small: no new mechanism beyond these. k287_report.md gets a short section "Review r455".
STOP RULE: a script whose answers or output change on Linux other than F7's line. IDS: none new.
BOX: shared, at most -j6, heavy runs through scripts/boxlock. LANDING NEIGHBOUR: lane/walkerc (not yours).
OWED RUNS: local: strict, test-core, test-possessify, test-gentimeout, test-codegen, doc-lint. Cloud from the final commit, owner k287, explicit sha: test, mechrows S6125,S6126 (I cancelled
the earlier two). Prove each by its `git ls-remote` line; do not wait for verdicts.
DELIVER: docs/dev/lanes/k287fix_deliver.txt (written). End only on `lanecheck: DONE rc=0`.
REPLY: under 1k chars, a SendMessage to the manager, complete on its own, then END.
