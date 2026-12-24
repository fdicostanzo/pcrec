# Lane capdesign: the design of U4, captures reported by the DFA

## Summary

`docs/design/dfa_engine/fixcap_design.md` is rewritten (1,081 -> about 500 lines): the owner's page first, then today's
sites, the recount, the losses, the admission rule, the timing rule, group 0, predicate labels, four units. No product
code. Numbers come from a scratch trial (`capdesign_evidence/trial.patch`), not a build.

- RECOUNT: 6,740 patterns; 877 on the VM only for captures (was 820), 503 with every group at a fixed place (was 456),
  458 admitted after section 5's rule. 921 have another VM reason too (was 914); 76 + 34 of them change WHY text.
- GAIN: size -58 %, search -49 %, dense find-all -48 %, no-match scan -28 % (geometric means, instructions).
- LOSS: match-here +18 % on the mean, 304 of 458 worse, up to x4 per byte on long runs. Group-free patterns pay the same
  today: all 503 trial programs equal their `--no-captures` twin plus the group lines. A hand-made direct test on
  fixed-width patterns brings `foo(bar)` from 165 to 70 (VM 74); proposed as its own later row.
- NEW since the old design: patterns REFUSED today would compile (`&`, or a UCP boundary, beside a fixed group).
- For the predicate shapes counted earlier (52), this stage alone resolves none; it is groundwork for tag edges.

## Decisions

For the manager to confirm; each is reasoned in the design.

1. U4 is four landings: U4a groundwork, U4b the composition listing, U4c the programs refused today, U4d the move. Only
   U4d is gated by the timing.
2. Admission: resolved, AND not nullable (32 stay), AND match-here is one bounded attempt (14 stay, one is both; K238).
   The last two do not apply where there is no VM or under `--engine=dfa`.
3. The old plan declined match-split parts with fixed groups. Dropped: 4 split patterns, 34 cells, answer right.
4. No size threshold: two utf8 patterns grow by 80 to 90 KB; they are D227's class and its rule should take them.
5. No abi step expected for any unit (D207), with the fallback named (U4c, if per-group lines count as scaffolding).
6. The match-here line of 1.35 in the timing rule is my choice, stated before data; there is no measurement behind it.
7. If the owner accepts the match-here loss, D195's condition for a public deny flag is met: main rules on it.
8. Group 0: recommendation "like `\K`" for the leading part. The owner should see that `"(?<0>[^"]*)"` then reports the
   gap between two strings, a consequence of the already ruled resume point (D193 add. 5).

NOTICED, not acted on: the window search costs x1.4 to x2.3 the instructions of the DFA walk on six fixed-width patterns
of wide classes, for group-free patterns too. A search-choice question; no row filed.

## Checks run

- Fact against libpcre2 10.46: 503 patterns, 1,461,904 texts, 1,600,059 matches, 0 mismatches; 16 matched on no text.
- Trial against today: 503 patterns, 7,333 rows (503 of them sizes), every match and slot equal.
- `&`: 7 patterns, 32,450 texts against a brute-force model, 0 differences. UCP boundary: 2 patterns, ONE text each, span
  only: a smoke test; U4c owes the real comparison.
- Gate floor re-measured: 446 patterns, 236 compile and 210 refuse at std1 (unchanged).
- Group 0: ten pattern and text pairs, three PCRE2 spellings each (`group0.py`).
- NOT run: any timing; `make test` (no product change); a mech run. The model's manifest was
  not regenerated for the new population (U4d does it).
- Doc lints and `scripts/lanecheck`: see the commit; run on the final text.

## State at handoff

- Rulings file read before the commit: no entry yet.
- Branch lane/capdesign, no build go for U4. Next: the design review, then the owner's page (three questions:
  `captures-build-go`, `match-here-cost`, `group-zero-reach`).
- Not edited, main's: the [ENG-TDFA] plan row (its U4 text and "RE-SIZING"), the building-block rows, FRESH.md.
- Scratch in `/var/tmp/pcrec-pcrec/scratch/capdesign/` (trial tree, 172 MB in all) can go after the review.
