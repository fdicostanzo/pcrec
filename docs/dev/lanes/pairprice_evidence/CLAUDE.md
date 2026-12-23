# pairprice_evidence/ — evidence of lane pairprice (PAIR, R-60)

Frozen: nothing builds or runs these but the timing job. Report: `../pairprice_report.md`.

- `pair_timing_job.sh` — the box-queue job of the timing run, READY AND NOT QUEUED (needs a cleared window).
- `pair_timing.py` — the run: protocol, cells and verdict table are the design's; `--drill`, `--count`, `--dry-run` time nothing. It writes `timing_raw.tsv` here.
- `counted.tsv` — class and counted ratio of every timed cell, fixed before any timing. The population's words are named by language and number (their text is not committed).
- `u8flat.txt` — rate table (b), counts only; the script hands it to pcrec as analysis `u8flat`.
- `movers_*.txt` — the corpus patterns PAIR moves: `byte` (13), `ub` (utf8 with table (b), 13), `vm` (forced VM, byte), `ubvm`, and the forced VM with its prefilter, `fpf` and `ubfpf`. The `-fmemfn-simd` lists equal `byte` and `ub`.
