# docs/design/backtracking_vm/mrl_impl/probes/ — the [M4.6d] MRL build lane's probes

Three files, all described in the parent directory's CLAUDE.md:

- `mrl.py` — steps, a three-way differential against python, and emitted size.
- `throughput.sh` — the forward-path cost, three arms (pruned / placebo /
  denied), pinned when taskset permits and saying which when it does not.
- `dfadiff.py` — the LANDING PANEL's instrument, adopted rather than written
  here: pcrec's own DFA engine as an independent, MRL-free oracle. Read the
  parent's entry for why an attacker's instrument is kept alongside the
  author's.

Both drive the SHIPPED compiler (`build/pcrec`) rather than patching emitted
C, which is the difference between this lane and the design lane it inherits
from — with one deliberate exception: `throughput.sh` DOES edit the emitted C,
to build its placebo, and that edit neutralises the bound rather than adding
one.

Not built or run by pcrec's `make`. The checks that must keep passing are in
`../../../../../tests/mrl/`.

Maintenance: update this file when probes are added or removed.
