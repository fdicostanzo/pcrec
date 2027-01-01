LANE walkermerge (sonnet): unit C takes main in, its pins and its gate; the night's timing is prepared, not run

Read docs/dev/lanes/BOILERPLATE.md FIRST and follow it.
Scope: only /home/pcrec/projects/pcrec; scratch only under $PCREC_TMPDIR/scratch/walkermerge/. Worktree: /home/pcrec/projects/pcrec/worktrees/walkerc, branch lane/walkerc
at 68dd39b67. TIER: sonnet. Main is c51bc6c0a and holds BOTH K290 (abi 123) and R-72 (abi 124); R-10's wait is over.
TASK: walkerc_report.md STATE AT HANDOFF, points 1 to 7, with the three changes walkerfix_report.md names. In short:
1. `git merge main` ALONE in its command; conflicts known: abi_changelog.md, claude_md/docs__dev__lanes.md, tuning.md, run_recursion_identity.sh, S693. The branch's own range test in
   emit_attempt goes (K290's stands at the front of attempt_entry); r453 F3's `_match` case from SIZE_MAX - k on a moving-group pattern; the comment that callers' tests are relied on.
2. abi 125, every reader by grep, the changelog entry as F14 wants it. 3. Identity pins. 4. Count pins (regen_pins, lookaround section 1, the stamp manifest row, startset's mover
   manifest), shards for mech and axes. Each moved number is READ and given its reason, never bumped.
5. The gate again on the merged tree: movers, arms --check, hard, limits; and `\G` from beyond the end and near SIZE_MAX under ASan. The base is main c51bc6c0a.
6. Cloud from the final commit, owner walkerc, explicit sha: test, recidentity, axes, asan, ubsan, mechrows (S6090-S6109 and the re-aimed ones). Prove each by `git ls-remote`.
7. TIMING, PREPARE ONLY: base and new programs built from the merged tree, the frozen rule unchanged but for the base's sha (a dated line, before any cycle), one queue job per leg with
   a dry run and its minutes, `boxqueue: not-before` 2027-01-02T01:05. Do NOT queue it: the manager does.
RULINGS ALREADY MADE: D255; the word lists (r453 F1) are a question now with the owner: write nothing that says they are accepted. RULINGS FILE: walkerc_rulings.md.
IDS YOU MAY USE: abi 125; no new S, D, K, I or R number. BUILD GO: D255.
STOP RULE: a wrong answer; a corpus pattern moving to the VM; a conflict in src/ whose right side you cannot name from K290's or R-72's report.
LANDING NEIGHBOUR: lane/k287 changes temp paths in test scripts; not yours. BOX: shared, at most -j8.
DELIVER: docs/dev/lanes/walkermerge_deliver.txt (written). End only on `lanecheck: DONE rc=0`.
REPLY: under 2k chars, a SendMessage to the manager, complete on its own, then END.
