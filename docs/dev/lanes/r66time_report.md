# r66time report: tonight's timing of R-66 (the library-call fix)

## Summary
The rule is frozen (`r66time_rule.md`, commit 7d6f30159, before any time was looked at), the programs are built, and one job is queued: `290-r66time-timing`, not before 01:05 on 2026-12-28. 29 programs, 156 cells, 24 layouts each. **No time has been read.** A trial pass of the driver showed exit codes and wall time only (29 runs, about 2 s).

## How to read the result
One command prints every cell (cycles and ns, before, after, difference, noise) and, on its last line, the outcome:

    python3 -B /home/pcrec/projects/pcrec/worktrees/r66time/docs/dev/lanes/r66time_evidence/ana.py

- Read the job's verdict first (`scripts/boxqueue state r66time-timing`). A run that died early reads RED.
- `LAND` = patterns without `^` pay at most the compare. The other outcomes and what each asks for are the rule's table.
- An `OVER` line names a suspect from the counters and the one-change program. The assembly still has to be read to confirm it (D233): `scratch/r66time/b/KEY/zw.c`, `gcc -O2 -S`.
- `looks` says how often the changed line ran and how often it found the byte. A difference on a cell with almost no looks is code placement, not the change.
- The numbers: `/var/tmp/pcrec-pcrec/scratch/r66time/time.tsv`. Whoever reads them commits it (gzipped) with ana.py's output into `r66time_evidence/`.

## Premise
Holds for all ten shapes in byte mode: the two C texts of one build differ in the own-byte look and nothing else (`build.py` `premise`, checked for all 29 programs; answers equal in all 156 cells). In UTF-8, shape 7 has no such line at all: it runs on the VM there, so the kit's "also utf8" cannot be timed. Shape 6 has only one of its two lines in UTF-8. The shapes are timed in byte mode.

## What was found while counting
- **Four of the kit's texts do not test the change.** Shapes 9, 10 and 11 never reach the changed line on them: a byte or run the pattern needs is absent, and the search ends first. Shape 1 reaches it 67 times in 64 KiB: its prefilter hits, the VM refuses, and the search soon drops the prefilter. Shape 8 leaves early too (513 looks). Timed as given, all five would have read "no difference". `pop.py` changes the texts and says how; every shape text now has at least one look per 200 bytes.
- Shape 5's `z` is not vetoed by `(?!a)`; it matches. The looks are the same.
- **On ordinary text the look almost never finds the byte** (0 to 7 % of looks), with one look about every 13 to 50 bytes. So ordinary text pays the compare and seldom gains. That is the risk the brief names, and the reason `ordinary` has its own limit and a limit for the group.
- At this base the patterns with `^` that D243 is about do not carry the changed line by default; the one-pass `^` search does. Their three cells use `build/pcrec-harness --harness=one-pass-caret` in both arms.

## The job
- Stage 1, `time.py`: 696 runs, then up to 24 more layouts for undecided cells, then the follow-up program for cells over the limit. By the trial's pace 1 to 4 minutes.
- Stage 2, the five stale rows of `zen4-grid3`: included. Their set's own harness still builds at this commit (J2 and J3 dry runs pass, 11 and 22 s, and the timed text holds the look). They were declared at 200 and 300 s in 2026-11. The result goes to `/var/tmp/pcrec-pcrec/scratch/r66time/slot-r66-20261228` (`cells.J2.tsv`, `cells.J3.tsv`). It holds the five rows with their unit, bases and controls, NOT a scored set: a new set needs the kit's `est.py` and its decision.
- Whole job: about 10 to 15 minutes; cap 60. It refuses to start from 19:00 to 01:00.

## Checks
- `ana.py --selftest`: 14 made-up outcomes, all as wanted (`r66time_evidence/selftest.txt`).
- The whole path (first runs, more layouts, follow-up, reading) was driven once with made-up programs.
- The rule and `ana.py` agree on the limits (5 cycles a look; 5 % or 0.05 cycles a byte; group 4 %) by reading, not by a check.

## Files
`r66time_rule.md`; `r66time_evidence/`: `pop.py` (patterns, texts), `build.py`, `cells.tsv` (counts), `build.log` (which ordinary patterns were passed over, and why), `time.py`, `ana.py`, `selftest.txt`, `290-r66time-timing.job`. The driver is `carettime_evidence/drv.c`, patched by `build.py` with the short-subject call.

## STATE AT HANDOFF
Rulings file read: empty. lanecheck could not run: rc 65, the manager's `r66time_deliver.txt` has no `report:` field (left untouched). The worktree and `scratch/r66time` must stay until the job has run and been read.

OWED: `290-r66time-timing` (key `r66time-timing`), queued; complete at `r66time stages: timing rc 0, stale rows rc 0`. Then the reading above.
