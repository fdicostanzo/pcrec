# predproc report

## STATE AT HANDOFF
OWED: none
Complete. Rulings file `predproc_rulings.md` was empty at start and at the end. No box suites run, nothing owed.

## SKILL EDITS
`.claude/skills/pcrec-predicate-manager/SKILL.md`:
- Section 1 step 0 "Heartbeat cron": one recurring `7,37 * * * *`, recreated at session start and after compaction when CronList shows none, with the verbatim prompt from the brief.
- New section 4a "Process management" (placed after the revision cycle): KEEP OR DROP, session-only crons and one heartbeat, lanewatch rather than a watcher cron, no private queue watcher (monread, monitoring.md 2.4), the stall ladder, the pre-TaskStop boxlock check, and "Waiting on" in the owner view. Pointers to monitoring.md, nothing restated at length.
- Section 3 names "Waiting on" among owner.md's sections.
- Section 6 step 4 now says CronDelete the heartbeat (CronList to find it) and any one-shot alarm.
- `.claude/skills/idle/SKILL.md` step 2: the heartbeat is named as main's, kit's or pred's. The close skill names no owners, so it is unchanged.
- `docs/dev/pred/owner.md` is gitignored (`git check-ignore` matched `.gitignore:38`), so it was left alone. The "Waiting on" section is only described in the skill and must be added by the pred session itself.

## GESTALT
`scripts/gestalt` now treats `pred` as a first-class owner (same shapes as kit):
- the usage header and the owner whitelist;
- the GONE role check, the context rows and the transcript-size rows recognize the pred role;
- the unread line is `*pred=N main=N kit=N` for pred and also shows `pred=` for the others;
- the questions row for pred reads `worktrees/pred/docs/dev/pred/owner.md` (falling back to the main tree's copy); `GESTALT_OWNER_MD` still overrides.
`scripts/INDEX.md` gestalt line names `--owner main|kit|pred`; `scripts/CLAUDE.md` lists no owners, so it is unchanged.
Verified: `--owner main`, `--owner kit` and `--owner pred` all rc 0. Main's output against main-tree gestalt, captured back to back with `--all`, differs only in volatile fields (load, watcher count, CI age) plus the new pred context rows and the added `pred=0` on the unread line, which is the intended change. Pred's questions row read "2 unanswered" from its own owner.md. gestalt has no selftest; `tests/doc_lint/run_doc_lint.sh` only mentions it in a comment.

## CHECKS
- `make -s test-plan-lint`: PASS (2 checks, 0 failed).
- `scripts/check_claudemd_size.sh --all`: 483 files within limits.
- `bash -n scripts/gestalt`: ok.
