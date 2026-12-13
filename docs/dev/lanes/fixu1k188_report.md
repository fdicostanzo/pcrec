# fixu1k188 report

## Job
Queue key `100-main-fixu1-k188` (prio 100, owner main, cap 3600 s). Script:
`docs/dev/lanes/fixu1k188_job.sh`; checker `docs/dev/lanes/fixu1k188_check.py`.
It reruns `emit_sweep.py --ref c8ddd7fdf --streams emit-ir-auto --no-self-check --keep
--out $PCREC_TMPDIR/scratch/fixu1k188/out --movers-out .../movers.tsv` in worktrees/fixu1
(848d1c110), keeping the ref build. The checker resolves each mover key
(`file:kind:repr(pattern[:60])`) back to full corpus patterns via emit_sweep's own
`enumerate_corpus`, recompiles with the ref build and fixu1/build/pcrec through emit_sweep's own
`compile_stream_ir_auto` at the stream's arm flag, and requires: blobs differ, ref holds the old
dead-slot sentence exactly once, new holds "it promises no capture slots and nothing in it needs the
VM" exactly once, and after replacing each with one placeholder the whole blobs (rc, stdout, stderr,
pattern offset) are byte-equal. Last line: `fixu1-k188: DONE rc=N movers=M k188_only=K other=O`;
the first 20 other movers are listed above it.

## Pass condition
rc 0 and other=0: the three streams (emit-ir-auto, [-fno-prefilter], [-fno-prefilter-collapse])
each at exactly 3568 movers (10704 total), every one k188_only. Declared to the queue as
`expect other=0` and `expect k188_only=10704` (both `last=` on the DONE line, with witnesses).
The emit_sweep rc inside the job is informational (it read rc=1 on the movers by design).

## Dry run
`boxqueue add` dry-ran and queued it: cap 3600, patience none, expect other=0 k188_only=10704.
Checker smoke test (not the job): 3 real movers from the corpus against the retained ref build
fixu1/build-emitsweep/src_ref and fixu1/build/pcrec: k188=3 other=0; rc=1 there only because the
stream set was incomplete, as intended. Job NOT run (box held by another make test).

## STATE AT HANDOFF
OWED: `100-main-fixu1-k188` (read its job.log last line). The job reads the checker from this
worktree (worktrees/fixu1k188) and the tree from worktrees/fixu1: do not prune either before it runs.
Rulings file empty; no R-n applied. No src/ edits.
