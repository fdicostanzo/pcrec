# docs/design/dfa_engine/min_fast/ — instruments and evidence for `docs/design/dfa_engine/min_fast.md`

Design-lane evidence ([DFA-MIN-FAST], lane minfast, 2026-12-01). Never built or run by pcrec's make.

## Files

- `mkprobe.sh` — builds both scratch compilers (`pcrec_probe`, `pcrec_vl`) from a built tree into a scratch dir.
- `vl_prototype_block.c` — the PROTOTYPE refinement (Valmari's two refinable partitions, keyed initial
  partition, no trimming) as spliced into a SCRATCH copy of `src/opt/minimize.c` before Moore's loop, with a
  `MINFAST_MOORE=1` escape to the old loop. Recipe in `min_fast.md` §"Prototype". Not the build's code.
- `reach.py` — runs an instrumented compiler (one `MINPROBE` stderr line per `pcrec_minimize_dfa` call) over
  emit_sweep's corpus enumeration and counts the calls, merges, tagged and END-column machines. `reach.log` its output.
- `protosweep.log` — `scripts/emit_sweep.py` base vs prototype (streams c-default, composition): 0 movers.
- `timings.tsv` — CPU per witness pattern, base vs prototype.
- `retime_r1.tsv` — rev 1 (lane minfast2): CPU of EVERY tests/resource compile under K7_CPU/SIZECAP_CPU, today's build vs the prototype, with its budget; command in its header.
- `wit_r1.tsv` — rev 1: witness CPU at 30000 (base, prototype, S-b plant) and the reach stamp; command in its header.

Maintenance: update this file when files are added or removed.
