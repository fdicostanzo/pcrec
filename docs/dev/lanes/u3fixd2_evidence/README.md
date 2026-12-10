# u3fixd2 evidence (lane u3fixd2, 2026-12-09; design only, no compiler change)

Binary: lane/k182fix's own build (`worktrees/k182fix/build/pcrec-harness`, src at 4a3d0c632, the K182
fix; checked to carry it: `(?<!b)XYZ(?:bXYZ)*c` emits `if (cand != scan_position)`), read-only.
The three lever artifacts this lane uses (`(?<=zq)(?<!bzq)X(?:bzqX)*c`,
`(?<=YZQW)(?<!bYZQW)(?:bYZQW)*[^b]`, `(?<=abc)(?<!xabc)y*`) are byte-identical between that build
and main b8ef92974's (only the `#include` name differs): K182 does not touch a primed machine.
Scratch: `$PCREC_TMPDIR/scratch/u3fixd2/`.

- `scripts/primed_cond.sh BIN OUTDIR` -> `primed_cond.txt`: the drill for "does K182's conditional rule
  (reseed only where the skip MOVED) suffice on a PRIMED machine without `s0-fresh`?". It reuses lane
  u3fixd's F-3 tools (`../u3fixd_evidence/scripts/`): `patch_reentry.py`'s re-entry reseeds only
  where `u3h + B > scan_position`, i.e. exactly K182's rule, with no fact guard. Rows: F-3's w1/w5
  (fact FAILS) and f6 (HOLDS), plus c1/c2, the primed twins of r199's `CTX L(?:S L)* T` family
  (a two-byte negative look-behind). 20,000 token-fuzz subjects each, python3 `re` the oracle, the
  patched path's move count as its REACH. Result: every fact-FAILS row goes wrong under the
  move-only reseed (58 / 1,235 / 254 / 254 wrong; 10,168-15,532 moves); the fact-HOLDS control reads
  0 wrong over 5,235 moves. c1's witness traced: one move, q = 4 -> L = 5 (`XYZb|cXYZd`).
