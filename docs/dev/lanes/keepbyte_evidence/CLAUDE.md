# keepbyte_evidence/ — evidence of lane keepbyte (KEEP, R-58)

Frozen: nothing builds or runs these. Report: `../keepbyte_report.md`.

- `keep_timing.py` — KEEP's timing run, READY AND NOT QUEUED (the protocol and the verdict table are the design's; `--dry-run` times nothing). It needs a cleared timing window.
- `counted.tsv` — the counted ratio of every timed cell, fixed before any timing (`--count`).
- `movers_byte.txt` — the 29 byte-mode corpus movers, the timing's population.
- `movers_utf8.txt` — the 51 corpus movers under `-e utf8`, sorted (lane keepbyte3's sweep; the same names as lane keepbyte2's).
- `results.txt` — the recount, the comparison with `keep_row.diff`'s build, price, growth and answers, as printed.
- `kb.py` (the lab module: arms, cache, instruction and load counts), `mvk.py` (movers), `cmpk.py` (the built row against `keep_row.diff`, and the switch against main), `k5k.py` (price, dense texts, growth, answers, named cells).
