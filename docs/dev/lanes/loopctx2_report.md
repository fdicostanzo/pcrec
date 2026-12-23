# Lane loopctx2: the landing fixes of the nested-loop closure check (K204, review r295)

## Summary
The closure now checks the order of nested loops once, when it arrives at a loop. The proof names both passes that number NFA states. No byte, status or message moved, and compiles cost slightly less.

## What was fixed
Commit 16b073b33, against 812263eb5.

- **L1.** `lctx_top`'s comment (src/ir/dfa.c) now says why the order holds for each of the two passes that number NFA states: the builder (`pcrec_build_nfa`) and `pcrec_nfa_mark_distances`. These were found by reading every caller of `nst` and every write to a state's edges. The unanchored wrap only appends states, none of them a loop; `minimize.c` and `scanedge.c` renumber DFA states, not these. `em_tails`' repeat arm (src/facts/endwin.c) carries the warning.
  - One correction to the review: a tail admitted inside an unbounded repeat would not refuse a good pattern today. With `em_tails`' test removed by hand, `(?:x(?:\s?)*$)+` gets a complete end mark but no renumbered machine is built, because the distance passes its limit first. The comment says so.
- **L2.** `clo_walk` reads the top once at the arrival: equal redirects, otherwise `top < s` is asserted, greedy and lazy alike. Every open uses the context its arrival was checked with, so the check at the open was redundant and `clo_open` is gone.
  - A plant the old place misses: number a loop head after its body, in the forward machine only. `(?:(?:a(?:a*?)*)+?)*` then built silently at 812263eb5 and is refused now. In a family of 1,620 such patterns there were 3; all 3 had built the right bytes, so no wrong answer was found. The case is rare because the reverse machine does not prune and so opens every loop.
- **L5.** K61's text and src/ir/CLAUDE.md name the present code. K204 says what was fixed, with figures, and stays OPEN with L3's table.
- S262, S4930 and S4931 are re-aimed; no row was added or moved, so the shard table is unchanged and S4969-S4970 are unused.

## Checks run
| check | result |
|---|---|
| Identity, corpus: 6,272 patterns, byte and utf8, auto and dfa | 0 moved |
| Identity, 3,000 random loop patterns of at most 160 characters, same four arms | 0 moved; 8 of 12,000 compiles hit the 20 s limit, so those are not compared |
| Instructions, corpus, 25,084 compiles | x0.9996 |
| Instructions, K204's witness (200 loops inside 200) | 43.66 G to 43.43 G, x0.995 |
| `make strict`, `make test-core`, tests/resource | rc 0 each |

One corpus pattern holds a byte that `nice` refuses, so it was compared by hand: same in all four arms. A first random run without the length limit was stopped (too slow) and is not counted.

Sabotage rows planted by hand; the unplanted build passes both checks:

| row | check | result |
|---|---|---|
| S262 | tests/base/k18_deep_nesting.rxt | 24 of 24 cases fail |
| S3815 | same | 3 of 24 fail |
| S3826 | same | 3 of 24 fail |
| S4931 | same | 24 of 24 fail |
| S4930 | tests/resource | `nest` 25 red: 4,317,566 cells read for 519,301 states walked (595,317 unplanted) |

## STATE AT HANDOFF
Built, committed, local gate complete. Last ruling applied: none (rulings file empty).

OWED: loopctx2-mech (the five sabotage rows; it cannot start between 19:00 and 01:00, so it ends before 20:00). It was queued with `boxqueue add`, because `batch` has no time hold. It runs in this worktree: do not edit or remove the worktree before it ends.
OWED: the cloud test and recidentity runs, branches cloud/main/test/loopctx2 and cloud/main/recidentity/loopctx2, on this branch's last commit.

Lane loopctx's nine queued jobs test the older commit fe1efc762; they were left alone. `summary_lint --drift` names two summaries (checkers_lookaround, search_kit) this lane did not move. Scripts, plants and logs: /var/tmp/pcrec-pcrec/scratch/loopctx2/.
