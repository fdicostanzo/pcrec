# u3bisect report: the u3fix `refused-vm` / `stderr-vm` one-row fall

## Red line

Job `100-main-u3fix-stderrbisect` went red on `rc=1`, a JOB-FILE expectation fault, not a finding: the job
`exec`s `emit_sweep.py`, whose rc is 1 whenever movers exist, and the job declared `expect none` (its own
comment says "movers expected: rc 1"). The sweep itself finished (`emit_sweep: DONE rc=1`, 159 movers, 0
asymmetric, tag floors 4 pinned all held, tags `refused-vm=1086/1085 stderr-vm=35/34`). The
`tail: unexpected argument '-4'` line at the end of job.log is the queue wrapper's, not the sweep's.
`--movers-out` left no movers.tsv in the out dir (not chased; the measurement is in the log).

## The moved key

Population: 6227 unique corpus patterns, replayed with the sweep's own `compile_stream_stderr`/`stderr_tags`
at `-e utf8` on the two lowsize builds the job left in scratch (ref b95e667b9, tree 694f4ecbe). Exactly two
patterns changed their `-vm` tag, one per tag (so "one row" in the pin text was two patterns):

- `(?<!a|bc)*z`: `refused-vm` -> none (ref: "pattern too large: 30033 bytes of emitted code (limit 30000)")
- `(?<=a{1,2})(?:foo|fob|fox)`: `stderr-vm` -> none (ref: note "dropped the VM's required-run handoff")

## Cause

Compiled each on a472d228c (flip's parent; src identical to b95e667b9), a5d3b4417 (the flip), 694f4ecbe
(u3fix's K190 text), lowsize flags, `--engine=vm -e utf8`: both patterns keep the refusal/note on a472d228c
and lose it on a5d3b4417; 694f4ecbe == a5d3b4417. So the flip moved them, K190 did not. Mechanism: a forced-VM
artifact now hosts its lookaround as the DFA checker product (tuning.md §2.32¶1 row 2), so the emitted VM
code is smaller and fits the cap; `-fno-long-lookaround-dfa` on a5d3b4417 restores both the refusal and the
note. Same class as the 159 default-engine movers and the 16 text movers of u3fix's vmbisect.

Class: lowered-cap diagnostic leaves whose pattern's lookaround leaves the inline VM code. Defect: none.
Sibling count: 2 of 6227 unique patterns at `-vm`; grep: the tags.py replay (scratch u3bisect).

## Verdict

EXPLAINED (intended move: the default flip). The one-line reason is now beside the pin in
`scripts/emit_sweep.py` (the "stderr (lowsize/lowboth only ...)" comment block), replacing "NOT bisected
further". No src/ change. Byte base / other cells not replayed (the pin falls are utf8 only).

## STATE AT HANDOFF

Committed on lane/u3bisect: the emit_sweep.py comment + this report. Rulings file: empty, no R-n applied.
Scratch: $PCREC_TMPDIR/scratch/u3bisect (tags.py, three built trees; removable). No runs owed.
OWED: none
