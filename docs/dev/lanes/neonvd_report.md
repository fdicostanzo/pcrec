# neonvd report — the NEON V design note (R-48), design only

Lane neonvd (opus), 2026-12-10, on the Mac (Apple M1 Max, aarch64; gcc-16 = Homebrew GCC 16.2.0; plain `gcc` =
Apple clang 21), branch lane/neonvd, base 363235e87. Deliverable: docs/design/memfn/neon_v.md (PROPOSED rev 1).
Scratch: `/var/tmp/pcrec-claude/scratch/neonvd/` (`$S`; probes in `$S/probe`). No memfn/src, src, cli or lib edit.

## Summary

- **The form.** NEON V tests a 16-byte block with a 256-bit bitmap lookup. `vqtbl2q_u8` on `x >> 3` fetches the
  bitmap byte. `vqtbl1q_u8` on `x & 7` fetches the bit. `vtstq_u8` tests them, and `vminvq_u8(..) == 255` checks
  that every lane passed. The loop runs one block per trip and the last block is flush with the span end, the
  same shape as x86's `__w32`. B is 16 at every K, derived from the level's vw. The K >= 16 safety floor is
  unchanged. The tables are function-local `static const` arrays loaded with `vld1q_u8`, which is endian-safe.
  The kit text has no `#if` and no `#include`. `<arm_neon.h>` is a new `mf_includes` bit, and the armv8-a region
  is empty (NEON is the baseline). This is a different ALGORITHM from x86's nibble/`pshufb`/movemask test: a
  32-entry `tbl` covers the whole bitmap.
- **Table vs second renderer: the TABLE route.** N1 lands ARV-6 + ARV-11 first as their own no-mover unit. This
  note is their filed trigger, and window_split.md §9 gives the home: `levels_c.def` compiled into levels.c, with
  `kit_level_c` its only public name. N1 also adds a static V LEVEL TABLE with its searcher in window_vform.c.
  That table replaces the 6 hard-coded `LV_X86_W32` lines and is the admission fact B-s2 left to R-48. NEON V is
  then one row per table plus its algorithm writer.
- **Finding: the spelling table cannot make one renderer emit both levels.** The two algorithms differ, and their
  nearest "same" ops have different semantics: `pshufb` and `tbl` zero lanes on different index conditions, and
  x86 tests a failure mask where NEON tests a success mask. So each V level table row names an algorithm writer.
  The writer reads ARV-11 for the shared vocabulary.
- **IFACE-4: the wrap bounds stay level-free.** wfS's wrap is rendered at every layer, so per-level bounds in
  wfS would break the floor rule (D155 item 6). A level can only NARROW its block's k range, and that range lives
  in its V level table row. NEON starts with no narrowing, labelled CANDIDATE. Zero window.h lines are added.
- **abi:** N2 is a real abi event `<abi N+1>` under D207. MEMFN_FORMS gains a value, and a new file-scope include
  line is added. Both apply to arm64 SIMD-on artifacts only. N0, N1, N3 and N4 move no emitted byte.
- **Measurement:** card C6-N on the Mac uses C6's population plus k 17. It has five arms: V-N, V-body (the new
  deny), H64, H64.b (A/A), and the two off-layer arms. A Darwin clause replaces taskset and `/proc/stat`. The rule
  file `c6n_rule.md` is committed before data. Acceptance is 0 repeated LOSS against the best scalar arm per cell
  and at least 1 WIN. The official verdict is a pcrec-bench run on the Mac via main.
- **Probe (directional):** with the span read whole, NEON beats pcrec's own extracted scalar `__body` by 6.6-10.4x
  on hex and 20-41x on word. It wins 4-10x when the failing depth is uniform. It loses 0.23-0.64 ns per call when
  the span fails at its first byte. That is the near-miss risk C6-N decides.

## Premise

| check | expected | seen |
|---|---|---|
| `git -C $W rev-parse HEAD` | 363235e87… | `363235e87dd3fb6d831d3921b7998204470d5fb8` |
| `grep -n LV_X86_W32 memfn/src/window_vform.c` | >= 1 line | 6 lines (117, 118, 164, 165, 170, 173) |
| `grep -n neon memfn/src/targets.def` | >= 1 line | :51, :94 |
| `gcc-16 -O2 -march=armv8-a -S` on a `vceqq_u8` test | compiles | compiled (`cmeq` + `umaxv`) |

The premise holds. Nothing in the design of record or the measurements contradicted the brief.

## Design note

docs/design/memfn/neon_v.md, rev 1 (PROPOSED), sections:
- §0, the ranked goals G-1..G-5 and the non-goals;
- §1, today's tree with commands;
- §2, the site map;
- §3, the form: the ops, the reduction, the emitted text, D149 widths, over-read, lane order and endianness,
  compilers;
- §4, where it lives: the recommendation, the V level table, ARV-11's scope, IFACE-4, D155/D204;
- §5, the deny row `<deny>`, a SIMD-layer row that removes only the level block;
- §6, the measurement plan;
- §7, the abi package;
- §8, G2-V at arm64 and the D27 blinded G2-N;
- §9, the constants register;
- §10, the three standing questions;
- §11, the build units N0-N4 with their gates;
- §12, the open questions;
- §13, the probe numbers with their commands;
- §14, findings for other owners.

docs/design/memfn/CLAUDE.md gained one index line.

- R-1 applied (§4.6): every table this design adds is read only in its owning file, through its lookup function.

## Mac measurements

Each number comes from a probe, not the card run. Box load average was 3.4-3.8 throughout (`uptime`). Every run
took under 2 minutes, so the suite lock was not needed.

- Build: `(cd $W && make -j8 CC=gcc-16 build/pcrec)`, rc 0.
- Scalar text: `build/pcrec -p rx -fmemfn-simd=armv8-a --window-search-width=4095 --pattern '[0-9a-f]{n}'` for n in
  17 25 32 33 65 257 1001, plus `[0-9A-Za-z_]{32,257}`. `$S/probe/extract.py` then lifts `rx_mf1_vs0__body`.
- Today at arm64, the `{32}` artifact (`-o $S/hex_fon.c`) has the wrapper calling `__body`,
  `RX_MEMFN_FORMS "none"`, and `RX_TARGETS "arm64:armv8-a"`.
- Timing: `gcc-16 -O2 -march=armv8-a -o $S/probe/bench $S/probe/bench.c`, then `bench pass|uniform|fail0`. The
  value is the median ns/call of 7 x 20 ms. Results are in `$S/probe/run1.tsv`, and a pass re-run is in
  `run2_pass.tsv` (within 3 %; scalar word within 12 %). The full table is in neon_v.md §13.

  | K | pass, scalar | pass, bm16 | fail0, scalar | fail0, bm16 |
  |---|---|---|---|---|
  | hex 31 | 12.92 | 1.81 | 0.74 | 1.30 |
  | hex 1000 | 639.3 | 61.6 | 0.74 | 1.30 |
  | word 31 | 75.6 | 1.84 | 0.65 | 1.29 |

  - The nibble form is 14-20 % slower than the bitmap form.
  - B = 32 and B = 64 win the pass regime at K >= 32 by 13-25 %, but lose fail0 by 0.6-1.9 ns. They are filed,
    not built.
  - `shrn` and `minv` read equal.
- Correctness: `bench <regime> check` printed "all variants agree" in each of 4 regimes.
  `$S/probe/exh` printed `cells 1064960 mismatches 0`.
- Fidelity: `$S/probe/emitted.c` (§3.3's exact text) has the probe kernel's mnemonic stream up to 2 `mov`. It
  compiles clean under Apple clang 21 `-Wall -Wextra` and under gcc-16 `-O0`.
- `(cd $W && TARGETS_GCC=gcc-16 bash memfn/tests/check_targets.sh)` is RED on this Mac today, with 3 MISMATCH lines
  (finding F-1, unit N0).

## Open questions

1. **Q-1 (main/bench):** does pcrec-bench have an arm64 SIMD-on testee? Recommendation: request one through the
   inbox when N2 lands, at `-fmemfn-simd=armv8-a` plus both deny arms.
2. **Q-2 (main):** the level's stamp and the deny's name. Recommendation: a stamp distinct from every other level's
   (not `w16`), for example `q16`, with uniqueness asserted by the table check. The deny name should be
   arch-blind and is main's to choose.
3. **Q-3 (owner):** does a repeated LOSS under Apple clang block NEON V? Recommendation: no. Report it, following
   C6c's precedent. gcc-16 is the house compiler.
4. **Q-4 (kit manager):** aarch64_be is admitted by the family guard. Recommendation: keep it, since the text is
   endian-safe by construction, and document it as untested.
5. **Q-5 (critic round):** should the V level table be a plain array or a `kit_walk` table? Recommendation: a plain
   first-match array (plan_frame.md R5's shape).
6. **Q-6 (N2 lane):** the `MEMFN_CLASS` row's class depends on the host family. Recommendation: state the class per
   family in `memfn_arm.py`, and never skip it.

Findings for other owners are in neon_v.md §14:
- F-1: check_targets.sh is red on arm64.
- F-2: the G2-V drivers do not compile on aarch64 (`__builtin_cpu_supports("ssse3")`).
- F-3: cards.py is Linux-only.

## STATE AT HANDOFF

STATE: done. Design note and report committed on lane/neonvd. The rulings file
docs/dev/lanes/neonvd_rulings.md was empty at launch and held R-1 at the first commit (the owner's D204 reading:
representations, not names). R-1 is applied in neon_v.md §4.6. ARV-11's lookup is per spelling
(`kit_level_c(lv, op)`), and no row struct is exported. The V level table is static in window_vform.c. N1's
edited `kit_level(..)->` reads in window_vform.c become accessor calls. Other files' existing reads are left
until their file next changes for a reason. Last entry applied: R-1. No run is owed. The card run belongs to the build, in a window main clears.
The probe sources are in scratch only, as the brief directs. neon_v.md §13 carries the kernel text and the
harness method so the numbers survive a scratch cleanup. Next: the design critic round, then a build go via main
(R-48's ASK).

OWED: none
