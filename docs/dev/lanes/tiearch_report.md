# tiearch: a choice depends on data, not on a method (2026-12-25, opus; revision 2 by lane tiearch2 after review r370)

Note: `docs/design/choice_ties_arch.md` revision 2. Owner's page: `tiearch_owner.md`. T = d44fb7398, `src/` unchanged since. No `src/` change, no build go.

## Summary
| r370 | what was done | where |
|---|---|---|
| F1 | three conditions, not one; the third is the writer's refusal; re-run | note §5, S13, S19 |
| F2 | the datum is what was widened (nothing, count, atomic group, lookaround), on 11 lines; line 10 is data; only half of cover's C4 may go; K262 is the example | §1, decision 6 |
| F3 | find-all growth on line 6, re-measured by counting | §4 |
| F4, F5 | three roads in their best form, one rule; read / edit / prove for four methods; where the named groups and the join are one thing | §2, §3 |
| F6 | U4d does not wait, T3 is a pass of its own after it, T2 and T3 share one visit | §7 |
| F7 | S19 (refusals), S20 (function pointers, two passes); "the 88 listed" | site map |
| F8 | by function: 483 lines in 163 functions, plus pointer compares; additions allowed with a reason | §6 |
| F9 | line 33 is class *fit* | §4, §5 |
| F10 | both readers printed (76 / 7 / 5 and 74 / 4 / 10; they differ on 12); ties.tsv lines 11, 24, 51 and `mkties.py` corrected | §3 |
| F11 | page rewritten; `untie-price` gone | owner's page |

- **What the score says:** 47 ties ask for what the method decides, 29 for what the pattern decides, 12 keep a reason. The roads differ on 11 conditions, so the score picks none.
- Leaning (c): masks, one table, one question for each datum; the join when a second finisher exists.
- New here: a callout with a scan in front works when its one condition is opened (2 patterns); the DFA's search rows in the VM's loop crash the compiler; line 12 (open in r370) is safe only where the start table's set is the needed byte.

## Decisions
None taken. For main: the question `tie-form`; four register rows proposed; a short re-check of F2, F4, F5 (ruled in r370).
`docs/dev/guide/critics.md` has the new standard for an "already allowed" claim, as ruled.

## Checks run
- `open.py` on a borrowed compiler with `open.diff`: every compared artifact 2,474 to 4,546 checks, no difference from today's or libpcre2; output in `open.out`, run twice with the same verdicts. `grow.py`, `crash.sh`, `forms.py`, `sites.sh` run.
- By reading only: the 88 verdicts, the EDIT and PROVE columns, S19's refusals, the sizes of new code.
- No `make test-*` section, no timing of record. Doc lints and `scripts/lanecheck`: the lane's last message.

## State at handoff
Complete as briefed. Rulings file: no entry at the last read. No queued jobs; both borrowed copies returned. Not mine: findwhy's night timing, K262 (lane k262).
