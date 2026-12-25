# pairprice_evidence/ — evidence of lane pairprice (PAIR, R-60)

Frozen: nothing builds or runs these but the timing job. Report: `../pairprice_report.md`.

- `pair_timing_job.sh` — the box-queue job of the timing run, READY AND NOT QUEUED (needs a cleared window).
- `pair_timing.py` — the run: protocol, cells and verdict table are the design's; `--drill`, `--count`, `--dry-run` time nothing. It writes one `timing_raw_<UTC time>.tsv` a run here (commit, compiler, load, both readings, verdict).
- `counted.tsv` — class, counted ratio and a hash of the two C texts of every timed cell, fixed before any timing; retaken by lane pairfix. The population's words are named by language and number (their text is not committed).
- `u8flat.txt` — rate table (b), counts only; the script hands it to pcrec as analysis `u8flat`.
- `movers_*.txt` — the corpus patterns PAIR moves, its own three test patterns aside, retaken by lane pairfix: `byte` (12), `ub` (utf8 with table (b), 12), `vm` (forced VM, byte), `ubvm`, and the forced VM with its prefilter, `fpf` and `ubfpf`. The `-fmemfn-simd` lists equal `byte` and `ub`.
