# u2fwire — the checkers D27 cells as a `make test` section (2026-12-06, lane u2fwire, sonnet)

## Summary

`tests/checkers_d27/` is now the `make test` section `test-checkers-d27` (a `TEST_SECTIONS` member, not opt-in). Main was merged
into the branch first (clean). Premise held: after `make -j8`, `gen.py build -j 8` gave `cells 140299, not holding 0`. The section
passes in ~21 s wall at the default worker count, writes nothing into the source tree, skips loudly without libpcre2, and the plant
(one changed expectation) turns it red naming the cell. The branch `make test` is queued (see STATE AT HANDOFF).

## Changes

- `tests/checkers_d27/gen.py` (mechanical only; no expectation touched): `--out DIR` / `$U2F_OUT` for cells.tsv, findings.tsv,
  summary.txt (default unchanged: beside gen.py); `timeout=120` on the five `subprocess.run` calls in `p1_rows` that had none
  (lib.py's calls already carry timeouts; lib.py and cases.py unchanged).
- `tests/checkers_d27/run_checkers_d27.sh` (new): the section's wrapper. Sources `scripts/tmpdir.sh`, `tests/lib/timeout_bin.sh`,
  `tests/lib/procs_default.sh`; workers = `PROCS` else the box default; output to a `mktemp -d` under the temp root, removed on exit;
  whole run bounded by `$TIMEOUT_BIN` (3600 s, `CHECKERS_D27_WALL`); SKIP LOUDLY (stderr `SKIP:` lines, exit 0, "0 cells checked")
  when `libpcre2-8.so.0` cannot be loaded (the probe loads the same name lib.py dlopens); exit 1 printing the first 60 findings and the
  per-promise summary when any cell does not hold or the bound fires.
- `Makefile`: `test-checkers-d27` target (trailer touch like its neighbours) and the TEST_SECTIONS entry (before `test-ci-shards`).
- `tests/ci/cloud_test_shards.tsv`: row `test-checkers-d27 9 30 ESTIMATE` (shard 9 is the lightest regular shard, 514 s; shard 18 is the
  gates-only extras shard) and the header's unmeasured list. `measured_test.tsv` is generated from CI runs, so no row was invented;
  the weight is an ESTIMATE (21 s x 1.5) until a CI run records it. `make test-ci-shards` passes (8 checks, plants included).
- `.gitignore`: `tests/checkers_d27/cells.tsv` (it was never tracked; findings.tsv and summary.txt stay tracked).
- `tests/checkers_d27/CLAUDE.md` (new: purpose, files, run, D27 provenance and the re-cut-only rule), `tests/CLAUDE.md` (list line;
  two words trimmed from the subst line to stay under the 12 KB limit), `docs/testing.md` (new section `test-checkers-d27`; the file has
  no per-section runtime list to extend).
- `docs/dev/lanes/u2fwire_test_job` (the queued make-test job), this report, and the lanes history index line.

## Plant

Scratch copy under `$PCREC_TMPDIR/scratch/u2fwire/plant/` (cases.py, lib.py, gen.py and the wrapper, pointed at this worktree's build).
Edit: cases.py line 625, `add("P12", "a(?=bc)", lev="dfa", ...)` -> `lev="vm"`. Result: exit 1, `cells 140299, not holding 1`, and
the printed finding `P12  a(?=bc)  <engine>  -  lever  vm  dfa  dfa  N` (expected vm, observed dfa). The scratch copy is outside the
tree, so nothing to restore in it; the worktree's cases.py is untouched (`git diff` shows none).

## Runs

- Premise: `gen.py build -j 8`: 140,299 cells, not holding 0 (before the wrapper existed, via the new `--out`).
- `make test-checkers-d27` (niced, default workers = 16 on this box): real 20.8 s, 140,299 cells, not holding 0, `checkers-d27: OK`;
  `git status` afterwards shows no change in the source tree.
- `make test-ci-shards`, `test-claudemd-size`, `test-doc-lint`: green. `make cloud-check` shows four DROPPED-population reds (axes
  `--harness=product`, ubsan/asan `tests/lookaround/run_product_emit.sh`, mech S3781) that come from main's merge, unrelated to this lane.
- OWED: the branch's full `make test` (job below).

## STATE AT HANDOFF

Rulings file empty at start and before this report: no R-n applied. Commits on branch u2fd27 (named paths, no `-a`). Queued job key
`u2fwire-maketest` (700-u2fwire-maketest; expects `sections ran: 88/88`; perfrun log = the job's `.make` log). Read its verdict with
`scripts/verdict`/`scripts/boxqueue state u2fwire-maketest` (the make `*** [...test-` lines). Not waited on. Scratch under
`/var/tmp/pcrec-pcrec/scratch/u2fwire/` (plant copy, plant.log) and one stray log `/var/tmp/pcrec-pcrec/scratch/u2fwire_run1.log`.
