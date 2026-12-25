# Lane caretdesign: the design of [ENG-ABS-CARET]

## Summary

- Delivered: `docs/design/caret_scan_design.md`, DRAFT rev 1. No edit outside docs/. Rulings file: no entry for this lane; caretarch3's R-1 and R-2 are applied.
- **The nearer floor was tried first, and it holds.** The ordinary scan's backward pass stops at the place the entry's jump gave. 0 new differences from libpcre2 on 2,428,448 questions over every corpus artifact it changes (173 byte, 224 utf8), and 2,820,172 on two hostile families.
  K199's pattern goes from 288 times today to 1.85. So D229's exception is not needed, and the design proposes none; `jump-rule` is restated for the owner.
- **A nearer floor still, at the last landing of the jump, is wrong:** `(?<=YZQW)(?:bYZQW)*[^b]`, a corpus pattern, reports a late start. The design says so and keeps it as a sabotage row.
- It also gains for patterns without `^`: `\bkey=[a-z]+[^#]*d\b`, 256 KiB with one match at the end, 4.48 million instructions to 25 thousand.

## Decisions

Where the design leaves the note:

1. A unit before the others, U-F (the floor).
2. The row `line-start` keeps the test for any ONE byte, against r332 G6's newline-only wording, which had not been run. Run now, that wording costs 53 to 297 times today at 8 KiB on texts without the byte. The row is renamed `one-byte-before`.
3. K199's pattern is the only heavy loser in the corpus, not in general: without U-F 24 of 75 patterns written for the purpose lose over 4 times.
4. The scan-choice table ends in a row that cannot be denied (`denied`); the ladder gets three rows, not one, because the two engines meet different rows at a size limit.

The switch is `-fno-one-pass-caret`, a public bit (it can be slower), no new stamp. The verdict rule of the timing is in the design, written before any data.

## Checks run

Commands and outputs: the design's "Commands"; `caretdesign_evidence/`.

| check | result |
|---|---|
| corpus movers of the floor | 173 of 5,942 byte, 224 of 6,016 utf8; all `reverse-pass` with a handoff |
| their cost against no floor | median 1.00; largest over all texts 1.16 byte, 1.11 utf8; ordinary text at most 1.07 |
| the 54 moved patterns with the floor | largest 3.00 in both encodings; medians as in the note |
| 75 hostile patterns | largest 2.66 byte, 2.14 utf8 (290 and 204 without the floor) |
| newline-only line-start test | 24,060 questions, 0 different; costs as above |
| limit witnesses of the note with the floor in | as in the note |
| corpus suite (`tests/harness/run.sh`, all 346 files) on the trial with the `^` feature and the floor | 122,606 cases pass, 0 fail |

One run was thrown away: the first `early` build failed to compile and measured the old binary. It was repeated in its own tree; only the repeat is in the evidence.

## State at handoff

- Not run: any timing, `make test`, `make test-axes`. The design's "Not run" lists the parts no trial has.
- Not looked into: why the floor costs up to 1.16 on a few texts; why `[a-z]?error: [^#]*;` in utf8 only halves.
- For the review: the first hostile family did not catch the wrong floor, the corpus did; the second (`fam2.py`), written from that witness, does: 72 of its 288 patterns go red.
- Open for the owner: `jump-rule`, restated in the design's first section.

Main, 2026-12-24: R-1 (the owner's answer to `jump-rule`, D229 add. 1) reached the rulings file after the lane had read it. Main folded it into the design's first section and "The jump rule".
