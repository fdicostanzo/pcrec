# Lane caretarch2: revision 2 of the `^` architecture note

## Summary

- Note: `docs/design/caret_scan_arch.md`, DRAFT revision 2, at T = 2445eaca0c3335d18cd9cc05e3d5534e37322da8. No edit in src/, cli/, lib/ or memfn/src/.
- Main was merged first. T stays the note's tree: both grep scripts print the same lines on the merged tree, line numbers aside.
- **The stop rule did not fire.** The character-stepped form needs no arm for `^`, only the set of every character. The groups that stay are named by properties.
- **"Stays" is now byte identity:** all 430 (byte) and 432 (utf8) corpus patterns on the attempt rows are identical with the feature in, no exception. 54 patterns change their search in each encoding.
- **Two things for main.** (1) Only the machines of a moved pattern take the new row, so revision 1's second remodel fell away.
  (2) A gap no finding named: under `--engine=dfa` the fallback did not run in the trial, and `^[ab]{14}a[ab]*c|d`, accepted today, was refused. It is design item 2.
- `worst-text` is rewritten and ready for the owner: median 1.26 and at most 3.00 times today's work on each pattern's worst text, 0.38 on ordinary text, with a switch.

## Findings answered

- F1: not this note's; filed by main as K243. Named under "Found on the way".
- F2: fixed. The set is every character; the refusal stays in U-A. Ten hand patterns: all wrong with the set of bytes, all right with the set of characters.
- F3: fixed. First row `no-anchor`; every later row is about a pattern that holds a start anchor.
- F4: fixed. Only moved patterns' machines take the row; byte identity is U-A's gate, exceptions: none.
- F5: fixed. Row `does-not-fit` and a rung before every rung that leaves the DFA; the finding's three patterns and the 16-atom one come out byte-identical to today, splits kept.
- F6: fixed. RM-3 reworded as proposed; 36 and 37 splits kept, proven-empty ones refused, 0 bytes moved.
- F7: fixed. The jump and its kit site stay; U-B takes patterns out of the row only. Stamps re-read; the critic's 14.4 is left out, not re-run.
- F8: fixed. Largest ratio over all texts, median, counts, ordinary text and size, all measured again. The review's 3.92 is gone: that pattern becomes a split (1.10 in byte).
- F9: fixed. Public deny, trace record, listing row (S20), and the switch is in the question.
- F10: fixed. `line-start` stays; a pattern leaves only by a rule that shows no loss, and none is known. Better cure per pattern: 24 of 34 over 5 % dearer on ordinary text, up to 2.69; worst text up to 5.50.
- F11: fixed. 606,286 to 213,113 confirmed; design item 3 covers patterns that newly reach a size rung.
- F12: fixed. 67 to 1,074 million confirmed, the same with the row; K199 re-scoped at landing.
- F13: fixed by striking the unlock from U-A. A row above `pinned` was tried and caught one pattern, which moves anyway.
- F14: fixed. The table is asked of the NFA; S13 left RM-1 and is a tree-level bound in U-A, its island half unchanged.
- F15: fixed. `pinned` reads the walk, not the fact; the implication is stated one way.
- F16: fixed. The table lives at or below selection's layer.
- F17: fixed. D168, D221, [LOOK-LOCATE], [CTX-FACTS-NEG], D161, [START-D2B] cited; pcrec keeps only the re-entry from the parked state.
- F18: fixed. REQ-OPEN `line-start-go`, asked when U-B is ready.
- F19: fixed. 1.35 against 0.92 to 1.21, a third of the work on ordinary text; [MATCH-SPLIT]'s trigger loses its witness.
- F20: fixed. K242's fix comes first; S9 joins its class.
- F21: fixed. S4 names `up_abs`; `sides_of` is the one home, and the walk's flag is not deleted.
- F22: fixed. S3 names the readers that assume two kinds of row.
- F23: fixed. S19, with witnesses; the scan edge and the pair proof still need one each, handed on.
- F24: fixed. S21 and binding checks per unit, from `scripts/anchor_map.py`. The declines and stamp files were read, not run.
- F25: moot. The remodel it is about is withdrawn.
- F26: fixed. The leading-factor walk covers both patterns; they stay, byte-identical.
- F27: done, one sentence in (e).
- F28: fixed. RM-4 is a no-mover unit before U-B; S4 needs no unit, with the reason.
- F29: fixed. Rows 2, 3, 16, 17, 19, 22, 52, 53, 30, 6c, both roadmap areas and the three hub lines have a disposition.
- F30: fixed. Two proposed rows in the register's columns.
- F31: done. Counts, seam column and jump row, rulings line, the owner's words as recorded, the denominators, corrections due at landing.
- F32: fixed. `price.py` sorts its texts and takes the largest ratio over all of them.

## Checks run

| check | result |
|---|---|
| premise tests, F2 and F4 | both repeated as the review says, on revision 1's design; both cured in the trial |
| drill, 6,520 patterns, both encodings | in `results/drill_*.txt`; the same files under PYTHONHASHSEED 1 and 2 |
| remodels alone | 0 patterns move, both encodings |
| libpcre2, patterns on `ordinary` | 95 patterns / 274,140 questions (byte), 96 / 272,882 (utf8), 0 different |
| libpcre2, refusal lifted, `(*UCP)` | 96 patterns, six of them refused today, 364,100 questions, 0 different |
| costs, both encodings, two hash seeds | same medians, maxima and counts |
| `--engine=dfa`, 525 anchored patterns, byte | 1 exit code differs: K199's witness, refused today, now accepted |
| doc lints: plan-lint, spec-history, doc-lint, claudemd-size | all pass |

One cost row in utf8 reads "different": today's VM gives up on K199's witness (`PCREC_ERR_FRAMES`), the trial finds the match.
Not checked: no timing; no test suite on the trial; utf8 under `--engine=dfa`. The numbers of probes P-1, P-3, P-6 and P-8 are revision 1's, not re-run.

## State at handoff

- Branch lane/caretarch, committed, not merged, not pushed. Last ruling applied: r329's rulings section; the lane's rulings file holds only its header.
- Evidence: `docs/dev/lanes/caretarch2_evidence/`. `feature_patch.py` is a trial for a scratch copy, not proposed code.
- Scratch left in `/var/tmp/pcrec-pcrec/scratch/caretarch2/` (built trees, temporary directories); nothing there is needed. No process of this lane is running.
- Next: main's short re-check of the note, then `worst-text` to the owner.
