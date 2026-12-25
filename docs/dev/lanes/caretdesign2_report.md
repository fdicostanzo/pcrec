# caretdesign2: revision 2 of the design for `^` on the ordinary scan (2026-12-25)

## Summary

`docs/design/caret_scan_design.md` is revision 2; the owner's page is `docs/dev/lanes/caretdesign2_owner.md`, question `caret-price`. Design only: no file under `src/` changed.
**One premise of the brief is false.** What landed on main does not cure F1 and F2 for the moved patterns: 63 times (`(?:^|,)[^,;]*;`) and 60 times (`(?:^|x)q[^;]*;`) are still there. K249's ruling R-2 leaves out patterns with several first states, and every `^` pattern that moves is one. The design carries the cure (`front` cell), tried: both 1.00.
No wrong answer was found in today's code.

| r336 | where it is fixed in the design |
|---|---|
| F1, F2 | "The table", the `front` cell |
| F3 | owner's page; "What it does to the moved patterns": up to 8.87, not 8 |
| F4 | "The timing that decides the landing"; `verdict.py` was run on the figures first |
| F5 to F8 | owner's page; the guide text under "What the artifact says"; "The jump rule" (a refusal goes back to him) |
| F9, F21 | "What it does" in U-F; standing question 3 |
| F10 | "The bound" (follows a call) |
| F11 | "Which machines take the row" (every NFA build listed) |
| F12, F13 | "When the machines do not fit": no ladder rows, the compile runs again; size witnesses |
| F14 | `one-byte-before`: 256 values in byte |
| F15, F16 | RM-3; RM-1 "Home" |
| F17 | "Checks" of U-F (level check, the only catchers marked); the memo's row dropped |
| F18 | the readers in U-F, RM-1 and U-A's spec list |
| F19 | U-F "Where it applies" |
| F20 | already a line of [ENG-ABS-CARET] on main, with its trigger; nothing to add |

## Decisions

- **U-F and U4d-i are one mechanism** (same variable, value and place). U-F lands once and first; U4d-i becomes a pointer (text proposed in the design; `fixcap_design.md` not edited, its lane owns it) and its tests move to U-F. U-F also covers the character walk, which got the jump with D232.
- **A second whole run replaces the three ladder rows** (the shape K244 gave the `--tune` positions), with one column on `fit_rungs[]`.
- **A split asks first** whether only the ordinary scan can host a look-behind: since K235 a refused part fails the whole compile, and K199's pattern ended in an internal error on the trial.
- **U-A lands in two steps,** built but off, then on after the timing.
- **Known figures over a limit, for the owner:** U-F 41 readings over 1.03, 15 over 1.05, largest 1.16, ordinary text 1.07; U-A's losses by kind 8.87, 5.49, 4.83, 3.58. The factor 1.25 on U-A's figures is my choice, and says so.

## Checks run

All instruction counts or answer comparisons against main at 8e2904663, trial compilers in borrowed copies. `caretdesign2_evidence/results/`.

- Sweep of 6,543 patterns, both encodings: RM-1 and RM-3 alone move 0; U-F moves 166 and 224 by one line; 54 searches move in each encoding.
- Answers against libpcre2: feature 888,136 questions, 0 different; floor 4,987,292, only the recorded PCRE2 bug; floor one byte late, 157 of 166 patterns red.
- Losses: 162 generated patterns in each encoding, 75 jump patterns, named cells. Compile cost: `ctime.txt`.
- Near a limit: 13 patterns, nine option sets; all 62 compiles that fell back are today's to the byte.
- `verdict.py` on the figures; each row V1 to V5 seen to fire on a planted cell.
- Lints: plan_lint 0 violations; doc_census 0 problems; spec_history 11 passed; CLAUDE.md sizes within limits. `summary_lint --drift` names two summaries, `captures_tdfa.md` and `checkers_lookaround.md`; neither comes from this lane.

## State at handoff

- **Waits for:** the owner's `caret-price`; a critic round on revision 2 before a build go.
- **Not run:** any timing, any `make test` section, axes, mech. The design's "Not run" names what the trial does differently from the design.
- **For the search kit, if wanted:** the largest loss is a `memchr` called again every other byte.
- Borrowed copies: all four returned.
