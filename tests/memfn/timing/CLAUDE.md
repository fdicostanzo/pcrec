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

The cause job for U2's x86 losses (lane u2cause; rule `docs/dev/lanes/u2cause_rule.md`, D233):
- u2cause_job.sh — the box-queue job `300-kit-u2cause` (header: wall, build steps, output); `--dry-run`, `--ready`.
- u2cause_pop.py / u2cause_pop.tsv / u2cause_cells.tsv — writes / are its population and its classed cells, from the U2 run's evidence.
- u2cause_variant.py — the NG text: the entry guard, a test-side rewrite of NEW's artifact; `--selftest`.
- u2cause_build.py — every arm's object, its x86 objdump (dis/) and the census (nops-only check of the aligned arms).
- u2cause_run.sh — the timing loop over the arms (u2time_run.sh's figure, u2time_drv.c).
- u2cause_ana.py — the rule's tests, the VERDICT line; `--selftest`.
