# tests/size — the artifact-size metrics log + corpus-level tripwire

[ART-SIZE.1b] (docs/dev/plan.md): the zero-cost size ratchet riding
`test-corpus`'s existing compile pass. The wrapper and the check measure a
population that is the whole tree's rather than one of their own, discovered by
`tests/harness/run.sh` exactly as `test-corpus` always has.

## Files

- **run_size_log.sh** — drop-in replacement for `test-corpus`'s own `bash tests/harness/run.sh` recipe line (see the Makefile's `test-corpus:` target): threads `SIZELOG` ...
- **log_path.sh** — sourced by both: which log is written/read (scratch by default; `ARTSIZE_COMMIT=1` = the tracked file).
- **check_size_tripwire.sh** — THE ONE RED THIS ROW PRODUCES: the corpus-level max size and max gcc-CPU time seen in `docs/dev/artifact_size_log.tsv` (or `$ARTSIZE_LOG`), ...
- `docs/dev/artifact_size_log.tsv` — section "Format of `docs/dev/artifact_size_log.tsv`" (history file)

## Why `docs/dev/artifact_size_log.tsv` stays TRACKED (admin88, 2026-09-30)

Before 2026-11-25 the log showed dirty after every full `test-corpus` run
(`run_size_log.sh` rewrote it); the verdict then and now is KEEP IT TRACKED
(untracking it was considered and rejected). Evidence:

- **A check reads the committed copy.** `check_size_tripwire.sh` (and so
  `make test-size`, the standalone post-test step) reads it and FAILS with
  "size log not found" when it is absent; on a fresh clone the tracked file
  is what `make test-size` has before any corpus run, and it is the
  baseline `scripts/size_diff OLD NEW` and `docs/dev/optdial_size_sweep.md`-
  style comparisons diff against. (Inside one `make test` the corpus
  writes the scratch log first, so the tripwire reads the fresh copy there.)
- **The log IS the deliverable** (Frank's [ART-SIZE.1b] ruling: per-pattern
  movement is "a `git diff` a reviewer reads"). `git log` holds 44 commits
  on it, committed deliberately at gates ("size log re-archived at the
  <gate> (0 movers)"), which is the ratchet's whole history.

Working rule (wtclean, 2026-11-25): an ordinary run no longer touches the
tracked copy. `log_path.sh` sends the log to
`$PCREC_TMPDIR/scratch/size/<tree>/artifact_size_log.tsv`; only
`ARTSIZE_COMMIT=1` (or `ARTSIZE_LOG=<file>`) writes elsewhere. Re-archive
the tracked file only as a deliberate gate step from a CLEAN, FULL,
DEFAULT-axes run (never a `HARNESS_BATCH` run: batch-mode SIZELOG CPU/wall
are compile-only, `docs/dev/tt4m_time.md`), after reading `scripts/size_diff`
for movers.

## Conventions

Nothing here writes into `tests/` (the harness's own compile output stays
under its own `mktemp -d` workdir, as always) — the log lands under
`docs/dev/`, never here. `run_size_log.sh` and `check_size_tripwire.sh` are
both read-only against `build/pcrec`/`build/libpcrec.a`, same as every
other section.

Maintenance: update this file when files are added/removed or the log
format changes.

- **overflow_prefilter.rxt** (`overflow_prefilter.gen.py`) — K278: the answers of patterns that ship only without the prefilter a DFA overflow left, and three neighbours.
- **tune_return.rxt** (`tune_return.gen.py`) — K244: the answers of patterns only `--tune=min-size` fits.
- **size_term.rxt** — [ART-SIZE] STEP 2's ANSWER cells (added 2026-08-29).
  It is here because it belongs to the
  size row rather than to any construct's module. Everything structural about
  the size term — its stamps, its two caps, `cap-rescue` — lives in
  `tests/codegen/run_size_term.sh`; this file holds only what a MATCH would
  notice. Its first block is r40 finding R1's witness, the pattern that
  compiles at K=8 and refuses at K=6: a ladder that let a trial's refusal
  escape would break it, so a cell that merely matches is the regression test
  for the blocker. `engine vm` on that block is REQUIRED — on the default axis
  the pattern refuses earlier at NFA construction, and the cell would then
  pass for a reason unrelated to what it tests.

- **size_decline_dfa.rxt** — K177 (lane k177fix, 2026-12-06): the answer
  cells of the size-cap ladder's `decline-dfa-size` row: an auto DFA artifact
  over the total cap after its own rungs ships on the VM. libpcre2-verified;
  the stamps and refusals are `tests/codegen/run_fallback_table.sh`'s. A second
  block (k177fix2, r183 CON-3) pins the declined VM's give-up (`gu frames`) and
  its libpcre2 agreement where it answers (limits.md §8.4¶4a).

- **size_decline_nfa.rxt** — K179 (lane k179fix, 2026-12-06): the answer
  cells of the NFA-state-cap decline (`a{0,65535}b` over PCREC_MAX_NFA_STATES
  ships on the VM under auto). libpcre2-verified; the sequence, ENGINE_WHY and
  refusals are `tests/codegen/run_fallback_table.sh`'s (`seq-nfa*`).

- **tune_dial_fixtures.rxtin** — [OPT-DIAL] design section 6.2a's NEAR-CAP
  FIXTURE FAMILY (added 2026-09-17, lane dialimpl), the r53 precedent
  ("synthetic ladders are corpus members") applied to `--tune=N`'s own
  refusal-set acceptance (design section 6.2: "no dial position may select a
  switch value that moves the refusal set, in either direction"). Three
  blocks, F1/F2/F3 in the design's own naming, each with the exact measured
  byte counts at every `--tune` position in its own header comment so a
  reader (or `tests/codegen/run_tune_dial.sh`, being built concurrently by a
  sibling lane at the time this file was written) does not have to re-derive
  them:

(Rest of this section: see the history file.)

History (long narrative moved verbatim, not auto-injected): `docs/dev/history/claude_md/tests__size.md`.

- **small_counts.rxt**, **small_counts.gen.py** — K207 (lane unrollfit,
  2026-12-22): the answer cells of nested repeats of 2 to 7 that ship at a
  smaller unroll factor; generated from libpcre2 by `tests/lib/p2gen.py`.
