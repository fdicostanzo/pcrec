# Lane neonn1 — NEON V unit N1 (ARV-6 + ARV-11 for V, the V level table), report

## Summary

N1 of `docs/design/memfn/neon_v.md` rev 2.2 (§11's N1 row, §4.1-§4.3, §4.6, §8.3), built on
f7a55c08c under the owner's build go "NEON V: go" (rulings R-4). It moves NO emitted byte.

- `memfn/src/levels_c.def` (new): ARV-11's table for the V form only. One file declares the op
  list (`MF_LEVEL_OP`, which generates kit.h's `LC_*` enum by inclusion) and one WHOLE spelling
  per (level, op) (`MF_LEVEL_C`): the 12 ops x86's V block writer uses (type, set1, load, and,
  or, cmpeq, movemask; shuffle, set, xor, srli16, setzero) at both x86 levels. Compiled into
  levels.c (static `level_c[][]`); `kit_level_c(art, lv, b, op)` is the only public name. A
  `b`-byte block inside level `lv` with vw != b reads the ONE level of lv's family with vw b that
  lv implies (x86's 16-byte block inside w32 reads w16's cells: today's text); none, two, or a
  NULL cell is `kit_fail`, never NULL text into `%s`. Joins Makefile KITHDRS.
- `memfn/src/window_vform.c`: the static V LEVEL TABLE `v_levels[]` (level, block writer, deny;
  the x86 row only, deny NULL) and its searcher `vs_level_of(art, opts)` replace the 6 hard-coded
  `LV_X86_W32` lines; the shared span writer `vs_span_fn` (refusal, head, `p =` line, loop,
  flush-last) and set walk `vs_set_bitmap`; x86's block test is `vs_nib_b`, every op a
  `kit_level_c` cell. `wf_span_v_define` binds ONE `const mf_level *L = kit_level(row->level)`,
  opens the bracket at the row's level, reports `L->includes`, sets B = `k >= L->vw ? L->vw :
  WF_VBLK_MIN`, and passes `(top, row->level)` to `kit_selector`.
- `memfn/src/window.h`: `WF_VBLK_MAX` deleted; `wf_rc` gains `opts` (the site's `--memfn=`
  words, set in `wf_rc_init`, window_text.c), the deny column's read. `window_span.c`: the
  comment over its two `_Static_assert`s (§2, r212 N1-5).
- `memfn/src/vany.c` (ARV-6): `vany_selector` writes through `kit_selector` with vany's own head
  and call-line writers. vany's and vrun's spellings did NOT move (r212 N1-2).
- Mech re-aims (S3535, S3526, S3525, S3534, S2996) and their C4 allowlist rows; PROVENANCE row,
  memfn/src/CLAUDE.md.

ZERO MOVERS on all three emit_sweep arms (Gates). No new sabotage row, so no id from R-5's range
S4510-S4519 was used and there is no placeholder.

## Premise

- `git rev-parse HEAD` at start: f7a55c08c044f8fb7068cb53e8e1b691991051c2 (matches).
- neon_v.md STATUS line: "PROPOSED, rev 2.2" (matches).
- `grep -c LV_X86_W32 memfn/src/window_vform.c` = 6, the count rev 2.2 states (§1: 117, 118,
  164, 165, 170, 173).
- Base gates, recorded before any edit (Mac, gcc-16; scratch logs under
  `/var/tmp/pcrec-claude/scratch/neonn1/`): `make -j8 CC=gcc-16` rc 0; `make CC=gcc-16
  test-memfn-rows test-memfn-finder test-memfn-link` rc 0, last `checks failed: 0`; syncheck
  `syncheck: 82 PASS, 0 FAIL (gcc-16)`; `m6read_check_sab_anchors.py` rc 0, last `all runner
  plants apply, every shared id is an equal declared twin of a row whose suites run its runner`;
  `run_arch_blind.sh` `checks failed: 0` (32 passed); `decider_census.py` `checks failed: 0`
  (118 passed); plant-checks: g2_pres `34 plants, 40 edits, 0 bad`, g2_win `39 plants, 39
  edits, 0 bad`, proof `6 plants, 6 edits, 0 bad`, wreply `2 plants, 4 edits, 0 bad`.
- PRE-EXISTING Mac reds at the base (not this lane's; N0's subject): `make CC=gcc-16
  test-memfn-targets` rc 2 (`targets-check: MISMATCH the host family MF_FAM_AARCH64 compared no
  target against gcc -march`, `FAIL: the section checked nothing past its first two parts`), and
  `make CC=gcc-16 test-memfn-simdfloor` rc 2 (`checks failed: 22529`, the BSD-diff primitive
  N0's first commit replaces). Both re-run on the tip: line-for-line IDENTICAL to the base
  (PASS/FAIL/SKIP lines diffed, no difference); `targets_check: 74 entry checks green (floor
  63)` at both.
- `bash scripts/check_claudemd_size.sh --all` is red at the base on
  docs/design/memfn/CLAUDE.md (12345 bytes), a file this lane does not touch.

## Commits

- c5fa61e32 `memfn N1 (R-48): ARV-6 + ARV-11 for V, the V level table, shared span writer (no
  mover)` — the code, re-aims, C4 rows, PROVENANCE, CLAUDE.md.
- the report commit (this file).

Sabotage-id mapping (R-5): none taken; every row in this unit is a RE-AIM and keeps its id.

## Gates

All on the Mac (M1 Max, gcc-16), TMPDIR under the lane scratch, heavy stages under
`worktrees/.mac-suite.lock` (directory form, `owner neonn1`). Logs: `/var/tmp/pcrec-claude/scratch/neonn1/`.

| gate | rc | last line |
|---|---|---|
| `make -j8 CC=gcc-16` | 0 | `gcc-16 ... -DPCREC_HARNESS -o build/pcrec-harness cli/main.c build/libpcrec.a` (no warning) |
| `make CC=gcc-16 test-memfn-rows test-memfn-finder test-memfn-link` | 0 | `checks failed: 0` |
| strict compile: `syncheck.sh <copy> gcc-16` over a scratch copy holding memfn/ and tests/memfn | 0 | `syncheck: 82 PASS, 0 FAIL (gcc-16)` |
| `python3 scripts/m6read_check_sab_anchors.py` | 0 | `all runner plants apply, every shared id is an equal declared twin of a row whose suites run its runner` |
| `bash tests/memfn/run_arch_blind.sh` (C4) | 0 | `checks failed: 0` (32 passed) |
| `python3 tests/memfn/decider_census.py --root .` | 0 | `checks failed: 0` (118 passed) |
| run_g2_pres.sh `--plant-check` | 0 | `plant-check: 34 plants, 40 edits, 0 bad` |
| run_g2_win.sh `--plant-check` | 0 | `plant-check: 39 plants, 39 edits, 0 bad` |
| run_proof.sh `--plant-check` | 0 | `plant-check: 6 plants, 6 edits, 0 bad` |
| run_wreply.sh `--plant-check` | 0 | `plant-check: 2 plants, 4 edits, 0 bad` |
| emit_sweep `--ref f7a55c08c --tree-rev c5fa61e32` (default) | 0 | `emit_sweep: DONE rc=0`; every stream `movers=0 asymmetric=0`, argv population 7979 |
| emit_sweep, `--extra=-fmemfn-simd=x86-64` | 0 | `emit_sweep: DONE rc=0`; all 22 stream lines `movers=0 asymmetric=0`, argv population 7979 |
| emit_sweep, `--extra=-fmemfn-simd=x86-64-v3 --no-differ-floor` | 0 | `emit_sweep: DONE rc=0`; all 22 stream lines `movers=0 asymmetric=0`, argv population 7979 |
| `python3 -I docs/design/memfn/window_split/w32reach.py build/pcrec . --floor=byte=28,utf8=20` | 0 | `w32reach: byte 28, utf8 20` |
| -fstack-usage (test-memfn-link's R-28 leg) | 0 | `PASS: [R-28] no kit function has a stack frame over 4096 B` (502 measured; largest 3488 `pcrec_mf_wf_parts_prepare`, unchanged) |
| G-4 (a): `awk '/^static const .*v_levels\[\]/,/^};/' memfn/src/window_vform.c \| grep -c LV_` = `grep -c LV_ memfn/src/window_vform.c` | — | 1 = 1 |
| G-4 (b): the widened intrinsic grep over window_vform.c's code lines | — | 0 (10 at the base) |
| G-4 (c): `grep -c 'return %s__%s(' memfn/src/vany.c` / `grep -c 'kit_selector(' memfn/src/vany.c` | — | 0 / 1 |
| accessor grep `grep -c 'kit_level([^)]*)->' memfn/src/*.c` (§4.6, ceiling 10) | — | 7: ofsskip 3, vany 4, window_vform 0 (base 10); window_vform holds one `kit_level(` call |
| tables.py census over every memfn/src .c + window.h (§4.6) | — | `tables: 134 declared, 6 named in another file's function bodies` (base: 131 declared, 6): 0 new cross |

Mech, on the Mac:
- `REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh <id>` for S3535, S3534, S3515, S3525,
  S3526, S3536: each `rows=1 reached=1 unreached=0`; S2996 `no-probe=1` (it has no SAB_REACH).
- Each re-aimed plant applied by `tests/mech/lib/replace.py` to a scratch copy of the tip, the
  planted compiler built clean, and its SAB_REACH witness diffed against the clean tip's
  (`planteff.sh` in the scratch dir): S3535 names `__w64_b`/`__w64`; S3534 lowers
  `RX_SIMD_GUARDED_BYTES` 0x6cc -> 0x659 (the head left outside the bracket); S3515 `unused` for
  `always_inline`; S3525 drops `f` from the low nibble table (`72` -> `8` at lane 6); S3526
  `p + (24 - 16 + 1)`. Each is the plant's documented effect.
- Full detection runs (`run_sabotage_matrix.sh <id>`): S2996 DETECTED (`memfntargets:3fail`),
  S3535 DETECTED (`simdfloor:22629fail`, 100 more than the clean tree's 22529), S3534 DETECTED
  (`simdfloor:22529fail`). These Mac verdicts are NOT evidence: both suites are red on the clean
  tree on the Mac (Premise), so a red is not attributable to the plant (S3535's +100 is the one
  plant-specific signal). S3515 DETECTED (`simdfloor:22591fail`, 62 over the clean 22529).
  S3526 `g2v:1244fail` DETECTED and S3525 ANOMALY (`#error "this file was generated for another
  CPU family"`): G2-V compiles and runs x86-64-v3 text, which the arm64 host refuses by the
  family guard, so the g2v column cannot read on the Mac at all. The detection verdicts are a Linux leg (below).

Linux-only legs, OWED to main (each dry-run here on this worktree's layout: the mech rows by
`VALIDATE_ONLY=1` — each `1 definition(s) valid`; the make targets by `make -n`, which resolve to
`G2_ROW_FLOORS=tests/memfn/row_floors.tsv bash memfn/tests/run_g2.sh --quick` and
`CC=... bash tests/memfn/run_targets.sh`):
- `make -j16 test-memfn-targets` — pass line `targets_check: 74 entry checks green (floor 63)`
  and no `*** [...test-memfn-targets] Error` (ARV-6's reader, S2996's detector).
- `make -j16 test-memfn-g2` — G2 incl. `run_g2_any.py` (vany) and vrun; pass: no make Error line.
- `bash memfn/tests/run_g2_win.sh --v` — G2-V unit and whole at x86-64-v3; pass: rc 0.
- `make -j16 test-memfn-simdfloor` — pass: no make Error line (C18 at x86).
- `for id in S3535 S3534 S3515 S3525 S3526 S3536 S2996; do bash tests/mech/run_sabotage_matrix.sh $id; done`
  — pass: each row `DETECTED`, trailer `unexpected: 0, undetected: 0, unreached: 0`.
- `make -k -j16 -Otarget test` (async, `scripts/perfrun`) — pass: `grep -E '\*\*\* \[(Makefile:[0-9]+: )?test-'` empty.

## Deviations

1. `kit_level_c` takes the art: `kit_level_c(art, lv, b, op)`, not `(lv, b, op)`. The design
   requires it to fail by `kit_fail`, and `kit_fail(mf_art *art, ...)` records on an art; a
   three-argument lookup cannot. It returns NULL after recording, and every caller returns -1.
2. The rung rule's "needs are a subset of lv's" is implemented as ADMISSION IMPLICATION over the
   target table (every target admitting lv admits the rung, and some target admits lv). A literal
   token subset fails at the base: w32's needs are `avx2`, w16's `sse2`, so `sse2` is not in w32's
   list, and the literal rule would refuse x86's 16-byte block inside w32. Implication is the
   fact levels.def's ORDER comment states and the table check holds ("a target admitting the w32
   level admits the w16 level too").
3. `vs_span_fn` takes the level's stamp and returns the span function's name:
   `vs_span_fn(o, rc, st, row, stamp, b)` -> `const char *` (NULL after kit_fail). §4.1's
   five-argument form would need a second `kit_level(` call inside it to name `fn`/`blk`, which
   §4.6's measure forbids (window_vform holds ONE `kit_level(` call); the caller already holds
   `L->stamp` and needs the name for `kit_selector`. The row's writer has the art and the per-level
   facts as out-params: `writer(o, art, lv, b, blk, bm, &setup, &args)`.
4. `wf_rc` gains `opts`, set by `wf_rc_init` (window.h, window_text.c, two files outside §11's
   N1 list). The deny column needs the site's options to be read (`kit_opt_denied(opts,
   row->deny)`, §4.2), and the V define reached no site. The x86 row's deny is NULL, so in N1 it
   is never read; N2's row is its first read.
5. S3535's new anchor is the `vs_span_fn(out, rc, st, row, stamp, b)` call (the plant hands it
   `"w64"`), not a `stamp =` line: planting the `stamp` variable would also rename the
   MEMFN_FORMS token, which the base plant did not. The plant's text effect is the base plant's
   (Gates, planteff).
6. NOT done, by scope: check_targets.sh's file list (§2 names it for levels_c.def): nothing in
   that check reads a spelling cell until N2's arm64 cells, and N0 (lane neonn0) is rewriting that
   file now; Makefile's `targets.check` stamp deps are N0-7(e)'s. vany's `vany_levels` mask is
   N2's (§2, §4.7), not built.
7. C4_ALLOW_FLOOR reviewed and unchanged at 26: the allowlist total falls 126 -> 124, still above
   it.
8. G2 (vany, vrun, G2-V) and the mech detection verdicts are Linux legs (Gates): the Mac cannot
   execute x86 text, and its memfntargets/simdfloor suites are red at the base.

## STATE AT HANDOFF

STATE: delivered. Branch lane/neonn1. Last rulings entry applied: R-6 (R-5's id range not needed;
R-6 informational). Lock `worktrees/.mac-suite.lock` released at the end. Nothing queued on any box.
OWED: none (no run of this lane's is pending; the Linux-only legs in Gates are main's, as the brief assigns).
