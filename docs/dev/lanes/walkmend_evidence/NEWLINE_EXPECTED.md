# The newline row: what I expect, written before any cycle of `nl.py`

Population: `nl.py`, 56 patterns; the newline's share of the bytes that stay, by the default rates, runs from 0.010 to 0.366.
Arms: unit C twice, the row everywhere in two spellings (`lo` a second loop, `st` one step behind it, twice).

- **What decides is not the share but how often a newline comes back while the walk stays once** (returns a visit, `cnt` in `pop.json`).
  Each return costs unit C about one wrong guess, 17 cycles; the row costs a fixed 5 to 10 cycles each time the loop is entered and left.
- So with no way on (one visit a call): level at about half a return a call, which the made texts reach at a share of 0.01 to 0.015; a gain in M and L from 0.03 on, rising to 100 cycles and more at 0.15.
- On PM, PF and E (no return) the row costs up to 5 cycles whatever the share.
- With a way on that is taken often (`[a-z]`, ` ` behind `[0-9]`, `\w+\b\W*`) it loses, whatever the share: 2 to 10 cycles a visit.
  So "at most one way on" is not the rule; the rule needs the newline's weight against the weight of the way on.
- `lo` and `st` within 10 cycles of each other.
- The rule I expect to write: weight of the returning bytes >= weight of the way on (returns a visit of about one or more), and a floor for the share where there is no way on. Where the two disagree with the cells, the narrower one.

## Round 2, written after round 1 was read and before round 2 ran

Round 1: with no way on the row gains at every share from 0.010 up (M, L), so the share is not the limit. With a way on it turns round between 0.080 and 0.133 of (newline's weight) / (weight of the way on).
Round 2 asks that ratio from 0.07 to 0.3, and with two to four ways on. I expect the same turn, between 0.10 and 0.13, whatever the class that stays and however many ways share the weight.
