# COMMON — critic round memfn-hoplimits-recheck2 (design RE-CHECK 2 of review r428: is limit (a)'s rule ready to FREEZE?)

RD = /var/tmp/pcrec-claude/scratch/crit-memfn-hoplimits-recheck2

## Scope mandate (binding)
Work touches ONLY the pcrec and pcrec-bench repositories. You are READ-ONLY on both: never edit, commit, `make`, or
run any suite. Write ONLY under your own lens dir `RD/<lens>/` plus APPENDS to your pre-created findings file
`RD/<lens>.md`. Never write in /Users/claude/pcrec, in /tmp, or in /Users/fdicostanzo. Every shell:
`export TMPDIR=RD/<lens>/tmp` (mkdir it). Never `cd` into worktrees/ in a compound command (absolute paths,
`git -C`). Kill only with `/Users/claude/pcrec/scripts/safekill PID`. Never read PCRE2 source. Python: `python3 -I`.
THE MAC LOCK (`/Users/claude/pcrec/worktrees/.mac-suite.lock`) is the coordinator's: you cannot take it. Do not run
any compile loop or script over the population yourself (no pcrec compiles are needed for your question). Pure
python over the committed TSV files (seconds) is fine. If you need a heavier run, write it to `RD/<lens>/REQUEST.txt`
and SendMessage `crit-memfn-hoplimits-recheck2` one line.

## Subject (frozen)
- `docs/dev/lanes/r68time_rule.md` (limit (a)'s rule, rev 3 "FROZEN-READY", THE THING BEING FROZEN),
  `docs/design/memfn/hop_limits.md` rev 3 (§2 is unit (a)), `docs/dev/lanes/r68floor_rule.md` (unit (b), DRAFT: out of
  scope except where it touches (a)). Commit 46413a5c2 on lane/memfn-r68. Read-only copies: `RD/R/subject/`
  (`r68time_rule.md`, `hop_limits.md`, `r68floor_rule.md`). Diff from the last reviewed rev 2 (5a0fc91b8):
  `RD/R/subject/rev2_to_rev3.diff`.
- Evidence (read-only copy): `RD/R/tree/docs/dev/lanes/r68rev3_evidence/` (gen_pop3.py, earlier3.py, census3.py,
  r68a_pop.tsv = THE POPULATION, census/moved.tsv, ...), `r68rebase_evidence/` (the re-run at R-67's timed code
  fefe435e8), `r68rev2_evidence/` (esh.py, earlier.py it imports). Population sha256
  a4c30fca19c9be406ead27bdff659b9b62d57f7319825d0b007d3d6b82c33cb2 (coordinator: the committed file matches).
- The rulings TO the lane (the record; never write it): `RD/R/subject/r68design_rulings.md` (R-1..R-9, R-D252*). The
  in-force ones for (a), quoted:
  R-7: "(a) = the SHORTEST-WINDOW fact: the hop is declined at k <= 2. E_fail is REPORTED, not deciding." "Main's two
  conditions: (1) count the k <= 2 sites where the hop WINS today, and show their cycles (or static counts) before and
  after; the plain rule's cost is seen, not assumed zero. (2) The rule is frozen before timing, with mark D judged on the
  k <= 2 sites that move; the k >= 3 sites keep today's text and are a NULL." "(a) goes ALONE, first".
  R-9: "(a) freezes only after ONE ADDED MARK: each of the four strata is judged BY ITSELF, with mean `natural` at most
  1.03 on each deciding compiler. A stratum over it is a DROP that names the stratum ... If 1.03 is unsound at ~12 rows
  a stratum, propose another number, with reasons, before any timing." "PRINT the 13 corpus sites' cycles, hop and
  decline, beside the verdict (a report, not a mark)." "If a stratum loses, the narrower fact (the stop test's mass) is
  a NEW rule on NEW rows, never a second reading of these."
  D252 (owner): no row, condition, cost or limit in the kit's tables names a compiler; per-compiler verdict legs are allowed.
- The review being re-checked, with its first re-check addendum and both RULINGS sections:
  `RD/R/subject/r428/review_r428_with_addendum.md`; its critic files under `RD/R/subject/r428/docs/dev/reviews/...`.
- Main's measured fixed point (R-3; x86 Zen 4, gcc 15.2 -O2, 4 KB with no match, `\b(\w\w)\b`, groups on the DFA): today
  5,506 cycles; the jump 20,517; `--memfn=no-window-skip` (today's table loop) 4,130; R-67's one loop with the table 4,134.

## DENYLIST (excluded from every read, grep and diff)
docs/dev/lanes/r68rev3_report.md, r68rebase_report.md, r68rev2_report.md, r68design_report.md, every `*_deliver.txt`
except your own, memfn/docs/journal.md, memfn/docs/responses.md, memfn/docs/wake.md, every lane's scratch dir under
/var/tmp/pcrec-claude/scratch/ other than RD, other worktrees, git log bodies beyond subject lines, the box queue and job
logs, and `RD/.coord/`. Plain grep over a checkout: add `--exclude=r68rev3_report.md --exclude=r68rebase_report.md
--exclude=r68rev2_report.md --exclude=r68design_report.md --exclude=journal.md --exclude=responses.md --exclude=wake.md
--exclude='*_deliver.txt'`. The evidence DIRS are NOT denied. Read decisions.md/plan.md only via
`git -C /Users/claude/pcrec show 46413a5c2:<path>`.

## Coordinator's re-run at the freeze (skill §3)
See `RD/STATUS.md` (updated as the coordinator's re-runs land). An evidence script's exit code is not evidence; its last
line and counts are.

## Rules for findings
- Quote the subject's sentence with its line (`R/subject/r68time_rule.md:N`) when you state a rule of it; never
  paraphrase it as a rule.
- APPEND to your pre-created findings file (Edit, or `cat >>`), one append per finding, the moment you have it. Never
  overwrite it with Write (the harness refuses a subagent's whole-file Write). Findings under `## Findings`, ABOVE
  `## PROBED-AND-HELD`; the file ends with the line `CRITIC COMPLETE` under `## End`.
- Each finding: id `<LENS>-n`; CONFIRMED (repro: input, command or arithmetic, observed vs expected) or SUSPECTED (what
  would confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; file:line.
  Say for each whether it is TEXT-ONLY (a wording fix, no rule change) or CHANGES THE RULE. A finding against a ruled
  item (R-7, R-9, r428's RULINGS) cites it and argues, or drops.
- State the size of each drill (how many constructed outcomes; which).
- PROBED-AND-HELD lists what you tested that held, with case counts.
- When done run `/Users/claude/pcrec/scripts/lanecheck --dir RD --deliver RD/<lens>_deliver.txt <lens>` and finish only
  on "lanecheck: DONE rc=0" ("DONE rc=1" is a failure). A failed final reply is EXPECTED for a nested agent; the
  `CRITIC COMPLETE` line is the delivery. Final reply at most 150 words.
