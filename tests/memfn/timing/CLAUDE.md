# tests/memfn/timing — the R-64 U2 wrapper's timing (lane u2time)

Opt-in, never run by `make`: the census and timing job for `docs/dev/lanes/u2time_rule.md` (walk_vector.md §7.1), queued by main.

- u2time_job.sh — the box-queue job `300-kit-u2time` (header: wall, build steps, output); `--dry-run`, `--ready`.
- u2time_rule.md lives in docs/dev/lanes/ (the rule; the job's dry run refuses it until FROZEN).
- u2time_pop.py / u2time_pop.tsv — writes / is the committed population (corpus movers, utf8 movers, named, new).
- u2time_lib.py — the shared readers: the walk in OLD's text, band, population and pcrec-bench rows.
- u2time_bundle.py — OLD/NEW C for every row, loopmend's texts.
- u2time_census.py — the TIMED objects, OLD vs NEW objdump, the vectorized column, sizes.
- u2time_run.sh / u2time_drv.c — the timing loop and loopmend's driver (one change: the capture array).
- u2time_ana.py — the rule's marks, the VERDICT line and slower.tsv; `--selftest`.
