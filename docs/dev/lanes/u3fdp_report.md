# u3fdp report: fd-pres-g1 reach floor drop on the lookaround default flip

## Cause
The `[RUNAXES] --memfn= arm reach` floor for kit row `fd-pres-g1` (c-default, default and simd layers) counts
corpus patterns whose artifact differs when the row is denied (`--memfn=no-fd-pres-g1`), i.e. patterns that reach
the row. On the flip tree (df2569778) it reads 859 byte / 762 utf8 against pinned 949 / 878. The lookaround
checker-product default flip moves lookaround patterns from the VM engine (hybrid prefilter, where fd-pres-g1 acts) to
the DFA engine, where the row does not decide the pre-check, so they stop reaching it.

## Movers
Same 6227-pattern corpus, same arm, two builds (scratch `$PCREC_TMPDIR/scratch/u3fdp/`, movers.byte / movers.utf8):

| build | byte corpus differ | utf8 corpus differ |
|---|---|---|
| main 2d11417f3 (pre-flip) | 1134 | 1035 |
| flip tree (u3fdp, df2569778) | 859 | 762 |

Movers (reach on main, none on the flip): 278 byte / 275 utf8 (counts include witness-only patterns); 3 / 2 patterns
gained reach. Classes: 198 lookbehind, 50 lookahead-only, the other 12 are `(?*...)` / `(*plb:...)` lookaround
spellings; no mover is a non-lookaround pattern. Every mover has engine `"vm"` + `RX_VM_PREFILTER "hybrid"` under
`-fno-long-lookaround-dfa` and `"dfa"` on the flip. That deny restores the reach (the fd-pres-g1 deny differs again)
for 278/278 byte and 275/275 utf8 movers. What replaced the row: every mover carries a required byte/run on the flip
(RX_REQ_RUN or RX_REQ_BYTE set); RX_REQ_WHY is `"dominated"` for 147 (as on the old route) and `"emitted"` for 131
(the pre-check itself emitted), with DFA scan forms unanchored 131 / cover 86 / empty 61 (byte). Samples:
`a{2}(?<=aa)b` (vm hybrid -> dfa, req run `616162@2` kept), `(?<=(?:ab){2})x` (dominated -> emitted req check, DFA),
`(?<![a-z]{2})cat` (same), `(?<=abc)(?<!c)d`, `y(?<*)z`.

## Verdict
(a) EXPECTED. No mover is class (b): every one is restored by the deny, none lost its required-byte pre-check, and
the engine is the DFA (no hybrid prefilter to need a presence pick). Speed was not timed (triage only); the evidence is
structural (pre-check kept, DFA scan in place of the VM hybrid). Floors re-pinned at the measure per the file's re-pin
rule: byte c-default 949 -> 859, utf8 c-default 878 -> 762 (default and simd layers share the entry).
Deny-restores count: 278/278 byte, 275/275 utf8.

## Fixes
tests/axes/memfn_arm.py: the two floors plus a RE-PINNED comment. No src/cli/lib/memfn change.

## Defect class
None (not a defect). Siblings: other kit rows whose floors count VM-routed lookaround patterns could drop on the same
flip; the cloud run showed only this row red.

## Checks run
- Premise: flip build, `memfn_arm.py --measure` fd-pres-g1 byte default: corpus=859 (reproduces the cloud shard), utf8 762.
- Main build (`/home/pcrec/projects/pcrec/build/pcrec`, read-only): 1134 / 1035.
- Scratch restore script: each mover compiled with and without `--memfn=no-fd-pres-g1` under `-fno-long-lookaround-dfa`: 278/278, 275/275 differ.
- After the re-pin: `python3 -I tests/axes/memfn_arm.py --pcrec worktrees/u3fdp/build/pcrec --root worktrees/u3fdp --subset`
  with the default and simd cells of fd-pres-g1: `memfn arm: OK`, 50 passed, 0 failed.

## Owed runs
none (the manager reruns the cloud axes).

## STATE AT HANDOFF
Done; branch lane/u3fdp committed. Last R-n applied: none (rulings file empty).
OWED: none
