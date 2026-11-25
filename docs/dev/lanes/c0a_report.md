# c0a report: C0a, macOS awk -v newline fix

## Summary
`tests/memfn/run_purity_reach.sh` passed a four-line `NEVER` to awk with `-v`, which macOS awk refuses ("newline in string"). It now passes it through `ENVIRON`. On the Mac, `make CC=gcc-16 test-memfn-finder` ends `checks failed: 0`. No other file changed.

## Change
`awk -v nv="$NEVER"` became `PUR_NEVER="$NEVER" awk ... print ENVIRON["PUR_NEVER"]` (one site, `tests/memfn/run_purity_reach.sh`). `ENVIRON` also skips `-v` backslash processing, and the value has no backslash, so the output is unchanged.

Sibling re-check with `grep -rnE 'awk[^|]* -v ' memfn/tests tests/memfn tests/lib`: this was the only multi-line `-v` value. Every other `-v` value is one line. Sites now listed beyond the design's list are `tests/memfn/run_pres_picks.sh` (:95, :98, :132, :148) and `memfn/tests/run_g2_pres.sh:546`, all one-line values, and `run_g2.sh`/`run_link_checks.sh:169` (one-line). The design's list is otherwise unchanged.

GNU identity: gawk is not installed on this box. Fixture instead: the same awk program fed one-line values through the old `-v` form and the new `ENVIRON` form gives byte-identical output (`cmp` identical). A four-line value through `ENVIRON` works (7 lines out for 3 in plus 4), and through `-v` it fails with "newline in string". Both forms are plain POSIX awk and GNU awk accepts either. Scratch: `$PCREC_TMPDIR/scratch/c0a/`.

## Validation
- `make CC=gcc-16 test-memfn-finder` before (per brief, base): red, 49 purity-reach rows. After: last lines `checks passed: 28938`, `checks failed: 0`, rc 0 (log `/var/tmp/pcrec-claude/scratch/c0a/finder.log`). I did not re-run the base, so the exact before last line is the brief's figure.
- `make CC=gcc-16 strict`: 0 warnings, rc 2 only from the known aarch64 targets-check MISMATCH lines.
- `python3 -I scripts/m6read_check_sab_anchors.py`: rc 0, all anchors resolve (1412 sabotages). It also prints a pre-existing note, `UNREADABLE RUNNERS: 1`, for `docs/design/memfn/window_split/binders.py`. That file is untouched here.
- The Mac suite lock was taken (owner c0a) and released.

## STATE AT HANDOFF
Branch lane/c0a, base 651f4a236, one C0a commit plus this report commit. Rulings file `c0a_rulings.md` re-read: empty, no rulings applied. Nothing owed.
OWED: none
