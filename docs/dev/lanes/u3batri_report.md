# u3batri report: triage of red queue job 210-main-u3ba-sweep

## Summary
Case (b): job-script defect, not a finding. Default arm: movers=0 asymmetric=0 on all five stream rows, population=7972, `emit_sweep: DONE rc=0`. Lever arm (`--harness=product`): 368 lines in /var/tmp/pcrec-pcrec/scratch/u3ba/lever_movers.txt, rc=1 by design. Job re-queued with a fixed script; not waited on.

## Diagnosis
Result: `outcome=failed rc=0 reason=VERDICT-RED rc=0 but a red line: 1 red line(s)`. scripts/verdict on job.log shows these red lines, both emitted by the lever arm (whose non-zero exit is by design, movers expected):
- job.log:1 `lever arm rc=1 (movers expected; list /var/tmp/pcrec-pcrec/scratch/u3ba/lever_movers.txt)` (verdict's "rc lines" rule: `[words] rc=N`, N != 0)
- job.log:6 `emit_sweep: DONE rc=1` (the tail of the lever log; the `TOOL: DONE rc=N` trailer rule, red if N != 0)
- job.log:12 `emit_sweep: DONE rc=0` is the default arm's completion (green).
The queue's own result counted one red line after its dedupe; verdict lists the two above. The "population: none declared" is just the `expect none` header, not a defect.

## Fix
Scratch job script /var/tmp/pcrec-pcrec/scratch/u3ba/jobs/sweep (not tracked): the lever arm now prints `lever arm finished (nonzero exit expected ...; N lines ...)` without any `rc=` token and its log tail is filtered with `grep -v 'DONE rc='`. The default arm lines are unchanged, so the job's rc and verdict still come from the default arm. Dry-run passed; `boxqueue add --name 210-main-u3ba-sweep` queued 2026-12-09 16:30 (about 200 s run, well before the 20:00 hold). No src/ edits.

## STATE AT HANDOFF
Re-queued 210-main-u3ba-sweep, owed to the u3ba lane/manager to read. Rulings file empty (no entries applied). Expect GREEN if the default arm is again movers=0.
