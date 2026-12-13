# tests/lookaround/d27_restart — scan-restart D27 blinded corpus

Goal-written tests for the search restart / start-offset axis of lookaround patterns (lookbehind
seeing text before the start offset, find-all resumption), by a D27-blinded author (lane restartd27,
sonnet). 305 cases over 76 blocks (68 distinct patterns), expectations from python3 `re` (`re.search(s, pos)`; find-all per
`match_api.md` §3.1). Wired by lane restartland. Expectations are the author's: do not edit; a case
believed wrong is reported.

## Files

- `combined.rxt`, `empty.rxt`, `long.rxt`, `lookahead.rxt`, `lookbehind.rxt`, `mid.rxt` — the corpus
  (`ms`/`ns`/`mc` cells). Default arm: rides `make test-corpus` like every `.rxt` under `tests/`.
- `reach_r219.rxt` (+ `reach_r219.gen.py`, tests/lib/p2gen.py spec) — 27 cases, code-aware, NOT part of the blind
  corpus: derived from review r219's REACH findings (primed NEXT handoff reseed incl. K=-1, negative-lookbehind
  cases a stale-s0 landing gets wrong, 13 start-offset cases a past-forgetting matcher gets wrong); libpcre2 + python `re`.
- `run_lever.sh` — the deny arm (the lever arm until U3 step 4c), in `make test-lookaround`: the same files with `build/pcrec-harness`
  under `-fno-long-lookaround-dfa` (the pre-flip program's answer net, review r232 F1). It PINS the case count (332) and a reach floor
  (15 distinct blocks whose DEFAULT artifact carries the primed NEXT-row reseed; drills in the r219 report). Not `--engine=dfa`: forced DFA declines
  10 of the 76 blocks, a refusal not an answer.
- `tools/sweep.py` — the author's generator + exhaustive/random sweep (`gen` writes to scratch, never
  over the corpus; `run default|deny [pcrec flags]` sweeps every subject over {a,b,c} to length 6 x
  every start offset + find-all vs python `re`; `RAND=n` random subjects, `CTRL=1` the oracle-blind
  control). `make test-restart-sweep` runs default + deny; OPT-IN, minutes, not in `make test`.
  `PCREC_BUILD_ROOT=<checkout>` points it at another checkout's `build/`; add `--engine=vm` as extra args.
- `AUTHOR_REPORT.md` — the author's results (0 failures default, lever, vm).

## Coverage statement (review r219)

- 12 cells (`(?<=a|bc)c`, `(?<!a|bc)c`, `(?<=ab|b)a`) have no python expression (verify_rxt skips them); they were
  verified against libpcre2 at review r219, no gate re-checks them.
- ZERO-reach restart sites, in every arm: NEXT run-pinned-bounded, first-memchr-bounded, primed run-pinned,
  first-class, pred-memchr; LOCATE rev-end/char-step; RECOVER pinned/landing; START0 SEEK (no `-e utf8` block);
  end-window clamp; reverse priming; the K=-2 primed reseed (`(?<=ab)(?=c)`, no subject to length 7 reaches it).
- `tools/sweep.py`'s CTRL blinds only the start offset: it cannot see a restart inside a scan from 0 (the
  reach file's stale-s0 cases cover that for the negative lookbehinds). `run` exits nonzero on any failure.
