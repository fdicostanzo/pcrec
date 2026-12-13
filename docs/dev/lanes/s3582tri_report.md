# s3582tri report

## Cause
Class (a)/(c) hybrid: the check still reads the planted line, but the control that should catch the plant is masked.
S3582 plants `if nfiles < MIN_FILES:` -> `if False:` in tests/core/scratch_builder_check.py. The only catcher is
`self_test_controls`: `len(floor_failures(0,0,0)) != 3`. Commit e9306295e (countpins2) turned the next branch into
`elif list_files.mismatch("layers_c", nfiles):`. With the file floor deleted, the elif now fires on an empty population
(walked 0, pinned 95), so the count stays 3 and the control is satisfied. Not a cloud-environment issue: the anchor
matches once and the check runs; no src/cli/lib involvement. (Cloud log not retrievable by `gh run view --log` grep here;
cause established from the code by hand.)

## Class and siblings
Class: control sharing a message count with what it controls (learnings s3 / K35: a count of failures is satisfied by a
different failure). House rule: tests/core scratch_builder_check.py's own "floors have plants" design (CHECK-4, r96).
Siblings: `grep -n "elif list_files\|elif .*mismatch(" tests -r` -> 1 site (this one). Other S-rows on this check
(S3583 layers, S3584 declarator) plant different lines and are not affected by the elif.

## Fix
tests/core/scratch_builder_check.py: the control now also requires the MIN_FILES message ("compile-path .c files (floor")
among the three. Committed 47ca57ef4 in the worktree. Checked against the mechanism: with the plant the "scanned only"
message is absent (elif emits a "population pin" message instead), so the control trips; unplanted, floor_failures(0,0,0)
emits all three, so the control passes. py_compile ok.

## Validation
Not run. Cloud validation could not be dispatched: `git push origin lane/s3582tri` is blocked by the pre-push-light hook
(strict FAILED: build/ is stale, wants a plain `make CC=gcc` first). The brief forbids local builds, and I did not use
`--no-verify` (a deliberate bypass of a gate is not mine to choose). `scripts/cloudrun --rows S3582,S3583 --ref 47ca57ef4`
also failed at its push for the same reason.

## Cloud runs
none dispatched (push blocked; `git ls-remote origin 'refs/heads/cloud/*/*s3582*'` printed nothing).

## STATE AT HANDOFF
Rulings applied: none. Fix committed locally on lane/s3582tri (47ca57ef4), unpushed. Next: manager either pushes with
--no-verify (test-only python change) or builds, then `scripts/cloudrun --owner s3582tri --kind mechrows --rows S3582,S3583 --ref <sha>`.
OWED: none (cloud validation not dispatched: push blocked by pre-push strict; see Validation)
