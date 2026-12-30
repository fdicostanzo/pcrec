# COMMON — critic round memfn-hoplimits-recheck (design RE-CHECK of review r428)

## Scope mandate (binding)
Work touches ONLY the pcrec and pcrec-bench repositories. You are READ-ONLY on both: never edit, commit, `make`,
or run any suite. Write ONLY under your own lens dir `/var/tmp/pcrec-claude/scratch/crit-memfn-hoplimits-recheck/<lens>/`
plus APPENDS to your pre-created findings file. Never write in /Users/claude/pcrec, /tmp, or /Users/fdicostanzo.
Every shell: `export TMPDIR=/var/tmp/pcrec-claude/scratch/crit-memfn-hoplimits-recheck/<lens>/tmp` (mkdir it).
Never `cd` into worktrees/ in a compound command (use absolute paths, `git -C`). Kill only with
`/Users/claude/pcrec/scripts/safekill PID`. Never read PCRE2 source. Run python with `python3 -I`.
THE MAC LOCK (`/Users/claude/pcrec/worktrees/.mac-suite.lock`) is the coordinator's: you cannot take it. Any run over
a few seconds (a replay over many patterns, a compile loop over 20+ patterns) you do NOT run yourself: write it to
`<lens>/REQUEST.txt` (the exact command, absolute paths, output path under your lens dir) and SendMessage
`crit-memfn-hoplimits-recheck` one line; the coordinator runs it under the lock and posts the result path in STATUS.md.
Short single-pattern probes (one `build/pcrec` compile, one esh.py call) are fine without it.

## Subject (frozen)
- `docs/design/memfn/hop_limits.md` REV 2 and `docs/dev/lanes/r68time_rule.md` DRAFT rev 2, commit 5a0fc91b8
  (lane/memfn-r68). Read-only copies: `R/subject/hop_limits.md`, `R/subject/r68time_rule.md`; the diff from the
  reviewed rev 1 (87dc78fc7): `R/subject/rev1_to_rev2.diff`.
- Review tree (the commit's checkout, denied files removed): `/Users/claude/pcrec/worktrees/crit-memfn-hoplimits-recheck`
  (call it W). Evidence: `W/docs/dev/lanes/r68rev2_evidence/` (esh.py, replay.py, replay.tsv, rev1_e0.txt, hors_*,
  bothform*, gen_pop.py, earlier.py, r68_pop.tsv) and rev 1's `W/docs/dev/lanes/r68design_evidence/`.
  Population sha256 f41e87498f65d7127154e93dac7b9a9d532877b2183422b53b9d43ec1e661879 (coordinator: matches).
- `W/build/pcrec` is built by the coordinator (gcc-16) under the lock; STATUS.md says when it exists. Until then work from
  the committed evidence and the texts.
- The review being re-checked: `R/r428.md` (with its RULINGS at the end) and its critics' files `R/r428_esh.md`,
  `R/r428_floor.md`, `R/r428_rule.md`, `R/r428_verify.md`.
- The rulings TO the lane: `R/subject/r68design_rulings_at_launch.md` (R-1..R-6, R-D252, R-D252b, R-D252c). Quote from it;
  it is the record (D252 has no decisions.md entry at the freeze).
- Ruling files, if needed: `git -C /Users/claude/pcrec show 5a0fc91b8:docs/dev/decisions.md` (D251 etc.), never the live tree.

## THE FIXED POINT (main's measured reading, R-3; x86 Zen 4, gcc 15.2 -O2, 4 KB with no match, `\b(\w\w)\b`)
today 5,506 cycles; the jump (D-hors) 20,517; `--memfn=no-window-skip` (today's table loop) 4,130; R-67's one loop with
the table 4,134. Other x86 gcc figures cited by the design §3.1 (cure README, R-67's one loop, 4 KB without a match):
`([^a-z ])` 4 compares: one loop over compares 8,031, with the table 4,038; `[TVWXZ]` walk 4 compares 8,215 vs 4,127;
`([.!?])\s` 3 compares 4,129 vs 4,133; 2 compares 4,032 vs 4,034.

## DENYLIST (excluded from every read, grep and diff)
docs/dev/lanes/r68rev2_report.md, docs/dev/lanes/r68design_report.md, every `*_deliver.txt` except your own,
memfn/docs/journal.md, memfn/docs/responses.md, memfn/docs/wake.md, the scratch dirs of lanes r68rev2, r68design,
r67u1, r67rev2 (under /var/tmp/pcrec-claude/scratch/), every other worktree than W, git log bodies beyond subject lines,
the box queue and job logs, and this round's `.coord/`. (They are already deleted from W.) For a plain grep over a
repo checkout add `--exclude=r68rev2_report.md --exclude=r68design_report.md --exclude=journal.md --exclude=responses.md
--exclude=wake.md --exclude='*_deliver.txt'`. The evidence dirs are NOT denied.

## Rules for findings
- Pass patterns in single quotes or via a file; check the `Pattern:` header of any emitted file you cite.
- Quote the subject's sentence with its line (R/subject/...:N) when you state a rule of it; never paraphrase.
- APPEND to your pre-created findings file (Edit or `cat >>`), one append per finding, the moment you have it. Never
  overwrite it with Write. Findings under `## Findings`, ABOVE `## PROBED-AND-HELD`; the file ends with a line
  `CRITIC COMPLETE` under `## End`.
- Each finding: id `<LENS>-n`; CONFIRMED (repro: input, command, observed vs expected) or SUSPECTED (what would confirm
  it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; file:line or §. A finding
  against a ruled item (r428's RULINGS, R-1..R-6, R-D252*) cites it and argues, or drops.
- RE-CHECK: for each r428 finding id in your scope give a status line FIXED / PARTLY / OPEN with the rev 2 line.
- A model's or script's exit code is not evidence; its last line / the numbers are.
- PROBED-AND-HELD lists what you tested that held, with case counts.
- Your final reply is at most 150 words.
