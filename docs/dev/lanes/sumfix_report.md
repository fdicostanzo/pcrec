# sumfix report: r236 FIX-NOW items on the summary tier

Lane sumfix (sonnet), 2026-12-15, branch lane/sumfix cut from lane/sumtier 9db1db1d3, then `main` merged in (so the r235/r236 reviews resolve and the summaries verify at a newer tip). ADMIN lane; no `src/`, `cli/`, `lib/`, `memfn/src` edits.

## Fixes by id

Summary text (each checked against the source the critic named; qualifiers quoted, manager readings marked):
- ACC-1 checkers_lookaround: [U3-REBENCH] now says b159win RAN (48 faster / 13 slower of 64, O-128 / I-190) and what stays open. Plan row [U3-REBENCH] corrected: STATE blocked -> started, the stale 2026-12-13 status replaced, `next:` names the open items. FRESH 03:10 tag reworded to match.
- ACC-2 checkers_lookaround, pred_mapping: the hosted body is capture-free, assertion-free, cut-free, reference-free with every repeat bounded (tuning.md section 2.32 row 2); atomic/nested/context-node and unbounded lookahead bodies not moved.
- ACC-3 checkers_lookaround, search_kit: (E) "100% on the four walk-stuck representatives, no answer difference on 113 patterns", dense cost named (8 of 87 shrink, 3 with the peek); (b) "about half of the K3 dense loss in cycles"; (a) REFUTED as tried; (d) REFUTED in scalar form, SIMD form not measured.
- ACC-4 captures_tdfa: the cap dial is the owner's "agree (a) with lean", conditional and to be confirmed at the design round, not a settled raise-only dial.
- ACC-5 checkers_lookaround: next step = the arch note was drafted and r235 says NOT ACCEPTED, revise through a fresh architect lane (verified against r235 lines 152 and 171). FRESH gets a dated line.
- ACC-6 pred_mapping: "Block 1 was the checker product" dropped (no source in the tree; the phase table puts the checker product in phase 6). "Guiding light" marked as owner's word with its only tree record (D208's memory cite). Counts 74/33/28/13 and 15-of-33 kept (held).
- ACC-7 pred_mapping: infinite-label backreference reworded to "not proved regular, so VM today (D208 (3))"; the block cite dropped.
- ACC-8 search_kit: cli.md section 1.24 (flag) with section 1.16 para 5 (default).
- ACC-9 search_kit: "the report classes 33 of 34" and "11 of the 13 did not reproduce" carried.
- ACC-10 search_kit: (d) is a resumable SWAR mask search, not memchr.
- ACC-11 checkers_lookaround: F19/F20/F21(a) re-run by the coordinator, nine slow cells reproduced by the bench; F21(b)/F22 critic-measured only; K190 "to be fixed at the class level".
- ACC-12 captures_tdfa: "456 of 820 admitted" vs "the older 739-pattern evaluation" for 409/217/113.
- ACC-13 checkers_lookaround: "U1-U3 step 4 landed; U4 onward unbuilt; step 5 still to do". pred_mapping: no predicate-language block is built, only the checker rows.
- Re-verification: all four pilots re-checked at the merged tip; `verified:` set to its sha (a commit that is an ancestor of HEAD). Anchors that moved since 45aa532be: [U3-REBENCH] (this lane's edit) and r235 (read, held); nothing else.

summary_lint.py (scripts/summary_lint.py), each with a fixture and selftest case:
- LINT-1: a `verified:` sha that is a commit but not an ancestor of HEAD is RED ("is a commit but not an ancestor of HEAD"), and produces no drift noise.
- LINT-4: references inside `code spans` and fenced blocks are ignored (fixture gamma.md quotes `[NO-SUCH-TAG]`, `D99`, a path, and a fenced `[FENCED-TAG] D98 ...`, and is green).
- LINT-5: drift compares whitespace-normalised text (plan row, REFERENCES key, D entry, section).
- LINT-6: `D<n> add. <k>` compares only that addendum's text (opener forms: `### D2 addendum 1`, `- **D206 addendum 4`, `**D147 addendum 2`, `- **Addendum 5`; the unnumbered one is addendum 1), whole entry if the addendum cannot be located. Fixture: a second D2 addendum; gamma cites only add. 1.
- LINT-2, -3, -7: NOTED by the ruling, not touched.

## Sabotage

Each fix disabled in a scratch copy of the lint (symlinked tree under $PCREC_TMPDIR/scratch/sumfix/sab), selftest run:
- is_ancestor forced True: 1 case fails (sidesha RED plant).
- strip_code identity: 6 fail (the green control and every control that rides gamma.md's code spans).
- norm identity: 3 fail (the three whitespace-only controls).
- d_addendum_text returns None: 2 fail (gamma drifts on D2 main body and on addendum 2).
Unsabotaged: 33 cases, 0 failed (was 26 at sumtier).

## Checks run

- `python3 -I scripts/summary_lint.py --selftest`: 33 cases, 0 failed.
- Real tree `summary_lint.py --root <worktree>`: checks passed 162, failed 0; DRIFT 0 summaries, 0 fresh expired (drift count on the real tree: 0).
- `make -s test-doc-lint`: PASS (summary_lint over the real docs/summary/, 20 checks, doc_census 0 problems).
- `make -s test-plan-lint`: PASS (0 violations).
- `scripts/check_claudemd_size.sh --all`: 502 files within limits.
- `make test-codegen` (TT-9): exit 0, no `*** [test-` lines.

## STATE AT HANDOFF

Branch lane/sumfix holds everything, committed (WIP commits plus the merge of main). Rulings file: empty at last read, no entries applied. Open: nothing owed by this lane. Heads-up for the merge: the lane contains a merge of main (99287bba9 + r236), so it fast-forwards or merges cleanly onto main; plan.md's only change is the [U3-REBENCH] row.
OWED: none
