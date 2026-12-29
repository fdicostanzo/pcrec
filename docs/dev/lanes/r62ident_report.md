# r62ident — R-62 `byte-table` in the identity sweep's memfn arm set

STATE: delivered

## Summary
`scripts/emit_sweep.py`: `"byte-table"` appended to `IDENT_MEMFN`; four `DIFFER_PINS` entries (byte/utf8 x c-default/c-vm) and the two c-vm cells in `ASSERT_ZERO`. `span-loop`, `span-vector`, `span-vector-q16` untouched (ruling ident-memfn-rows).

## Measurement
One-binary arm runs (`emit_sweep --ref-bin B --bin B --extra=--memfn=no-byte-table --extra-base='' | '-e utf8' --streams c-default,c-vm --no-differ-floor`, `PCREC_BOXLOCK=0 --jobs 4`) at lane/r62axfix 81b8a78e7, 6879 distinct patterns, run twice (once unpinned, once pinned with `--ident-arm memfn-byte-table`), identical counts:
- byte c-default 170 differ, 0 stamps; c-vm 0
- utf8 c-default 16 differ, 0 stamps; c-vm 0
Witness `\w` (found by compiling corpus patterns with and without the deny in both encodings; it differs in both). The count is distinct patterns under the arm's base, not the 293 self-pin movers of b619eaff5 (a different population: base-vs-tip).

## Checks
- Pinned arm run, byte and utf8: rc 0, floors 170/0 and 16/0 met, manifest `\w` differed, c-vm asserted zero held.
- `make -s CC=gcc-16 test-memfn-rows`: checks failed 0 (rc 0), includes run_class_population.sh.
- `make -s CC=gcc-16 strict`: clean, rc 0.
- emit_sweep has no self-test of its own.
- `--list-ident-arms` on this Mac build stops at the ident arm pin (30 public + 22 lever arms != IDENT_ARMS_PIN 49); the count is the build's axis set, not this change. So the byte-table arm's membership in that listing was NOT checked here; the Linux/cloud `recidentity` run owns it.

## Cloud runs
Launched as the last act: `recidentity` and `test` at the branch tip (names in the handback).

## STATE AT HANDOFF
OWED: none locally (cloud recidentity and test verdicts pending).
Rulings file empty at every checkpoint.
