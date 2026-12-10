# Lane neonvd2 report: NEON V design note rev 2 (answers review r209)

## Summary

`docs/design/memfn/neon_v.md` is now rev 2. It answers review r209
(`docs/dev/reviews/2026-12-10-r209-memfn-neonvd.md`) by id in a §R2 block at the top, and the change for each
finding is also made in place, marked `[r209 <id>]`. The r209 RULING's choices are applied exactly. There are 34
consolidated findings (41 ids counting the aliases). 33 are answered as ruled. 1 (MEAS-1) is answered as ruled
plus an ARGUED addition from a new measurement.

Also on lane/neonvd2:
- `docs/design/memfn/neon_v/`: rev 1's probe sources and rev 2's re-runs, with a CLAUDE.md naming each file
  (C-1).
- `docs/design/memfn/window_split.md` §9: the IFACE-4 bullet and the W14 bullet are corrected, and the §R2.3
  pointer is updated (C-2).
- `docs/design/memfn/CLAUDE.md`: the index line.

Design and measurement only. Nothing under memfn/src, src, cli, lib or tests was edited.

Shape changes a resuming agent needs:
- **A pcrec-side unit P1 is added** (PREM-11). `pcrec_memfn_target_headers` drops its `region_placed` early
  return. This is one of the 4 grep sites; the other 3 are correct as they stand.
- **The checks red from N2 now each have a fix shape** (§8.4 table). The one class: a check iterating levels,
  written when every level was x86. The general fix: stamps come from `mf_levels()`, cells run per host family,
  and the other family's cells are SKIPPED and counted.
- **N1 grows** to hold the shared `vs_span_fn`/`vs_set_bitmap` (SLOT-11). This keeps every mech anchor at
  count 1. N1 also deletes `WF_VBLK_MAX`.
- **The card's data moves into N2** (SLOT-5).
- **The NEON form hash gets its own id**, `span-vector-<s>` (PREM-10).
- **The deny is keyed (form, level)**, with the reason stated (SLOT-7).
- **The rev 1 accessors are dropped** (SLOT-8).
- **One absent-row semantics, SKIP to body**, for vany and V (SLOT-1/SLOT-10). The unified relation is filed
  with a trigger.

## Premise

All three premise checks held at the start:
- `git -C /Users/claude/pcrec/worktrees/neonvd2 rev-parse HEAD` printed
  `9295a785f8c5a769acce4aae928a9381c6ec89b8`.
- `docs/dev/reviews/2026-12-10-r209-memfn-neonvd.md` exists. Its RULING section is at the heading "RULING
  (kit manager, 2026-12-10)".
- `sed -n 225,235p src/gen/memfn_targets.c` shows `if (!cx->job->region_placed) return "";` at :230.

The cited code at the base equals fe541e182's: `git diff --stat 363235e87 HEAD -- memfn/src` touches comments
only. The critics' line cites were spot-checked at HEAD and all hold: vany.c:208/:221-223, check_targets.sh:364
and :412, simd_floor_check.py:116/:164/:173/:177/:454/:573, run_g2_pres.sh:80/:813, run_axes.sh:1337,
window.h:298, targets_check.c:317, levels.def:45, memfn.h:2050, options.def:140.

The design of record contradicts the brief nowhere. One measurement contradicts a premise inside the ruling.
MEAS-1's proposed remedy, the contingent first-byte pre-test, does not recover the loss it targets (see Probes
re-run). This is not a stop. The ruling asked only for a ratio trigger on the pre-test, and the note gives it.
The note also records the result and adds a second contingent arm, marked ARGUED.

## By-id answers

Each line gives the finding id, what rev 2 does, and where in neon_v.md.

Answer / build level
- PREM-11: unit P1 (pcrec-side, a REQUEST to main, Q-8).
  - Class fix: "has a region" stands in for "has a level". Of the 4 sites in
    `grep -n 'region_placed\|has_region' src/gen/*.c`, only :230 changes.
  - Check sites: the empty-region rule in `simd_floor_check.py` :452-454 now reads the target's needs, and the
    `target_text.py` header helpers anchor on the target-headers position.
  - It moves 0 bytes and is no abi event. Shape in §3.8; also §2, §11, §12 Q-8.
- SLOT-1 = PREM-1: vany SKIPS the arm64 level.
  - `levels = kit_target_levels(t) & vany_served` at vany.c:208. S3003/S3004 do not move.
  - `targets_check.c:317` holds. memfn.h's contract sentence is amended.
  - §4.7, §2, G-2.
- SOUND-2: option (a). Both match_api.md hunks (§6.3.10¶15, §10.7¶4) are written out in §7. G2-N gets the
  compile surface (§8.2).

Speed level
- MEAS-1: answered as ruled, plus an ARGUED addition. §6.3 and §10.
  - §6.3 states the power: FLOOR_MIN 0.15 cannot see a 13 % cell.
  - The risk is named as the scan site's `random`/fail0-dominated cells. The RECORD prints every ratio and a
    failing-depth histogram.
  - The REAL-SITE TRIGGER is ratio > 1.05, reproduced on RE-TIME.
  - ARGUED: the pre-test arm was built and timed. It does not recover the loss, so a scan-role narrowing is
    listed as the first contingent arm. Finding F-5 goes to main: the skip loop's shape.
- MEAS-2: re-run with both arms built the same way (§13 item 7). Mixed inlining is refuted. The per-call fail0
  delta is harness-bound. The risk number is now the whole-search one.
- SOUND-1: table vectors hoisted into `__<s>` (§3.3). Measured: §13 items 7-8.

Checks red from N2 (§8.4 table, §2 rows)
- PREM-2 = SLOT-2: `top` per host family. ORDER becomes "ascending width within a family" in levels.def and
  memfn.h:2050. Needs-suffice is defined for a V-only level.
- PREM-3: one-target family. A synthetic refusing cell `-march=armv8-a+nosimd`.
- PREM-9 = SLOT-6 = SLOT-14 (C18):
  - Stamp regexes are built from the admitted stamps.
  - Cells run per host family; the other family's are SKIPPED and counted.
  - arm64 C9 cells, and the -O0 level instruction `tbl`.
  - An armv8-a FLOORS row; the empty-region rule follows P1.
  - The `__w32` literals in span_vector_identity.py, g2_vspan.py, span_pins.py and cards.py read the stamp.
  - Q-2 notes that no check parses a stamp.
- PREM-8: run_g2_pres.sh coverage per host family.
- PREM-4: §5 corrected to ASSERT_ZERO on every host. test-axes is stated not to cover NEON, and the controls
  that do are named. The armv8-a sweep cell is filed with a trigger. Q-6 is withdrawn.
- PREM-5 = SLOT-11: shared `vs_span_fn` + `vs_set_bitmap` in N1 (§4.1). The N1 re-aims are S3535, S2996,
  S3515, S3534, S3526 and S3525. N2 moves none. N3 adds the NEON `_b` rows and their C4 allowlist rows (§8.3).
- PREM-10: form id `span-vector-<s>` with its own dep. x86 C6's key does not move (§6.1, §10 item 3).

Ruling / design
- SLOT-4: D147 add. 8 is cited in G-3 and §6.5, and Q-7 is in §12. No answer in the rulings file at handoff.
- SLOT-5: the kit-grid row (UNMEASURED), `c6n_rule.md` and the form-hash instance are in N2. N4 is cards.py's
  Darwin path only (§11, §6.1).
- SLOT-7: (form, level) reading, with the reason (R-48 independence, D144 item 4). x86 V's own missing deny is
  F-4 (§5, §14).
- SLOT-8: the three accessors are dropped. There is one read site through the row's level (§4.6).
- SLOT-9:
  - The fact columns stay in vrun.c, so S815-S817 do not move.
  - `kit_selector` stays in ofsskip.c.
  - B-s2's later unit is taken for V and filed for the rest with §4.8's trigger (§4.3).
- SLOT-10: family named, general form, trigger (§4.8). The k-bounds and B-rule columns are dropped (§4.2).
- SLOT-12: one signature, `kit_level_c(lv, b, op)`. The (level, width) rule lives inside levels.c. The ops are
  declared once in levels_c.def, which generates the enum. The text says why the row is private (§4.3).
- SLOT-3: G-4's three greps are rewritten so each can fail (§0).
- C-2: §4.4's floor-rule home is kept. window_split.md §9's IFACE-4 bullet is corrected (and W14 annotated) on
  this branch.
- C-1: `docs/design/memfn/neon_v/` + CLAUDE.md. `splice.py` regenerates the three new arms; checked identical
  to the measured ones.

Measurement plan (rest)
- MEAS-3: risk cells named; N/A cells stated; failing-depth histogram (§6.3).
- MEAS-4: H64 is the reference. V-body is its checked A/A. The off arms are identity checks. V-N-clang's
  reference is H64-clang (§6.2).
- MEAS-5: F2-N's shipped side is the bench's own command line (§6.4).
- MEAS-6: B 16 is CHOSEN. The bitmap-vs-nibble result is labelled pass-only, directional (§3.1, §3.4, §9).
- MEAS-7: QoS class + spin rate in the RECORD header; a run below 0.7x the P-core rate is refused (§6.5).
- MEAS-8: NOTED. Re-keyed with the N2 stamp readers (§8.1).

Doc
- SOUND-4 = PREM-7 = SLOT-13: §1 rows fixed: 22 = 2/14/6 and `grep -in neon`.
- SOUND-3: "modulo the abi mask" in G-2 and §5.
- PREM-6: accessor grep over every kit file beside the census (§4.6). tables.py's (file, name) keying is the
  kit's PLAN item (F-6).
- PREM-12: the `span-vector` doc string is in N2 and §7.
- PREM-13: N1 deletes `WF_VBLK_MAX` and fixes window_span.c's comment (§3.4, §2).

## Probes re-run

All runs: Mac M1 Max, gcc-16 16.2, `-O2 -march=armv8-a`. Load average 3.2-3.9. MEASURED, directional (D144
add. 1). None needed the suite lock; each was under 2 min. Sources are in `docs/design/memfn/neon_v/` ($E).
Builds went to `/var/tmp/pcrec-claude/scratch/neonvd2/` ($S).

MEAS-2 (per call, hex K 31, fail0, ns/call median of 7 x 20 ms).
Command: `gcc-16 -O2 -march=armv8-a -DARM_INL={1,0} -DHARN={1,2} -I$E -o $S/f0_X $E/f0.c; $S/f0_X fail0`.
Output: `$E/f0_run.txt`.

| build | scalar | NEON (rev 2 text) | delta |
|---|---|---|---|
| both inlined, rev 1 harness | 0.630 | 0.935 | +0.31 |
| both noinline, rev 1 harness | 1.250 | 1.556 | +0.31 |
| both inlined, critic harness | 0.630 | 0.665 | +0.035 |
| both noinline, critic harness | 1.249 | 1.555 | +0.31 |

Rev 1's own bench, rebuilt (`gcc-16 -O2 -march=armv8-a -I$E -o $S/bench1 $E/bench.c && $S/bench1 fail0`),
gives scalar 0.711 and bm16 1.245 (+0.53). Its `-S` output has no `bl` to any kernel, so every arm is inlined
and mixed inlining is refuted. Reading: the per-call fail-fast delta is harness-bound and decides nothing. §13
item 7 is corrected. §6.3's risk number is now the whole-search one.

SOUND-1 hoist.
- Per call, pass regime: K 1000 44.21 -> 34.28 ns inlined (-22 %) and 37.29 -> 34.55 noinline (-7 %); K 31
  -3 to -12 %; equal at fail0.
- Asm: `gcc-16 -O2 -march=armv8-a -I$E -S $E/hoist_s.c` gives 15 instructions per loop trip for rev 1 and 13
  for rev 2.
- Compiler checks on `hoist_s.c`: Apple clang `-O2 -Wall -Wextra` and gcc-16 `-O0 -Wall -Wextra` give 0
  diagnostics. `+nosimd` is refused as §7 documents.

MEAS-1 whole search at the `\d{32}` scan site (ns/B, median, round 1).
- Command: `python3 -I $E/splice.py $S`, then `gcc-16 -O2 -march=armv8-a -Dmain=genmain -c` each arm, then link
  `$E/drv.c` and run `rand|eng|dlog|nmi_short`.
- Outputs: `$E/ws_run.txt`, `$E/ws_run2.txt`.
- Ratios against V-body are: rev 2 1.127 / 1.126 / 0.871 / 0.922 (rand / eng / dlog / nmi_short); pre-test
  1.129 / 1.131 / 0.99 / 1.05; `__q` out of line 1.075 / 1.094 / 0.99 / 0.99.
- Raw numbers: V-body rand 0.6394, eng 0.7323, dlog 2.535, nmi_short 4.072. Rev 2 text 0.7207, 0.8242, 2.214,
  3.758. Pre-test arm 0.7219, 0.8278, 2.506, 4.277.
- Reading: the pre-test does not recover the loss, so the block's first-byte path is not its cause. In the asm,
  the skip loop gains a second induction variable once the block is inlined (SUSPECTED cause). r209's +13 %
  reproduces.

## Open questions

- Q-7 (owner, asked by the kit manager): does R-48 admit Mac bench readings as verdict-grade for NEON V's cells
  (D147 add. 8)? There is no answer in the rulings file at handoff. Recommendation: yes, for the C6-N cells and
  the pcrec-bench Mac run.
- Q-8 (main): the P1 request. Drop `region_placed`'s early return in `pcrec_memfn_target_headers`, plus the two
  check sites. Zero movers; lands before N2. The kit files it as a responses.md notice. This lane did not write
  that notice: no ID was assigned, and the ledger is the kit manager's.
- Q-1 (bench testee), Q-2 (stamp and deny names), Q-3 (Apple clang), Q-4 (aarch64_be), Q-5 (plain array): carried
  from rev 1 with recommendations. Q-2 now notes that no check parses a stamp.
- For the re-check: MEAS-1's ARGUED addition. The trigger is predicted to fire at `\d{32}` random/plain text, and
  the pre-test is predicted not to answer it. Should the scan-role narrowing be the default from N2 rather than a
  contingent arm? The note leaves it contingent, because the same site WINS 8-13 % on dlog/nmi_short, and the
  card's regime mix decides the sign.

## STATE AT HANDOFF

- Branch lane/neonvd2. Commits:
  - 507e58a20: probe sources.
  - 3c019203a: neon_v.md rev 2 + window_split.md §9 + the CLAUDE.md index.
  - The report commit.
- Last rulings entry applied: R-1 (the D204 reading). The rulings file holds R-1 only, re-read before each
  commit.
- Validation: design lane, so there is no suite run. Probe runs are complete; numbers above with their output
  files. `check_claudemd_size` holds: docs/design/memfn/CLAUDE.md is 12260 bytes, under the 12288 limit.
- OWED: none
