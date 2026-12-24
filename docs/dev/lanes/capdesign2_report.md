# Lane capdesign2: the captures design ([ENG-TDFA] U4), revised after review r354

## Summary

`docs/design/dfa_engine/fixcap_design.md` now proposes the SPLIT: search and find-all end at the DFA's span and fill the
groups by addition; match-here keeps today's VM code. Built in a scratch trial (19 hunks, `capdesign2_evidence/trial2.patch`),
no product code. Instructions against today, mean / patterns worse by more than 4.4 %, 471 patterns:

| | full move (old text) | split (proposed) |
|---|---|---|
| size | 0.43 / 4 | 0.53 / 0 |
| search, the match alone | 0.51 / 5 | 0.51 / 5 |
| dense find-all | 0.53 / 3 | 0.54 / 3 |
| no match, 4 KB | 0.73 / 6 (x2.33) | 0.73 / 6 (x2.33) |
| match-here at a match / wrong first byte | 1.20 / 315; 1.07 / 305 | 0.97 / 0; 0.96 / 0 |

The review's 44 patterns: match-here x1.40 -> x1.00, search x0.51 in both. All five tunes agree. The split does not cost more
than it saves: it gives up a tenth of the size (3.29 MB against 3.09; today 4.92) and loses no match-here cell but two long-run ones (at most 9 %, same C text).

## Decisions

For main to confirm; each is reasoned in the design.

1. DIFFERS FROM YOUR RULING ON F1: every resolved non-nullable pattern is split, not only those needing no resume stack. "Needs
   no resume stack" is known only after the VM program is emitted (a second compile attempt); the rule as ruled was measured too
   (MIXED, §5.1): 86 KB smaller, match-here 0.89, but six patterns lose, one x6.4. It can be a later row.
2. The seam: `cand_finish_of` takes its asker; the search's engine is one value written in `pcrec_select_engine` (§4.2).
3. The search must be built from the exact (product) lowering: with the hybrid's own scan the trial gave 12 wrong rows on two
   lookaround patterns (§4.3).
4. `RX_ENGINE`, WHY, the frame and budget stamps do not change. One new stamp, `RX_VM_SEARCH`, so U4d is ONE abi step.
5. Public flag `-fno-fixed-groups` (name proposed), one of 26 bits; it is also the timing twin.
6. The full move stays for `--engine=dfa`, `&` and the UCP boundary (U4c). `-fprefilter` keeps compiling (F4 vanishes); K238's
   patterns and the two big utf8 ones need no exception any more.
7. Timing rule: 5 classes x 3 regimes, each its own cell and measured floor; the 1.35 line is gone. 69 patterns, 1.7 to 3.8 h.
8. U4a loses `emit_compound.c`'s fill (S895, unreached) and gains the asker parameter.

THE OWNER'S QUESTIONS are now `captures-build-go`, `class-string-search` (NEW: six class strings search x1.5 to x2.3 slower on
text without a match, as their group-free twins do today) and `group-zero-reach`. `match-here-cost` is withdrawn.

## Checks run

- Census: 503 patterns, 7,764 rows at each of 5 tunes: every match and slot equal to today's.
- Generated: 3,600 patterns, 41,172,483 calls, 4,347,451 matches against libpcre2 10.46: 0 wrong; 1,334 patterns never matched.
- Match-here's C text equal to today's on 463 of 471; the other 8 never match and become empty DFA artifacts.
- NOT run: any timing; `make test` (no product change); UCP patterns under the split; the literal sweep of the tests (U4d's).
  gcc warns of one unused static in some trial artifacts; the build must drop it.
- `summary_lint.py --drift`, `make test-doc-lint test-plan-lint`, `scripts/lanecheck`: run on the committed text.

## State at handoff

Complete; branch lane/capdesign, docs and evidence only. Rulings file read before the commit: empty, no entry applied. Scratch
(`/var/tmp/pcrec-pcrec/scratch/capdesign2/`, 1.3 GB) can go; the trial rebuilds from the patch (§11). Next: main's review of
decision 1, then the page to the owner. I also added the missing history-index line of lane capdesign's report.
