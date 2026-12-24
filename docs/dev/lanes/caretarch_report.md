# Lane caretarch: architecture note for `^` on the ordinary scan

## Summary

- Note: `docs/design/caret_scan_arch.md`, DRAFT, at T = 2445eaca0c3335d18cd9cc05e3d5534e37322da8. No edit in src/, cli/, lib/ or memfn/src/.
- **The stop rule did not fire.** `^` is one new row of the context table plus one changed read; no special arm in the machines. Shown on a scratch copy.
- 54 patterns move (1,048 hold `^` or `\A`): median 0.38 of today's instructions on 256 KiB of text; K199's and K238's shapes are cured.
- 326 start-pinned, 36 line-start and 31 split patterns do not simply move. Each group is named by a property.
- **Surprise:** the shipped split (`^\s+|\s+$`) would vanish with no error, about 11,000 times dearer on 256 KiB. Its admission test reads the route's name. Remodel RM-3 fixes that first.
- The 15 patterns that "fell to the VM" fell by the study's spelling, `(?!\z)`. No site needs a change.

## Decisions

- Start-pinned patterns keep the single attempt. The alternative, answering from the match-here machine, was tried: right answers, but about 30 instructions more a call and up to 1.45 times per byte.
- `line-start` is a temporary row of the scan-choice table. It goes when the ordinary scan can skip from the state it is parked in and the kit's one-byte jump (U5) is there.
- [OPT-ATTEMPT-SPLIT] falls away only for a start arm beside a free arm.
- For main, no ids used:
  - a bug in today's code: `(?m)^` with `-e utf8` reports a match beginning at a stray continuation byte (`61 0a a9` from 1 gives `(2,2)`), against match_api.md §9.5¶1;
  - K199's witness returns `PCREC_ERR_FRAMES` in utf8 from 2,304 bytes of `key=maad\n`;
  - one owner question, `worst-text`: up to 2.55 times more instructions on a short text built against the pattern (median 1.17).

## Checks run

| check | result |
|---|---|
| premise test, five patterns | as the brief says, except that `(?<![\s\S])` takes `landmark-walk` |
| today against the row, byte, every attempt-scan pattern | 443 same, 0 different, 1 refused (`\A\Gx`; cured by RM-2's reading), 3 stay |
| the same, utf8 | 444 same, 3 flagged, 1 refused, 3 stay. Flags: two are the §9.5 bug above, one is today's VM giving up |
| patterns without a start anchor, byte | 5,723: 5,230 identical, 493 refused by both |
| corpora assertions, base, lookaround on the full trial copy | 37,445 pass, 0 fail |
| `\G` mixes, every text up to 6 bytes over 4 letters | 0 different on 10 patterns |
| doc lints: plan-lint, spec-history, doc-lint, claudemd-size | all pass |

The first two rows ran before `two.py` set the split patterns apart, so they include the 31 of them; a re-run today counts those under `--class split`.

Not checked: no timing (every number is an instruction count); utf8 for patterns without a start anchor; `make test` on the trial copy;
that RM-1 to RM-3 move no byte (argued, not built). The answer comparison is against today's artifact, so only the corpus run is independent.

## State at handoff

- Branch lane/caretarch, committed, not merged, not pushed. Last ruling applied: none (the rulings file holds only its header).
- Evidence: `docs/dev/lanes/caretarch_evidence/` (patches, scripts, `results/`). The patches are trials for a scratch copy, not proposed code.
- Scratch left in `/var/tmp/pcrec-pcrec/scratch/caretarch/`: four built trees and the runs' temporary directories; nothing there is needed.
- No process of this lane is running. Next: the critic round on the note.
