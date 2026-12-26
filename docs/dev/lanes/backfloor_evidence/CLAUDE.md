# backfloor_evidence/: the reverse pass's floor (docs/spec/tuning.md §2.62), lane backfloor, 2026-12-25

Evidence of backfloor_report.md, never read by a check. The scripts that made the tables are the design's own (`orc.py`,
`price.py`, `psum.py`, lanes caretdesign2 and caretarch2), run on main f74e0e364's compiler against this lane's.

- `orc_byte.txt`, `orc_utf8.txt`: answers against libpcre2 from every start, on every pattern that moves (`orc.py --n 200`).
- `price_byte.tsv`, `price_utf8.tsv`: instructions, today against the floor, per moved pattern (`price.py`; first line: the columns).
- `loss.py`, `reload.py`, `losses.txt`: the patterns over 1.05, the same artifact with one thing changed, and how often the same cost is there today.
