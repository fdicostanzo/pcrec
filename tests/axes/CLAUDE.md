# tests/axes — [CHK-2] piece 2: the answer-identity sweep

Sweeps the WHOLE `.rxt` corpus over every optimization-axis deny/force flag
(`docs/spec/tuning.md` §2, bits 4-31 of `pcrec_options.flags`) plus the
coarse `--engine=vm`/`--engine=dfa` axis (§2.11), comparing per-case ANSWERS
(match/nomatch/span/captures/give-up code) against the default build's —
never pass/fail COUNTS, which can agree while the underlying cases that
passed disagree. See `run_axes.sh`'s own header for the full design
rationale, the derived-registry mechanism, and the detect demonstration's
recorded transcript.

## Files

- **engine_vm_named.sh** — (K289) the refusals and give-ups run_axes.sh documents for `--engine=vm`, for tests/harness/run.sh's VM re-run.
- **run_axes.sh** — the orchestrator (`make test-axes`).
- **run_arm_floors.sh** — `emit_sweep.py --arms start` over the corpus, one binary: the per-arm DIFFER floors (last step of `make test-axes` and cloud axes shard 1).
- **utfcheck_arm.py** — [UTF-VALID] `-futf-check`'s OWN ARM (`docs/spec/tuning.md` §2.36). Places every §1.5 case-line kind (m n ms ns mc mg gu, `under`-wrapped, `@file:` subjects, `pattern-esc`) by the format's own quoting; an unplaceable line is a LOUD `UNPLACEABLE file:line` failure, never assumed inert.
- **memfn_arm.py** — [RUNAXES] the `--memfn=` ARM's reach (below, "The `--memfn=` arm").
- **dump_diff.awk** — the comparator: two `RXTDUMP` files keyed by `<.rxt file>:<line>` (unique — one case per source line), classifying every case CCFAIL (generated C failed to compile, a named red) / AGREE / REFUSED / ...
- **startset_arm.py** — the product arm's mover count (above).
- **xaxis_manifest.tsv** — [FLAG-DEMOTE] hand-written arm manifest: the internal axes (20 demoted, 2 added as levers), their `x<n>` index, batch and landed state (`docs/design/flag_demote_map.md` 6.2 / rev 2.1 G9).

## The classification rule (manager's ruling, 2026-08-26, from the first
full-corpus sweep's own findings)

The first full-corpus `make test-axes` run FAILED four axes with **zero
genuine answer disagreement** — every failure was the comparator having
only two buckets (AGREE / everything-else) where the axis family's own
documented behaviour needs several. `dump_diff.awk` now classifies each
BASE key in this order:

(Rest of this section: see the history file.)

## Conventions

`RXTDUMP` (documented in `tests/harness/run.sh`'s own header) is the ONE
env-var hook this row added to the harness rather than a new `.rxt`
directive — the same "general knob, not a one-off" shape `RXTFLAGS` took
(`tests/harness/CLAUDE.md`'s own [DD-14 wave G] entry). Empty by default,
so a plain `tests/harness/run.sh` run is byte-for-byte unchanged.

`make test-axes` is an OPT-IN battery stage (like `make strict`/`make
ubsan`), NOT part of `make test` — ~13 full corpus passes at roughly the
runtime of one `test-corpus` pass each. `docs/testing.md`'s "Answer-identity
sweep" section has the measured runtime and how to read a failure.
`HARNESS_BATCH=N` (forwarded, see above) batches that per-pass corpus
compile too.

Maintenance: update this file when files are added/removed or their roles
change.

(Rest of this section: see the history file.)

- Also (one-line entries for these are in the history file): `run_ksweep.sh`, `start_landing_movers.tsv`.
- `giveup1_k262.tsv`: GIVEUP1_ALLOWANCE's GROUP K, the exact cases of `k262_needed_proof.rxt` that give up when a flag or internal arm takes the needed byte or run away.
- `giveup1_key_check.sh`: light check (runs first in `make test-axes`) that GIVEUP1_ALLOWANCE's text-keyed entries (`file@pattern :: case`, or file-free `@pattern :: case` for GROUP I) resolve, survive a comment edit above them, and name only their exact case.

History (long narrative moved verbatim, not auto-injected): `docs/dev/history/claude_md/tests__axes.md`.
