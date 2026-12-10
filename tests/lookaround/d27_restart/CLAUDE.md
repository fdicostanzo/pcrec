# tests/lookaround/d27_restart — scan-restart D27 blinded corpus

Goal-written tests for the search restart / start-offset axis of lookaround patterns (lookbehind
seeing text before the start offset, find-all resumption), by a D27-blinded author (lane restartd27,
sonnet). 305 cases over 76 patterns, expectations from python3 `re` (`re.search(s, pos)`; find-all per
`match_api.md` §3.1). Wired by lane restartland. Expectations are the author's: do not edit; a case
believed wrong is reported.

## Files

- `combined.rxt`, `empty.rxt`, `long.rxt`, `lookahead.rxt`, `lookbehind.rxt`, `mid.rxt` — the corpus
  (`ms`/`ns`/`mc` cells). Default arm: rides `make test-corpus` like every `.rxt` under `tests/`.
- `run_lever.sh` — the lever arm, in `make test-lookaround`: the same files with `build/pcrec-harness`
  and `RXTFLAGS=--harness=product` (default engine selection). Not `--engine=dfa`: forced DFA declines
  10 of the 76 patterns, a refusal not an answer.
- `tools/sweep.py` — the author's generator + exhaustive/random sweep (`gen` writes to scratch, never
  over the corpus; `run default|product [pcrec flags]` sweeps every subject over {a,b,c} to length 6 x
  every start offset + find-all vs python `re`; `RAND=n` random subjects, `CTRL=1` the oracle-blind
  control). `make test-restart-sweep` runs default + lever; OPT-IN, minutes, not in `make test`.
  `PCREC_BUILD_ROOT=<checkout>` points it at another checkout's `build/`; add `--engine=vm` as extra args.
- `tools/checkrxt.py` — case-by-case check of generated files (`RESTART_OUT=<dir>` to aim at a dir).
- `AUTHOR_REPORT.md` — the author's results (0 failures default, lever, vm).
