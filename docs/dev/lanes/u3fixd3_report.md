# u3fixd3 report: checkers.md REVISION 12.2, U3 step 3d per review r201

Lane u3fixd3 (opus), 2026-12-09. Branch lane/u3fixd3 (created by the manager off lane/u3fixd2
7ab6d4515). DESIGN ONLY: nothing under src/, cli/, lib/, memfn/src/ changed. Prototypes ran in a
scratch `git archive` copy of lane/k182fix 987aaf1b2 (3d's real base) under
`$PCREC_TMPDIR/scratch/u3fixd3/`; the scripts and the drill outputs are committed under
`docs/dev/lanes/u3fixd3_evidence/` (README there).

## Summary

- `docs/design/checkers.md` U3 step 3d is now REVISION 12.2 (replacing 12.1 in place; 12.1 stays in
  git at 7ab6d4515). Every r201 finding is answered inline, marked `[r201 ID]`; the r201 and r199
  Manager rulings and the manager's R-2 are quoted verbatim in the step's header.
- Owner rulings applied as recorded: Frank 2026-12-09 "u3-fix-first: yes", "abi-interface: yes"
  (D207), "parity-naming: b". Manager R-2 verbatim: "(1) floor-source: x1.044, Part C's
  program-identical p95 against the immediately previous window (the closest population to the
  re-bench's own comparison, and the figure the owner's question named, "about 1.04"); Part B's
  months-apart figure is not the floor. (2) B-4(b) option (ii) stands (WINDOW_RESEED a cost row on
  DFACT_PRIMED, S4416 retired; (i) is the named trigger): answer-free, manager's choice. (3) 3d-C's
  sibling count is ten as grepped (rev-end's two lines separate); the note's "9" is corrected at the
  next touch."
- ANSWER-LEVEL UNITS, each re-prototyped in every loop shape it reaches (drills RUN at lane/k182fix
  987aaf1b2, libpcre2 10.46 the oracle, under boxlock/watchdog, nice 19):
  - B-7 (3d-B accept at a moved landing): READY. The re-test is the loop's own top accept
    statement replayed (scalar-plain only); by-class and viewed loops read the landing themselves.
    F-5: 462 rows; on 300+ fact-HOLDS rows x 3 landings (hand, pin, pinb), plain 157 / by-class 148
    / viewed 39 rows, first match and find-all, 0 wrong in applicability; the reaching controls red
    (plain no-re-test 55 rows / 9,018 wrong; by-class with 12.1's plain text 21 rows / 10,074
    wrong). The scan-edge entry shape is NOT reached on any primed artifact (0 of 54 census, 0 in
    the drill); argued, and named as a REACH obligation that fails loud.
  - B-8 (four predicate readers): READY. Classified grep 23 hits (`needs_seed_grep.txt`);
    `pf_emit_ofs_land` reads the predicate; the no-reseed control reds 159 rows / 5,834 wrong, the
    fix 0 wrong; run-pinned RESEED witness `(?<=bc)XYZ(?:bcXYZ)*d` on `XbcXYZaxbcXYZd` = `10 14`.
    Four out-of-applicability pin rows (`RX_REQ_RUN "none"`) read 1-3 wrong; cause is the modelled
    prefilter (a one-byte pin that is not a candidate test), traced on a witness; reported apart.
  - D-2 (3d-D elision skips the accept check): READY with the fix (replay, block only, `CT_CAND`
    rows). F-6: 34 patched artifacts in all three shapes, 87,098 matches, keep 0 wrong; skip never
    reds on today's builds (no accepting handoff entry); in r201's composition (3d-B re-entry, then
    the elision) skip reds 6 of 15 fact-HOLDS rows (5,625 wrong) and keep is 0 wrong.
- Text units B-9..B-14, C-4, C-5, A-3..A-5, D-3, M-3, M-4, G-2 applied as ruled (Finding map). 3d-C
  is ONE twin rule (enc.c's F-1) with one accessor, superseding r199 C-2. The acceptance's floor is
  x1.044 in item 3 and in D206 addendum 4, with readings (b)-(e) fixed before data and the
  predicted regression `grow-lb-alnum36` short named via outcome (ii-p).
- Open: S-NEW-9b (the replay dropped) has no reaching CT_CAND witness on today's builds; the 3d-B
  build must find one by running the plant, and the row fails as unreached until it does.

## Finding map

Every r201 id, where it is answered in `docs/design/checkers.md` (U3 step 3d, marked `[r201 ID]`
inline), and how.

| r201 id | disposition (ruled) | answered where | how |
|---|---|---|---|
| B-7 | FIX-NOW (answer) | 3d-B "THE ACCEPT BIT AT A MOVED LANDING" | The re-test is now the loop's OWN top accept statement (`f->acc->emit_top`, axis E scalar-plain) REPLAYED after a moved reseed, emitted only where the form has one; by-class and scalar-viewed loops read the landing's accept themselves after the block. The gate names the table (`emit_top`'s). Prototyped in every loop shape (F-5); plants S-NEW-11 and S-NEW-11b; by-class witness `(?<=abc)\b` on `abcbabca` added. |
| B-8 | FIX-NOW (answer) | 3d-B "ONE PREDICATE, READ BY ALL FOUR SITES" | Four readers from a CLASSIFIED grep of `pcrec_dfa_needs_seed` (23 hits, each with a reason; `u3fixd3_evidence/needs_seed_grep.txt`), `pf_emit_ofs_land` added. Run-pinned RESEED witness `(?<=bc)XYZ(?:bcXYZ)*d` on `XbcXYZaxbcXYZd` (`10 14`), REACH by stamp; plant S-NEW-13. Prototyped (F-5, the no-reseed control reds). |
| D-2 | FIX-NOW (answer, conditional) | 3d-D "DEFECT CLASS", "THE ROWS IT IS ASKED OF", "THE FIX", "PLANTS" | The elision skips the BLOCK ONLY: the entry replays the top accept statement (the same replay as B-7) before its one jump; restricted to `hands == CT_CAND` rows (`handoff-reentry` is `CT_LOWER`); "s0 never accepts" and "the scan starts in s0" withdrawn; "no answer plant can reach a red" withdrawn. Prototyped (F-6). |
| B-9 | FIX-NOW (text) | 3d-B rows, HAT_RESEED bullet | Witness must be fact-FAILS; candidate `(?<!bc)\bXYZ(?:bcXYZ)*d` (fact FAILS, RUN) with a REACH rule by stamp; S4253 re-aimed at F-4's c1 with its reason. |
| B-10 | FIX-NOW (text) | 3d-B rows, WINDOW_RESEED bullet | S4254 retired beside S4416, same reason; S3885 unaffected. |
| B-11 | FIX-NOW (text) | 3d-B "THE K < 0 VERDICT" | Every reader of the K < 0 refusal by call (grep, 8 src lines + S3405) and by role (req.c `rb_top_back_displaces`: stays conservative, the run choice cannot see `s0-fresh`, comment rewritten, trigger named); the emitted comment per sign (D-16's sentence at K < 0); `emit_req_landmark_move`'s header. |
| B-12 | FIX-NOW (text) | 3d-B predicate paragraph, readers list, plants | S-NEW-12's witness -> `(?<=abc)(?<!xabc)y*`; S-NEW-7 IS S3405 re-anchored (its current witness); S186, S4443/S4444, S813, S3405, S4252 verdicts; product_check's reading is independent code over shared data at the fact's stage; start_readers_check.py's sentence. |
| B-13 | FIX-NOW (text) | 3d-B "THE RUN-TIME BOUND" | The admission's inputs cited (`m` = the NEXT row's start byte); the card asserts the stamp and an N-slope above x1.3 (no emitted move counter) else FAILS as unreached; the 10% reworded (slack for super-linearity). |
| B-14 | DOC | 3d header, THE NON-GOAL LIFT | `--rehand` MODELS the row where admitted (re-found hit, not the kept one). |
| C-4 | FIX-NOW (text), option (i) RULED | 3d-C "THE FIX, the GENERAL FORM" | ONE twin rule, enc.c's F-1, for every entry: internal caller -> `static <p>__<entry>`; exported -> plus a forwarder; kept -> the twin alone. One accessor in the entry layer that enc.c's F-1 naming calls. Supersedes r199 C-2. check_entries.py listed (resolver right as written). |
| C-5 | FIX-NOW (text) | 3d-C "TEXT READERS RE-AIMED" | entry_ranks.tsv rows `tie`/`vm-in`, S1069, run_encoding_checks.sh, run_shell_checks.sh, and `rx_info`'s `.next`/`.next_n` initialisers, each printed by the grep that found it (three greps, commands in the text). |
| A-3 | FIX-NOW (text) | 3d-A "MECH ROWS ANCHORED IN THE REWRITTEN EMITTER" | S4031, S4064, S4091, S4092 re-anchored/re-REACHed, witnesses re-checked under SYNC-PRIME; S-NEW-5 IS S4092 re-anchored; S-NEW-4 and S4031 both kept (different mutants); grep in `mech_anchor_grep.txt`. |
| A-4 | FIX-NOW (text) | 3d-A PLANTS, S-NEW-5 | `a+(?!bc)` dropped (equivalent mutant); a truncated-window witness is found by running the plant. |
| A-5 | FIX-NOW (text) | 3d-A SYNC-PRIME premise; the SYNC/FOLD sentence | The premise holds by construction (window-determined context + minimized priming machine); the pair-walk check (algorithm and bound stated) moves to the test tier (product_check), never charged at compile time. "Exclusive" corrected: overlap only at `before = 1`, precedence FOLD. |
| D-3 | FIX-NOW (text) | 3d-D PLANTS | S-NEW-9's killer declared: the unit's identity sweep (diff list EQUALS the declared mover list, fixed before data); witness default `a{200,500}?` (fact FALSE) must not move and moves under the plant. S-NEW-9b (replay dropped) is the answer plant. |
| M-3 | FIX-NOW (text) | THE ACCEPTANCE item 3 and outcomes; D206 addendum 4 | Floor x1.044 (R-2 verbatim) in item 3 and in D206 addendum 4; readings (b)-(e) as ruled; outcome (ii-p) for PREDICTED-and-LISTED regressions (`grow-lb-alnum36` short), (ii-u) triage lane for unpredicted; the utf8 known limit recorded. Residue paragraph and bench row 2 cite updated. |
| M-4 | DOC | 3d-C "WHAT EACH CALLER PAYS" | `lka-nonatomic` shim x1.35 (x1.354). |
| G-2 | DOC | 3d-B WINDOW_RESEED bullet | The PRICE family {`landmark`, `window-reseed`}, one cost term; unlock and trigger named. |

r201's process changes (critic SKILL, COMMON template) and its recommendation to the D27 author
are the manager's; not in this lane's scope.

## Revision

Commits on lane/u3fixd3 (off 7ab6d4515): e95f4d222 (header, 3d-C), 0bea706ab (3d-A, 3d-B
text), 4ec3a715a (3d-D, acceptance, D206 add. 4, evidence scripts), and the final commit (drill
figures F-5/F-6, evidence outputs, this report, the history index line).

Files changed:
- `docs/design/checkers.md` — status line; a REVISION 12.2 block; U3 step 3d: header rulings,
  3d-C twin rule and text readers, 3d-A premise/SYNC-FOLD/mech rows/plants, 3d-B accept replay,
  predicate readers, HAT/WINDOW rows, K < 0 readers, run-time card, 3d-D entry state, rows,
  fix and plants, THE ACCEPTANCE item 3 and outcomes, the residue paragraph, bench row 2's cite,
  TREE AND RUNS F-5 and F-6.
- `docs/dev/decisions.md` — D206 addendum 4: floor confirmed x1.044 (R-2 verbatim), readings, the
  utf8 known limit.
- `docs/dev/lanes/u3fixd3_evidence/` — README, greps, prototype scripts, drill outputs.
- `docs/dev/history/claude_md/docs__dev__lanes.md` — this report's index line.

Every reader list in the text is printed by the grep that found it (commands quoted beside it).
Spec files are cited by section and plan rows by tag. Nothing under src/, cli/, lib/, memfn/src/.

## STATE AT HANDOFF

- Last ruling read: none. `docs/dev/lanes/u3fixd3_rulings.md` was empty at every check, including
  the check before the final commit (no R-n issued to this lane).
- Box work finished 13:31 (both drills ran under `scripts/boxlock` after queue job
  200-main-k182fix-test released the box; that job ended RED rc=2, not this lane's job). Nothing of
  this lane's is queued or running.
- Checks RUN in the worktree before the final commit: `make -s test-plan-lint` PASS (2/0),
  `make -s test-spec-history` PASS (11/0).
- NO BUILD GO: design only. Per-unit readiness as this lane judges it: 3d-A, 3d-B, 3d-C, 3d-D
  READY for the build go, with one obligation carried into the build: S-NEW-9b's reaching witness
  and the 3d-B scan-edge entry shape are unreached today and fail loud until reached.
- Open questions for the manager: (1) whether the B-7 by-class witness `(?<=abc)\b` should also go
  into the K182 corpus now (it reads right at 987aaf1b2, so it is a guard, not a fix); (2) whether
  the `CT_CAND` restriction of 3d-D should be reviewed against the vacuity argument alone, given that
  F-6's composed leg shows the CT_LOWER elision answering right under the replay.
- Scratch to clean: `$PCREC_TMPDIR/scratch/u3fixd3/` (tree copy, objects, drill outputs).

OWED: none
