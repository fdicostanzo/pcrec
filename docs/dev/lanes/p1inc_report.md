# p1inc report ([MF-INC-LEVEL], NEON V's P1)

## Change
One commit (c23699ebf), `src/gen/memfn_targets.c` only: deleted `if (!cx->job->region_placed) return "";` in
`pcrec_memfn_target_headers`, restated that function's comment's last sentence as NEON V design §3.8 gives it,
and added "(or where a region would open)" to the mark's comment. Site census re-run on today's tree
(`git grep -n 'region_placed\|has_region' src/gen/`): :230 (the stand-in, removed), `pcrec_memfn_target_has_region`,
`pcrec_emit_include_line` (:274), `pcrec_emit_target_open` (:286/:288) are exactly as §3.8 says; no difference.
`make` and `make strict` clean in the worktree. No abi event, no spec hunk (no byte move expected, see Owed runs).
Rulings file p1inc_rulings.md was empty at delivery.

## Identity gate
OWED. Queued as `200-p1inc-identity` (script `/var/tmp/pcrec-pcrec/scratch/p1inc/200-p1inc-identity`): for each
of `-fmemfn-simd=x86-64`, `x86-64-v3`, `generic`, `armv8-a` and `-fno-memfn-simd`, `scripts/emit_sweep.py`
(`--ref-bin` built from main 787c42f2c, `--bin` the lane build, `--extra=TARGET --no-differ-floor`), which
covers all six streams under `--features all` at both engines, including the composition stream (`--source`
over every .rxt, the compound files). Per-target logs `sweep_<target>.log` in the scratch dir; the job prints
`target T rc=N` lines and ends `p1inc identity COMPLETE bad=0|1`. Gap to note: I did not construct a
separate "compound admitted set" population beyond the composition stream; a part-libc mover (second
`<string.h>`) at a compound part would surface as a DIFFER in that stream and is to be REPORTED, not absorbed.
Expected: 0 movers (design's per-bit argument).

## Reach witness
Prototype in `git archive` copies under the scratch dir (never committed): `proto_with` (HEAD, with P1) and
`proto_without` (HEAD~1). Both patched identically: `includes_c.def` W16 line spelled `#include <arm_neon.h>`
and `pcrec_memfn_art_includes` ORs `MF_INC_LEVEL_W16` in when the target is `armv8-a` (stands in for a level row;
a real row needs N2's block writer). Command: `proto_X/build/pcrec -p rx --emit-main -fmemfn-simd=armv8-a
-o out_X.c --pattern 'a(b|c)+d'`. With P1: `#include <arm_neon.h>` appears once (out_with.c:30), after the
`__aarch64__` guard (:18) and before the first function (:145). Without P1: `grep -c arm_neon` = 0. Caveat: the
prototype fakes the level bit rather than a real armv8-a level row; it proves the header writer's reach, not a
level's admission.

## Owed runs
- `200-p1inc-identity` (boxqueue, see above): read the `sweep_*.log` files and the job's final line; completion
  line `p1inc identity COMPLETE bad=0`. Any DIFFER or rc!=0 means STOP and report to main.
