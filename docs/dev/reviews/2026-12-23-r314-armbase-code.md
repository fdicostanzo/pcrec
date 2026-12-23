# r314 armbase (code): the project's own checks repaired (K225, K171, K35, K145; K131 and K26 closed)

**Subject.** lane/armbase d97726e7d (holds lane/oldchecks 7961a487a) against c2da7b47c. No compiler source moves (src, lib, cli, memfn, analyze, shared compared, byte-identical). Freeze: main 2873ccf56, origin/main 00e0ba799. FREEZE DRIFT at hand-back: see the end.

**Verdict proposed.** The central repair is real. An inert plant now reads UNDETECTED on `codegen`, an arm that is red on the clean tree is reported and never counted, and all 16 changed rows give the verdict their files state (each was run). Land after F1 to F9. None of them brings the old fault back on a green main. Two of them (F1, F4) can lose a real detection today; both do it loudly, as a red run.

## Lenses as run

| lens | model | question | why |
|---|---|---|---|
| scoring: check adequacy | opus | can the new scoring still give a wrong verdict? | the central promise |
| rows: general form, by-row adequacy | opus | does each row's arm hold its detector, and is the class closed? | 16 changed rows, 87 rows naming `codegen`, one new stamp check |
| scripts: portability, checker mutation, cost | sonnet | are the changes outside the scoring right on both systems, and what do they cost? | 60 small script edits |
| coordinator, inline | - | inert plants on real arms, the changed rows, the trial merge, verification | critics run no suites |

## Findings

**F1 (SCORING-1): a real detection in an included corpus file reads as a miss. Proposed FIX-NOW, small.** The harness arm re-runs only the failing files on the clean tree, one at a time. Some included files fail when run alone on a clean tree (`tests/code/frag/frag_code.rxt`, `pin3_mid.rxt`, `pin4_leaf.rxt`: they expect a refusal that only the file including them causes). A plant that breaks only those reads UNDETECTED, "clean tree fails the same", though the clean run of the whole target is green. Re-run by me with row S1684's edit: plant 2 failed, clean target 9 passed and 0 failed, verdict UNDETECTED. No row does this today (S1684 uses another arm); 66 harness rows run the whole corpus and so these files. Fix: a single-file run may say "new", never "the same"; confirm "the same" on one clean run of the row's whole target. The simpler general form is that run alone, cached by target and flags, which removes the per-file loop.

**F2 (SCORING-2, 3, 4, 13): on a red base, the harness arm can still call an inert plant DETECTED. Proposed FIX-NOW, small.** This is K171 again, in four shapes: a failure line that quotes a second path; an included file when the scratch root is reached through a symlink (/var on macOS is one: expected there, not run); a clean run that ran no case at all; VERBOSE=1 in the environment. Each re-run by me. The tried fix (strip both spellings of the root, a key regex that stops at the first colon, drop `PASS ` lines) turns the first, second and fourth to UNDETECTED; the third needs "passed + failed > 0". Needs a red corpus on main to matter.

**F3 (SCORING-7): a waiting row can hang until the job's time limit. Proposed FIX-NOW, small.** `clean_baseline` waits for a lock with no owner check, no bound and no message. Holder killed: the waiter was still waiting 12 s later for a 4 s job. Directory not writable: silent loop. The "done" mark cannot be written (a full disk): the clean arm ran 319 times in 3 s. On the cloud that is 180 minutes. Fix: the holder's pid in the lock, take over when it is dead, one run only, and "err" when the log or mark cannot be written.

**F4 (SCORING-6): `boolops` without libpcre2 loses a real red. Proposed FIX-NOW, one line.** The plant side counts a red even when the oracle is missing; the clean side takes the skip path and records no count, so the row reads ANOMALY where it read DETECTED before. 58 rows name the arm. `framebuffer` has the needed exception; this arm was missed. By stub, not on a box without the library.

**F5 (ROWS-1, 7, 8; coordinator): the class is closed for one arm, and one more arm has it. Proposed FIX-NOW for the arm, PLAN for the general form.** `rxtsource` pins a sha256 of a marked region of tests/harness/run.sh. I planted one changed comment word there: `rxtsource:1fail/303pass`, NOW DETECTED. The clean tree passes, so the new control cannot see it, and S5181 looks at `codegen` only. Rows S194, S196 and S198 edit that region. S194 has a second, true red in the same arm (the parser comparison), so its verdict stands. S198's header says this arm must stay GREEN, and that is false. S196 has its own true reds (330 corpus failures); S198 is truly caught by `harness` (1 failure), and its one `rxtsource` failure is the hash. Fix: the pin stands aside under MECH_PLANT_TREE, exported once for every arm, and a second inert row in that region. My inert sweep of the other arms is under PROBED-AND-HELD. General form: the runner plants one comment edit per arm and file it is used on, and an arm red there is unmeasured. Trigger: a new arm, or a row whose file is new to its arm.

**F6 (SCORING-11): the two self-tests miss 16 of 30 broken rules. Proposed FIX-NOW, small to medium.** Re-run by me: 16 survive. The ones that matter: the "clean" run using the plant's tree, or the plant's compiler (every red then equals itself); the harness verdicts "same" and "error" read as "new"; the lock and the cache removed. Fix: the stub arm reads its count from a file under `$tree`, `$pcrec` and `$lib`, and the harness cases of F1 and F2 become rows of the self-test.

**F7 (SCRIPTS-1, 2, 9): the locale check says "every", and it is not. Proposed FIX-NOW, small.** (a) On macOS it should be red on a clean tree: it uses `\b` in `sed -E`, which BSD sed ignores (the same file says so at line 444), so `comm=` in scripts/safekill:361 counts as an unguarded `comm`. Shown by removing that sed line, not on a Mac. (b) A command after `{`, `then`, `do`, `else`, `if`, `!`, a backquote, `xargs` or a case label is not seen. Three unguarded sorts are live: scripts/gestalt:386, tests/code/card_inline.sh:113, tests/landwalk/card_lwalk.sh:118. K35's FIXED text claims there are none.

**F8 (SCRIPTS-7): summary_lint reads any git failure as "no history" and passes. Proposed FIX-NOW, small.** Run by me on a checkout with 4 bad shas: 4 failed; the same checkout with git refusing it for ownership: SKIP, 0 failed, rc 0. Fix: skip only where the root has no `.git`, the rule the codegen suite uses; otherwise red.

**F9 (SCORING-5, 9, 10, 12): four small scoring repairs. Proposed FIX-NOW with F1, small.** `encoding` compares counts, so a plant that swaps one failure for another reads as a miss: drop its exception and treat it like every other arm. A compile failure the clean tree also has is charged to the plant. A wall kill still reads as a detection in `registry` and `memfnd27frame` (older than this change). The end report is silent on a clean run that gave no count and on a failing harness clean run.

**F10 (ROWS-4): a stamp and its contract disagree. Proposed: a new K entry, not this lane.** `-e utf8 '(*UCP)x\B'` stamps `RX_DFA_SCAN "char-step"` and `RX_DFA_TABLE "none"`, but its text holds two numeric transition tables. tuning.md 2.13¶3 allows "none" for `attempt` and `empty` only. Re-run by me. Older than this change. The new check compiles without `-e utf8` and cannot see it. Rule which side is right, then add one utf8 cell.

**F11 (ROWS-3): S150, S151 and S152 are caught by a refusal, not by a wrong answer. Proposed DOC now, PLAN for the rows.** The verdict is true and the comments say so; SAB_DESC still claims the old effect. The critic also made the count agree with the short list, so the compiler no longer refuses: no answer moved on 66 patterns over two-letter subjects. So nothing holds the answer. Three two-site rows, expected UNDETECTED, would keep that gap counted.

**F12 (ROWS-6): S745's text is stale. Proposed DOC.** It names four detectors and its arm runs none of them. It is still caught: 45 codegen failures, run by me on the merged tree. The critic traces them to a compiler refusal.

**F13 (SCRIPTS-6, SCORING-8): clean-run time is charged to a row, and a cached clean result can outlive its settings. Proposed FIX-NOW if cheap, else before the next reweight.** Per-row seconds now include clean runs and lock waits, and they weight the cloud shards. A clean run cut by its wall stays cached when the wall is raised, and a changed CC reuses the old result; only a caller who supplies MECH_SCRATCH is exposed.

**F14 (SCRIPTS-3, 5): two lints accept more than they say. Proposed PLAN.** An `export LC_ALL=C` inside a function or a here-document counts for the whole file. The reach-arm lint takes the `.sh ` ending of any file name as a running word. No live case of either.

**F15 (SCRIPTS-11): the plant pass's self-test is red on one core. Proposed NOTED.** "a grandchild escapes the group" fails pinned to one CPU and passes on four; both run by me on the first trial merge. The code of the case is older than this change. A loaded runner could show it as a false red in `test-codegen`.

**F16 (ROWS-2, 5, 9, 10; SCRIPTS-4; SCORING-14): NOTED or REJECTED.** ROWS-2: S1096 reads 3 failures in `memfnfinder` and 0 in `candoracle`; one of them is a source-line count, and I did not trace the other two: NOTED, look when the row is next touched. ROWS-5: no matrix arm runs the script that checks the table stamp's VALUE: PLAN, trigger the first row that plants one. ROWS-9: the ASCII half of run_ctext_ascii.sh uses `grep -P`, absent on macOS, older: PLAN. ROWS-10, SCRIPTS-4: REJECTED, no wrong verdict follows. SCORING-14: NOTED, not shown on the real program.

**F17 (coordinator): the branch conflicts with main. Landing step.** `tests/ci/cloud_mech_shards.tsv` and `docs/dev/history/claude_md/docs__dev__lanes.md` conflict against main (checked at e8f6aff23 and again at 7bb0d44f5); regenerate the first and run the cloud population check. On that merged tree the locale check is green. One row main added or changed since the base names `codegen` (S452): DETECTED there under the new scoring.

## PROBED-AND-HELD

- **Changed rows, each run by me:** S5181 UNDETECTED as declared (codegen 0 of 362). DETECTED: S101, S150, S151, S152, S154, S744, S910, S3684, S4401, S4917, S5166, S5167, S1622. DETECTED-BUILD: S1620, S1621.
- **Inert plants on real arms:** one comment edit in src/gen/emit_dfa.c through 111 of the 126 arms, and one in memfn/src/compose.c through 29 kit arms. No arm went red because of the plant. `n2sample` was red and reported as red on the clean tree (K229, known); `g2n` skipped on this host. Not run: `harness` and the 14 long arms (`resource`, `compound`, `emitsweep`, `anchdiff`, `clskit`, `clsfold`, `g2pres-asan` and the seven identity gates).
- **125 arms driven through the real scoring with stubs, 875 verdicts:** clean green gives DETECTED; clean red gives ANOMALY; no trailer gives ANOMALY for 124 (all but `pc4`); an empty log gives ANOMALY for all.
- **Cost:** by estimate the worst shard goes from about 2,170 s to between 4,300 and 6,400 s of the 10,800 s limit. Table total 54 row-hours before. A named-rows run about doubles per row. No limit is in sight.
- **Parallel rows:** eight callers of one key ran the command once. Three arms build a trace library inside the shared clean tree; it is built aside and moved into place.
- **The RX_DFA_TABLE rule** held on 1 in 8 corpus patterns in byte mode, DFA and hybrid.
- **The simdguarded floor** (200 to 50 at the thinner sample) is a fair trade: the other floors stay whole, and no row relies on it.
- **`oracle none`:** seven kinds of case line are counted skips; the control still hangs without the line. The two runners that moved to the shared lister list the same files.
- **K131, K171 text** matches the tree. K26's leak control was not re-run.

## Not verified

macOS (F2's symlink case, F7a, bash 3.2): no Mac here. The cost figures are the critic's estimate.

## By-id completeness

SCORING-1 F1; 2, 3, 4, 13 F2; 5, 9, 10, 12 F9; 6 F4; 7 F3; 8 F13; 11 F6; 14 F16. ROWS-1, 7, 8 F5; 2, 5, 9, 10 F16; 3 F11; 4 F10; 6 F12. SCRIPTS-1, 2, 9 F7; 3, 5 F14; 4 F16; 6 F13; 7 F8; 8 held; 10 cost; 11 F15.

## Lessons for the guide

- A clean-tree control answers "is this arm red anyway?". Only an inert plant answers "is this arm red for any edit?". An arm needs both, and the inert one per FILE its rows edit: a hash or line-count pin is red for one file only.
- A control run on a smaller unit than its subject (one file for a whole target) is a different measurement. It may prove a difference, never sameness.
- A self-test of a control must fail when the control reads the subject's own tree.

## Freeze drift

main moved from 2873ccf56 to 7bb0d44f5 during the round (landstack6, the 0.1.1 beta, D214 addendum 1, D221 addendum 2, D225, K229 to K231); origin/main is f5b517492. None of these rulings touches the subject. lane/armbase did not move. The merged runs (locale check, S452, S745, S194, S196, S198) used e8f6aff23; nothing was built on 7bb0d44f5.

## Rulings (main, 2026-12-23)

- F1 to F9: FIX-NOW as proposed, lane armbasefix on lane/armbase. F1 takes the simpler general form (one clean run of the row's whole target, cached; no per-file loop). F5: the pin stands aside under MECH_PLANT_TREE, set once for every arm, and a second inert row.
- F5 general form (one inert comment edit per arm and file), F11's three two-site rows, F14, ROWS-5, ROWS-9: plan row [MECH-SCORE-REST].
- F10: K233. The stamp is wrong, the contract right: the text holds two indexed tables. Re-run by main.
- F11, F12: DOC in the same lane. F13: FIX-NOW if under 20 lines, else into the plan row. F15, F16: as proposed.
- F17: at the landing. No second round: main reads the diff and the two self-tests' mutation count.
