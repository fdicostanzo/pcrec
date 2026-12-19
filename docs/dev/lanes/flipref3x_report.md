# flipref3x report: r250 FIX-NOW set on [FLIP-LOSSES] unit 2d

## Summary
Branch lane/flipref3x (cut from lane/flipref3 8b2faf12d) applies r250's FIX-NOW set F1, F2, F3, F5, F6 and the F7 design line. No emitted
byte moves: the only src change is comments in src/facts/req.c. Every new fixture expectation was first read from BASE f45805433 (built
in scratch) and from SUBJECT and is identical. Queued and OWED: the mech rows and make test (keys below).

## Findings addressed
- F1: two `h` rows added to [facts-rep] in tests/codegen/run_facts_checks.sh (`xy(?:\b){2}(?:zw|u)` restore=zero, `xy(?:a{0}){2,3}(?:zw|u)`
  restore=rep; both `req_pieces 3:[120][121][117]|4:[120][121][122][119]`, why `harness:<arm>`; BASE and SUBJECT print exactly this). With the
  DESCOVR plant (`w->restored ? own : q->form` -> `q->form` in `rb_rep_desc`) the check goes red on both new cells (got `none`) plus the two
  existing `empty` cells; unplanted it is green (21 checks passed, 0 failed). req.c's `rb_rep_desc` comment, the [facts-rep] comment and the
  design's unit 2d text (docs/design/dfa_engine/flipcand_design.md) now name all three arms. F1(iii) not done (declined).
- F2: a compile check in tests/callouts/run_callouts_tests.sh on `xy(?C"two,consume")zw` (RX_REQ_RUN `7a77@0`, RX_REQ_HANDOFF `none`).
  With S1653's req.c half planted alone, HANDOFF reads `"2"`, so the check goes red (shown by compiling the planted compiler); the callouts
  suite is green unplanted (102 passed, 0 failed). S1653's header and classification comment updated.
- F3: `rb_row_into`'s comment states the precondition (only ZERO/ANY kinds reach it per kindrow.def; the gap now writes the rule's answer, so a new OWN kind gets the rule's answer or a loud error, not a wall).
- F5: S1905's header and SAB_DESC describe the actual plant (no description read as width 0); S1906's header names desc.c `pcrec_pd_rep_form`.
- F6: both U3-flip provenance notes restored on d3_floor.tsv's byte/c-default and utf8/c-default rows (new numbers kept), and the 2d +1 compile / +1 vm record note added to all four rows. regen_pins CANNOT keep a row's note: tests/memfn/d3_floor.py `floor_text` rebuilds each row with `provenance="repin %s"` and never reads the old one (regen_pins' `d3_norm` also ignores that column, hiding the loss). Logged as docs/dev/known_issues.md K191 (tooling defect; repro by reading plus two observed occurrences, NOT re-run here; id K191 taken as next after K190, check for collision on merge). Tool not fixed.
- F7: one OWED line added to unit 4 (4.1) in flipcand_design.md: fixtures for the rule's caller-less arms land with unit 4 (r250 F7).

## Checks run
- `nice make -j4` (worktree and BASE tree in scratch): green.
- `bash tests/codegen/run_facts_checks.sh` on the worktree: 21 passed, 0 failed (unplanted); DESCOVR-planted: [facts-rep] FAIL on the four cells named above.
- `bash tests/callouts/run_callouts_tests.sh`: 102 passed, 0 failed, 0 skipped; S1653 req.c-half plant: new check's expectation (`none`) fails (HANDOFF "2").
- `python3 -I scripts/m6read_check_sab_anchors.py`: rc 0 (all runner plants apply).
- Pre-commit staged checks: 52 passed, 0 failed.
- OWED (queued, not waited on): 310-flipref3x-mech (S1653 S1905 S1906; expect rows=3, last=`== mech run COMPLETE:`), 311-flipref3x-maketest (make test, perfrun).

## STATE AT HANDOFF
Committed on lane/flipref3x; nothing uncommitted. Rulings file: none (empty at launch and at the last check; last R-n: none). OWED keys:
310-flipref3x-mech and 311-flipref3x-maketest (`scripts/monread` / `scripts/verdict` on their logs; read `\*\*\* \[(Makefile:[0-9]+: )?test-` for make test). Job scripts live in $PCREC_TMPDIR/scratch/flipref3x/jobs/. Merge note: K191 numbering and the design edits touch main's docs; no src byte moved.
