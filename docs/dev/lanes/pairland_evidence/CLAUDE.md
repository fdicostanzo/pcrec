# pairland_evidence/ — evidence of lane pairland (PAIR's two repairs, D221 addendum 3)

Frozen, but for the timing job. Report: `../pairland_report.md`. The scripts name the lane's scratch directory for their binaries.

- `again.py`, `again_job.sh` — the repeated timing, READY AND NOT QUEUED (needs a cleared window): protocol, cells and the verdict rule, fixed before any run. `--drill`, `--count`, `--dry-run` time nothing; a run writes `again_raw_<UTC time>.tsv` here.
- `again_counted.tsv` — counted ratio and code hashes of its 351 cells; `order_byte.txt` — the byte patterns only the test order moves.
- `realprice.py`, `.txt`, `.tsv` — pairwhy's table by the real compiler: the choice of every timed cell under each price and rate source, and its cycles on the counters.
- `census.py` — which corpus patterns' C differs between two compilers or switches.
- `cnt.py`, `movers.py`, `movers_summary.txt`, `movers_counted.tsv` — every corpus mover against main and against the PAIR branch, counted on seven texts.
- `reread.py`, `order_reread.txt` — the test order's apparent losses read three times with a null, and crafted texts.
