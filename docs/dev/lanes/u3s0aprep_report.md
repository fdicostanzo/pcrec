# u3s0aprep report: input bundle for [CHECKERS] U3 step 0(a)

Base d9b356fc1, today's default build (`make -j16` under `scripts/boxlock run`
in the lane worktree). Nothing was compiled under `pcrec-harness` or a lever;
no `src/` text, no emit_sweep DIFF output, nothing from u3flip was read.

## Inputs built

All under `docs/dev/lanes/u3s0a_inputs/` (README.md names each file, columns and command):

1. `tuples.tsv`: 49,816 rows = the 6,227 distinct corpus patterns emit_sweep.py enumerates x bases byte/utf8 x flag sets default / `--engine=dfa` / `-fprefilter` / `-fno-ctx-node`; today's `rx_engine`, `rx_engine_sel`, refusal text. Default arm: byte 2920 dfa / 2728 vm / 579 refused; utf8 2931 / 2789 / 507.
2. `census.tsv`: 6,508 rows (census.py re-run; 6,230 corpus + 278 bench), classify.py's `group` and `class` columns. The "capture-FREE, lookaround only" class: 705 (694 corpus + 11 bench; 394 at 61dffa16a).
3. `axes.tsv`: 8,109 block rows (island file under `-fno-ctx-node`, every corpus block under `--engine=dfa`), base and axis outcome. Floors today as numbers: `REFUSAL_FLOOR["-fno-ctx-node"]` 40, `REFUSAL_FLOOR["--engine=dfa"]` 8000. Observed by running the script itself: island file `-fno-ctx-node` refused_doc=63; `--engine=dfa` whole corpus: `refused=41507 refused_doc=41507 refused_undoc=0 agree=69410 keys=110917` (`AXES="--engine=dfa" SKIP_ORACLE=1 bash tests/axes/run_axes.sh`, 333 s axis wall). The script's own `--engine=dfa` floor (8000) is far below it.
4. `witnesses.tsv`: 7,783 rows for the ten sabotage rows, from their `SAB_HARNESS_TARGET`s, today's default `rx_engine`.
5. `island.tsv`: 3 rows, the R10 island legs at the default: `(?<=ab)\bc` `-e utf8 --ucp` refused ("... needs the character-stepped DFA, and (?<=...) at pattern offset 0 needs the VM engine, which cannot read that word set yet; ..."), the control `a\bc` dfa / `char-step`.

## Commands

- build: `scripts/boxlock run --label u3s0aprep-build -- make -C <worktree> -j16`
- tuples: `watchdog ... boxlock run -- python3 -I gen/tuples.py tuples.tsv` (12 threads, 2 GB RLIMIT_AS per compile; a first attempt without the limit was killed by the 8 GB watchdog on peak RSS and rerun with the limit; 0 timeouts)
- census: `PCREC=build/pcrec TESTS=tests BENCH=/home/pcrec/projects/pcrec-bench/bench python3 -I docs/design/dfa_engine/dfa_captures/census.py > census_raw.tsv`, then `python3 -I gen/cls.py census_raw.tsv census.tsv`; cross-checked with `classify.py census_raw.tsv`
- axes/witnesses/island: `python3 -I gen/coll2.py OUTDIR`
- floors: `AXES="-fno-ctx-node" SKIP_ORACLE=1 bash tests/axes/run_axes.sh tests/utf8/island_illformed.rxt`; `AXES="--engine=dfa" SKIP_ORACLE=1 bash tests/axes/run_axes.sh` (both `PCREC=build/pcrec`, under boxlock); logs in `$PCREC_TMPDIR/scratch/u3s0aprep/`.

## What is NOT in the bundle

- Any `src/` text or comment, any `--harness=` or lever compile, any emit_sweep diff, anything from u3flip. The island legs' lever word (`-fno-long-lookaround-dfa`) is dropped, not run.
- PREMISE NOTES (continued as the brief says): (1) the ten sabotage rows have no `SAB_REACH` field, so "default REACH witnesses" is the pattern blocks of each row's `SAB_HARNESS_TARGET` (S123/S124/S125/S129/S130 target the whole `tests/lookaround` dir, 1,537 blocks); the `laexpand` arm's 8,260 generated cells and `run_lookaround_diff.sh`'s inline patterns are not enumerated. (2) emit_sweep has no committed tuple list: the tuples are derived by its own enumeration (distinct corpus patterns); its `--patterns-file` witnesses and composition stream (`--source`) are not included, and the sweep's c-vm / emit-ir streams (VM forced) are not separate columns since they cannot move at the flip. (3) the axes floors count harness cases, not blocks, so axes.tsv carries block rows and the two floor numbers come from the script's own runs.
- No class, prediction or mover list.

## STATE AT HANDOFF

Rulings file empty at every read; no R-n applied. Bundle committed on lane/u3s0aprep. All compiles finished before 19:45 (done by about 14:30).

Rulings read before this commit: file empty, no R-n applied.
OWED: none
