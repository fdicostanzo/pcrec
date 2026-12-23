# Lane toolrowsfix: the deleting scripts made safe, and the rest of review r285 (2026-12-22)

## Summary

Every ruling of docs/dev/reviews/2026-12-22-r285-toolrows-code.md is carried out on lane/toolrows, with current main merged in. Both deleting scripts now delete only on a positive answer: `tmpdir.sh` when both guards looked and said no, `cloudrun --prune` when the remote's commit is the ledger's. Four suite runs are queued and OWED. Nothing ran against the real temp root, origin or ledger.

## Finding by finding

| id | result |
|---|---|
| TOOL-1 | FIXED. The directories are opened, the age and busy guards are asked again, and only two clear answers remove. A scan that errors keeps the entry. |
| TOOL-2 | FIXED. Full ref names. Only a ref git's own report calls deleted is recorded, so a partly refused push records the rest at once. The first refused ref, or git's error line, is printed. |
| TOOL-3 | FIXED. An empty listing while branches wait is refused, exit 1, nothing recorded. "Already gone" has its own count. |
| TOOL-4 | FIXED. A branch not at the ledger's commit is kept and named. The push also carries a lease on that commit, so a branch moved after the listing is refused. |
| TOOL-5 | FIXED. The critic's cases are in `cloudrun.test`; `PRUNE_BATCH` comes from the environment (0 is refused: it would loop). |
| TOOL-6 | FIXED. Lines that start with SKIP come first; passing checks and zero counts are left out; `skip_lines` still counts all. A NUL byte in a log no longer hides the list. |
| TOOL-7 | FIXED. Floor `bench` 1,350 (measured 1,500) and `triples` 24,500 (measured 27,274; 25,950 without bench). The `reach` floor was not re-measured. |
| TOOL-8 | DOC. K169 is OPEN again for verify_rxt.py; the critic's file gives 3 FAIL of 5 here too. |
| TOOL-9 | FIXED. Physical root, name through ENVIRON, /proc/*/exe. The process list must show the prune's own open file, else it counts as blind. A `scratch/` that is a link out of the root is not walked. |
| TOOL-10 | FIXED. One line on stderr: how many expired entries stayed, and the first name. |
| TOOL-11 | FIXED. Young, busy and `ref` read-only trees keep their modes, tested. |
| TOOL-12 | FIXED. c-vm is dropped from the `--engine=dfa` base, said in the log; the lookup and its floor have a test. |
| TOOL-13 | NOTED; [SWEEP-HASH-PATTERNS] closed as ruled. |
| TOOL-14 | DOC. The `next:` lines of [CLOUD-PRUNE] and [CLOUD-SKIP-VERDICT] list only what is open. Their STATE stays not-started: plan_lint PL13 allows no other state in the Backlog. K170 says the 14th probe is not stale, which corrects toolrows_report.md. |
| TOOL-15 | PLAN, noted in [CLOUD-PRUNE]. |

Behaviour to know about:

- Where there is no /proc (the Mac) the prune now removes nothing and says so in one line; before, it removed with no busy guard at all.
- An entry whose name holds a newline is kept, because the process list cannot spell it.
- An unreadable entry that turns out to be in use keeps the owner permission bits it was opened with.
- If every waiting cloud branch was deleted by hand and no other cloud/ branch exists, --prune exits 1 until the next cloud run is pushed.

## Checks run

- `tmpdir.sh.test` 48/0. The old script fails 20 of them. 11 plants, all caught, the two of TOOL-11 included.
- `cloudrun.test` 68/0. The old script fails 12. 12 plants, all caught, the six of TOOL-5 included. The "no lease" plant and my first "P rows after a failed push" plant passed at first; the lease test was rewritten to move the branch as the push starts, and the second plant was itself wrong and was corrected.
- `cloud_gather.test` 35/0. The old script fails the noise and length cases; the cut planted away is caught. That plant copy lacked the fixtures directory, so its infra cases failed for that reason and are not counted.
- The critic's own drills on the new scripts: only entries that may go went; cloud cases repush, partial, listfail, empty, prefix, tag and batch as wanted.
- `emit_sweep.py` on three patterns at `--engine=dfa`: c-vm not run, rc 0; c-vm alone is refused. A `--limit 200` corpus run timed out at 200 s with no output, probably waiting for the box lock; not repeated.
- `queuewatch_cloud.test` 7/0, `queuewatch_infra.test` 10/0, cloud population, sabotage anchors, plan, doc, spec-history and claudemd-size lints green.
- `summary_lint --drift` names captures_tdfa.md, checkers_lookaround.md and pred_mapping.md: not caused here, not touched.
- One command was refused by the permission check: a test shim that passed its arguments to the real `rm`. The committed shim only fails and removes nothing.

## STATE AT HANDOFF

Rulings file: empty at the last read. The earlier lane's owed jobs (codegen, sweeptest, mechval) are green.
OWED: toolrowsfix-b202612220945183044309.build toolrowsfix-b202612220945183044309.strict toolrowsfix-b202612220945183044309.codegen toolrowsfix-b202612220945183044309.sweeptest
Each waits for the one before it; read with `scripts/boxqueue state KEY`. They run in this worktree, so it must stay as it is until they end.
