# u3land — landing of [ENG-TDFA] U3 (lane/u3tri) onto main

## Summary

Merged lane/u3tri (tip d4834d507, 19 commits) into lane/u3land (at main df6c3409c) as merge commit 85276a05d.
One conflict, in the append-only lanes history index, resolved by the brief's rule. `make -j2`, `make strict` and
`make -s test-plan-lint` are green. `make test` on the merge is QUEUED as box job `100-main-u3land-test` (not yet run).
The merge VERDICT is the manager's, conditional on that job's green.

## Merge

- Premise: HEAD = df6c3409c (main's tip); `HEAD..lane/u3tri` = 19 commits.
- `git merge --no-ff lane/u3tri`, alone: auto-merged docs/dev/plan.md; CONFLICT only in
  docs/dev/history/claude_md/docs__dev__lanes.md (append-only index). Deleted the three marker lines
  (`<<<<<<< HEAD`, `=======`, `>>>>>>> lane/u3tri`), kept both sides' lines; zero markers remain.
- Merge commit 85276a05d (pre-commit staged checks: 61 passed, 0 failed).

## Checks

- `nice make -j2`: rc 0.
- `make strict`: "whole tree compiles clean with -Werror -Wshadow; the kit's target table check passes", rc 0.
- `make -s test-plan-lint`: PASS (plan.md lints clean; selftest 45 plants, 18 of 18 rules; checks passed 2, failed 0).
- The first attempt of build/strict failed only because `PCREC_TMPDIR` was unset in my shell (log redirect); rerun
  with it set was green.

## Register and plan text

For the manager to paste (plan.md and architecture.md NOT edited by this lane).

[ENG-TDFA] `next:` U3 status line:
"U3 LANDED (merge of lane/u3tri, lane/u3land 85276a05d; make test queued as 100-main-u3land-test, verdict owed):
the `group_offsets` fact (dark, no emitted byte moved), code round r240 (READY WITH LISTED FIXES); the r240 fixes
(lane tdfau3fix: F1 reason order ruled, F2 spec §4.1.2 para 5b, F3 sabotage rows S4552-S4554 for rows (9)/(10)/the
DELIVERS arm, F4 `go_visit` on the one `pcrec_live_arm` switch, F5 pinned manifest counts, F6 arena element arrays,
F7/F8 design rev 3 addendum §12, F9 checks, F10/F11 plan notes, F12 register row 55); the u3tri fix (cloud red on
test-cpset-structure [5b]: `A_WCLASS` shared an arm with `A_CLASS` in `go_note` and `go_body`, src/facts/groups.c;
unreachable arms, no wrong offset; `A_WCLASS` given its own arm in both, census 2 shared runs -> 0, emitted bytes
identical). Cloud: make test run 49683292331 and 11 mech rows run 49683377098 green at aff17f544. Next: U4."

Register row 55 (architecture.md, "One per-group E1 record"), state: unchanged `open (r240 F12, 2026-12-15)`; U3's
landing leaves it open (nothing built on it yet; trigger [GROUP-DEMAND]'s build, D208 (1)). Suggested suffix:
"open (r240 F12, 2026-12-15; U3 landed, `group_offsets` is the record's first column set)".

Note to add on U4: "U4 needs re-sizing for its composition-listing surface" (U4 owns a NEW surface, CLI + facts_listing.md
hunk, so `--emit-facts` can list a .rxt composition; not in U4's M-L sizing; fixcap_design.md section 12; lane tdfau3
R-2; until then rows (9)/(10)'s listing witnesses are caught by [facts-groups] (c)'s ROUTES).

## Owed job

OWED: box job `100-main-u3land-test` (OWNER main), queued; job file docs/dev/lanes/u3land_job (cap 9000, patience
54000, expect sections=90 `last=^sections ran:`; runs `make -j16` then `scripts/perfrun --label u3land` in
worktrees/u3land). Dry-run was clean. Verdict by `scripts/monread main` / `scripts/verdict`; read make's
`*** [Makefile:N: test-X] Error` lines, not the trailer alone. Queue at the time: behind
150-main-flagbuild2-validate (running).

## STATE AT HANDOFF

Rulings file: empty, no R-n applied. Branch lane/u3land at the merge commit plus this report commit; worktree
clean after the commit. Nothing merged to main; the manager merges lane/u3land after the job is green.
