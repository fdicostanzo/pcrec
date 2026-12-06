# pinregenfix report (r179 fixes on scripts/regen_pins.py)

## Summary
All r179 FIX-NOW findings applied on lane/pinregenfix (cut from lane/pinregen 8e04af2ae). `--check` on the tree: no diff, rc 0.
F2 choice: RUNSH_* is now measured from run.sh's OWN discovered population (new `RXT_LIST_POPULATION=1` hook in
tests/harness/run.sh), so the denominators check stays a control; regen refuses to write RUNSH_* when the two sources disagree.
Why not drop it: it is a real population pin whose hand edit would stay the red-make-test trap F5 names.
One-time side fix: 26 committed manifest rows had a stale hex column (doubled backslashes); with full-row comparison they read
as LOST on a clean tree, so they were re-pinned once via `--accept-loss` (ids/options unchanged; fd0b035d9).

## Fixes by finding id
- F1: a loss (NOFALL count fall, un-twinned manifest row, d3 '-' member, deleted file, removed pattern line) is reported and NOT written; `--accept-loss` writes and lists each by name ("ACCEPTED LOSSES"); d3 restores saved bytes on '-' lines.
- F2: see Summary.
- F3: generators run in their own session; handler for TERM/INT/HUP kills each session+descendant tree (TERM then KILL, covers timeout(1) children), restores every pin file, exit 130; try/except restores on any error; --check writes nothing and restores what d3 touched.
- F4+F9: manifest rows compared whole (id, options, hex); re-key by (options, hex) consuming one twin per gone row (multiset); stale rows removed; new name-level control: `pattern`/`pattern-esc` lines removed in `git diff -U0 <base>` and not re-added = LOST, named.
- F5: measure block emits `NAME=value TIERS` for EVERY corpus pin (adds CENSUS_FRAGMENTS, HEAD_BLOCKS/CASES/GROUP_PIN, HEAD_PARSE_FAIL_FILES, C3_CRASHED_HEADBEARING, C3_TIMEOUT_FILE_LINES, C3_FRAGMENT_LINES; the last two counted from the files themselves); regen holds no pin list.
- F6: `--base REF`; renames detected (-M) and shown as renames; unresolvable base or no merge-base = failure (names count); `-uall`; base==HEAD notice; documented "run on the lane before merging".
- F7: `--only` validated by argparse (rc 2); SUMMARY prints "not run: ...".
- F8: census_s1.py name, `--note` help, `# pinregen` lead-in replaced not chained, docs in testing.md/INDEX/BOILERPLATE.

## Plants
Parked at /var/tmp/pcrec-pcrec/scratch/pinregenfix/plants/ (README names each): runB.sh (F4/F5/F1: refuse run names exactly 'a' and 'abc' LOST + manifest row :3, writes no loss; accept run; rxtsource suite green 300/0), runC.sh (F1: rc 1, loss pins unwritten, then accepted, green), runF5.sh (one fragment line: growth only rc 0, green), f3.sh (SIGTERM mid-run: rc 130, no leftover process, tree clean), f6.sh (rename = rename; base after commit; bad base rc 1), f7.sh (old rc 0 -> new rc 2). Premise: F7 reproduced on the old script (rc 0); F1 premise taken from r179's runC.log (not re-run on the old script).

## Validation
`--check` on tree rc 0 no diff; `make -s strict` rc 0; `make -s test-plan-lint` rc 0; `make -s test-rxtsource` rc 0; `make -s test-startset` rc 0.

## STATE AT HANDOFF
Rulings file empty (no R-n applied). Commits on lane/pinregenfix. Not run: full make test (manager queues), d3 plants beyond the --check/no-change and f3 abort.

OWED: none
