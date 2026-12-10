# rsfill report: restart theory rev 2 results filled

## Summary
restart_theory.md section 5.11 now holds the rev 2 results from job `300-main-rsrev2-check` (GREEN, `== rsrev2 DONE 15328 VERDICT GREEN`). The OWED wording is removed at the STATUS line, the R-A table row, the paragraph before Goals, the 5.8 pointer and the 5.11 heading. Headline: full bounded re-run 15,328 patterns (2,761 s), 18,863 artifacts on 9,255 distinct machines; admit-sound 9,985,387,810, reject-UNSOUND 70,049,338, admit-UNSOUND 0, reject-sound 2,115,391,724; gated composed wrong 0 (ungated 143,474); 9,120 of 9,255 machines EN, 135 not (132 with an unsound FRESH restart in bounds); mutants base GREEN, C3/T7/G1/A1 RED as expected; plant controls 135 rejected, admit-UNSOUND 0, gate-off THM-MISS 3,434,508; executed-C 15,328 patterns, 0 bad artifacts, control RED (16 bad of 5 patterns).

## Work
- Every figure copied from `restart/out/rev2/` (named per row in 5.11). Two derived sums (parked-rows' own line; all-other rows) were computed from the per-kind block with awk and checked to add to the four counts.
- Committed all of `restart/out/rev2/` (108 KB, nine small files; rev 1's out/ files are committed the same way), no .gitignore change.
- `ctl_serial.sum` and `ctl_par.sum` differ only in the trailer's seconds (163 vs 20), as 5.9 specifies (summaries minus trailer identical).
- Merged main with `git merge --no-ff main` alone: one conflict, the report index docs/dev/history/claude_md/docs__dev__lanes.md (both sides added report lines); kept both. `make -s test-plan-lint` pass, `nice make -j4` ok, `make strict` clean. make test not run (docs-only lane).

## STATE AT HANDOFF
Branch lane/rstheory, merge of main done, builds clean. Rulings file empty. Nothing owed.
