# r64des2 report: walk_vector.md rev 1 after review r390 (R-64)

Lane r64des2 (opus), branch lane/r64des2, cut from lane/memfn-r64 @ 7fa61bcd2. Deliverable: `docs/design/memfn/walk_vector.md` rev 1, plus evidence in `docs/dev/lanes/r64des2_evidence/`. Design and evidence only. Nothing under `memfn/src/` or `src/` was touched, and nothing was timed.

## Summary

Rev 1 answers r390's verdict, which was NOT READY with the manager's ruling. The homes are decided first (§3.2):
- the helper IS vany.c's `mf_kernel_find_any` generalised, one loop writer with a mask-writer column;
- its level rows are the (form, level) relation of neon_v.md §4.8, built first in U1, whose trigger fires;
- its selection is fn_rows' PREFIX walk (`prefix_holds`), with OVER naming the scalar search row.

The placement is re-worked as four candidates (A, B, B', C) to one depth, with who writes what by file:line. A finding of this lane: (C) is the kit's own `wf_frame` text and needs no pcrec `src/` change and no seam. The four are re-decided by bytes:
- (C) reaches 41.5 / 43.2 / 50.8 % of stepped bytes on prose / C source / CSV;
- (A), (B) and (B') reach 67.9 / 69.8 / 61.2 %;
- 96 of 143 patterns have no later-trip bytes at all.

The recommendation is conditional on main's NEED answer: NEED kept, (C) now and (B') gated by one timing cell; NEED lifted, (A). Evidence: the premise re-run, the bytes table and histogram, (A)'s OFF census (machine code moves on 139 of 143), the gcc-16 assembly of the real E-find loop, and a vany-shape prototype with plant switches and guard pages on both sides.

## Findings disposed

Each id from r390 maps to the note's section that changed (`walk_vector.md` rev 1).

- **F0** (C)'s pre-line runs before RAISE, and d < 0 wraps: §3.4 (C) declines d < 0 (population 0 of 143; stop_at +0..+9 only). The helper tests `pos >= n` first (§4.3, H1's entry test). §6 adds S5663 (the d < 0 row) and S5664 (outside NOP's guard).
- **F1** (A) is not excluded by D210/D239, and the bar is R-64 NEED: §3.1 states the bar and quotes D155 item 6's amendment, D201 add. 2 and add. 5. It cites B-fn as the shipped precedent of (A)'s shape on E-find. §3.4 presents (A) as the owner-ruled candidate with its measured one-time move. §1's G3 is written for both answers, and §10 has `vector-loop-need`. No reference to the unrecorded R1 remains.
- **F2** (B) amends the floor rule: §3.4 (B) and (B') state "AMENDS D155 item 6 / add. 2". (C) "KEEPS the floor rule literally". COORD-1 is asked as `vector-loop-body-line` (§10), with the reading that add. 3 keeps only "no `#if` in a body".
- **F3** the kit writes the statement: §3.3 (who-writes table, `pcrec_cover_site` known.c:738 added). (C) is re-costed as the kit's `wf_frame` text, with no seam and no `src/` change (§3.4). (B') is added. §3.6 replaces rev 0's "(C) has the smaller seam" argument.
- **F4** decide by bytes: §3.5. Tables 1-2 give the bytes and the trip-length histogram, with their command. Table 3's condition is checkable: per (pattern, text), later-trip bytes in trips of L >= 16 at most X % (98 of 143 patterns at X = 5 %). Gap and short-call texts are added. The overturning timing cells are in §3.6.
- **F5** U0's pcrec hunks under D212 add. 1: one sentence per option in §3.4. (A) has none; (C) has a check and a spec sentence only; (B') has `src/` hunks. Asked as `vector-loop-hold` (§10), not answered for main.
- **F6** the `MEMFN_FORMS` values are an `rx_info.abi` event at every placement: §5.3 (the D76/D94 ritual, readers named for the grep, "the next number at landing"), §4.7 and §9 U3.
- **F7** `MF_SITE_ABI` readers by role: §9 U0's moves / re-cut / read-and-held split. Code reads the macro by name in about 20 files, with no literal pin outside memfn.h:39, found by `git grep -n MF_SITE_ABI -- '*.c' '*.h'` less comments. The `SIMD_GUARDED_BYTES` readers are split by role in §9 U3. The step occurs under (B')/(B) only.
- **F8** vany's kernel: §3.2 H1. One loop writer (vany generalised), with the reason the stop rule does not fire. The SKIP ADVANCE sites, R-53, [CLASS-RUN-SKIP] and [OPT-SIMD-REVWALK] are in §8 with triggers.
- **F9** the fifth member of the (form, level) family: §3.2 H2 builds the general form first (U1), with `insn` and `guarded_max` on the new rows. §4.7 replaces the measured bound with `guarded_max`.
- **F10** fn_rows BODY/PREFIX and B-fn: §3.2 H3. Routed through `prefix_holds`, with OVER = the scalar search row. B-fn is argued as not the route (it replaces the whole search, and its coverage is the ofs predicate's), and is kept as (A)'s precedent.
- **F11** (DOC) the finder's layer axis: §3.2 H4 keeps it dead, with a PROPOSED register row (the trigger is W64; it has no q16 class). §10 has `vector-loop-layer-axis`.
- **F12** the two asides and one replaced-piece primitive: §3.1 names both asides and StrBuf's mid-line byte. §3.4 (B') makes the replaced line the general form, which fixes the pre-existing drift. The K entry is main's (`vector-loop-drift-k`).
- **F13** the sink fillers: §3.4 (B') lists all 12 (formhash's two sinks implement it, the K35 point), plus the grep. §9 U0.
- **F14** the length readers, C18 legs and spec: §3.4 (B)/(B') list internal.h, `pcrec_sb_splice`, `vm_floor_add`, emit_compound.c:66-70; C18 (b), nbytes, exclusivity, (d), span_vector_identity, libc census, d27.py and the mech rows; and match_api §6.3.10¶9 and limits §8.3¶3. §9 U0.
- **F15** the register: §3.7 disposes rows 44, 47, 48, 49, 56, 6c, 7b/13 and 43 (stale); the triggers [MEMFN-ENTRYSINK] (met under A/B/B'), [SIMD-SIZE-PARITY] and [PILOT-SIMD]; and four PROPOSED rows.
- **F16** the set-to-table step's homes: §3.2 H5. The ranges come from `kit_set_test`; one table function per algorithm. C-table sites are taken where the set is the plan's, counted at U3.
- **F17** one deny per (form, level): §4.7 (`walk-vector-w32`, `-w16`, `-q16`), plus the form-wide `walk-vector` under (A) only.
- **F18** (NOTED, in U2's text) the levels_c.def ops: §4.2 lists them (variable shift, shrn with its reinterpret cells, 64-bit get; the SSE2 sub/min/cmpeq/movemask). §9 U2.
- **F19** loads in the real loop: §4.4 names E-find's `for (;;)` in `rx__search`. `ldr q28` is reloaded once per find under (A)/(B)/(B') (`asm_d8/d8.b.dis` 0xb4), and once per call under (C). It is priced (one load, no added latency in the model). The hoist is the rule's arm through the search row's LOOP STATE column ([MEMFN-ENTRYSINK]). §6's asm check names the loop.
- **F20** short-call cost: §4.4 reads it from the asm, 5 instructions of entry test, then the body. Per call, 4 setup instructions are hoisted to the function entry under (B). vany's shape tests `n - pos < VW` first, so the short path never loads a table.
- **F21** (DOC) what is unchecked: §4.3 states it. The w32 AVX2 loop is unchecked until G2 at U4 on the amd64 cloud. There is no d axis in the helper. The plant switches are committed (`vfind2.c` PLANT=1..4), with w16 ranges and truffle run under Rosetta and guard pages on both sides plus a below-entry poison.
- **F22** redundant guards: §4.3 keeps vany's shape, with the entry test as the ONE guard and the final block unmasked. S5650 plants that guard alone (SIGBUS at every level in the prototype). S5652 and the shift plant are withdrawn (§6).
- **F23** the q16 plants are invisible on the x86 cloud: §6 runs q16 rows and G2's q16 leg on the Mac, and w16 at x86-64 on the cloud with a counted R_MAX + 1 floor (§5.2). §9 U4/U5 is two runs.
- **F24** S5657's net was inverted: §6 makes the net memfn_arm.py's DIFFER class (floor + witness) for w16/w32, and adds S5662 (the q16 deny) with a pins cell like S4506's (span_pins.py).
- **F25** S5660 had no net: §6/§9 U1 add a `wf_ren_check` fixture fed a violating table, shared with R-62's twin row.
- **F26** (PLAN) the wrong-level predicate: §6's PLAN line. A plant row for "WV-w32 admitted at x86-64", with its net (C18's exclusivity lint at every `--list-cpu-targets` row) named, is added at the build.
- **F27** S5661's net: §6 names `simd_guarded_check.py` and C11's movers half (integration.md §18.2), with reach counts.
- **F28** D239's landing gates: §9 U7 (code critic r391, then the full cloud suite).
- **F29** Q-2's referent: §4.2's "lands as" column and §10 `vector-loop-mac-verdict` say "CANDIDATE (D155 Q-R9-2), not ACCEPTED until D147 add. 8.2".

## Placement options

Worked to one depth in note §3.4, with bytes in §3.5 and the recommendation in §3.6:

| | who writes | owner rule | default artifact | coverage (prose / src / csv bytes) | seam | pcrec `src/` |
|---|---|---|---|---|---|---|
| (A) | the kit alone | KEEPS D155 item 6's amendment, D201 add. 2/5 (B-fn precedent) | moves: +268 source bytes a site; machine code moves on 139 of 143 (8 instructions a stepped byte in place of 11 on `\d{8}`) | 67.9 / 69.8 / 61.2 % | none | none |
| (B) | kit + a mid-line sink callback | AMENDS the floor rule | 0 | the same | `MF_SITE_ABI` step, not round-trippable | many (mid-line StrBuf) |
| (B') | kit renders two lines + a `simd_replace` member | AMENDS the floor rule within the replaced-line kind | 0 | the same | `MF_SITE_ABI` step, 12 fillers | sb.c primitive (fixes F12's drift), length readers |
| (C) | the kit alone (`wf_frame`) | KEEPS the floor rule; COORD-1 asked | 0 | 41.5 / 43.2 / 50.8 % | none | none (a C18 leg and a spec sentence) |

Recommendation: NEED kept, (C), with (B') built only if the rule's hand-spliced (B') arm beats (C) by at least 0.05 pooled on natural text while holding G2 on dense, gap8 and the 0-15 band. NEED lifted, (A), conditional on the OFF movers' timing (no cell over 1.03). (B) at neither: (B') dominates it. This changes rev 0's recommendation of (B), for the reasons in note §3.6.

Splice check: off, a0, b and c are answer-identical on 143 of 143 patterns over four 64 KiB texts (`a_census.py`). This checks the splice only; r390's soundness lens is the proof.

## Home decisions

- **H1 (F8):** one loop writer. vany.c's kernel is generalised with a mask-writer column (eq-OR, bitmap, truffle, ranges), and `mf_kernel_find_any` stays a byte-identical entry. The STOP RULE was considered and does not fire: the request still needs its `ren_search[]` row (no row renders WALK at a level), and the kernel is its text. Both are needed. The manager may read this otherwise.
- **H2 (F9):** the (form, level) relation (`mf_formdecl` over a typed input) is built first (U1), with vrun, mfind, vany and V moved in byte-identically. The new form's three rows carry `insn` and `guarded_max`.
- **H3 (F10):** selection by `prefix_holds` (PREFIX over BODY), with OVER = B-walk / B-walk-table. B-fn is not the route.
- **H4 (F11):** the finder's layer axis is kept dead, with a PROPOSED register row.
- **H5 (F16):** ranges from `kit_set_test`; bitmap and truffle tables from one shared function each.

## Open questions

All have slugs and recommendations in note §10:
- `vector-loop-placement` (owner)
- `vector-loop-need` (main)
- `vector-loop-hold` (main, F5)
- `vector-loop-body-line` (main, COORD-1)
- `vector-loop-drift-k` (main, F12)
- `vector-loop-mac-verdict` (owner)
- `vector-loop-sse2-row` (kit)
- `vector-loop-floor` (kit)
- `vector-loop-one-member` (kit)
- `vector-loop-groups` (main)
- `vector-loop-layer-axis` (kit manager)

**Dependency:** main has been asked F5 and F12 and has not answered (the rulings file is empty). The note does not answer for main.

## Evidence and commands

Everything is under `docs/dev/lanes/r64des2_evidence/`. Build: `make CC=gcc-16` in the worktree at 7fa61bcd2.
- `premise_7fa61bcd2.out`: `sh docs/dev/lanes/r64des_evidence/premise.sh WORKTREE OUTDIR`, 48 of 48 `MEMFN_FORMS "none"`; control `\d{30}`: `span-vector@q16` (armv8-a), `span-vector@w32` (x86-64-v3).
- `bytes_per_call.py PCREC WORKTREE docs/dev/lanes/r64des_evidence/stopsets.tsv OUTDIR` > `bytes_per_call.tsv` (1,573 cells, about 3 min). Then `bytes_summary.py bytes_per_call.tsv` > `bytes_summary.txt`.
- `a_census.py PCREC splice.py stopsets.tsv OUTDIR WORKTREE` > `a_census.tsv` (143 rows, about 9 min).
- `asm_d8/`: `splice.py d8.c OUT`; `gcc-16 -O2 -c`; `objdump -d --no-show-raw-insn`.
- `vfind2.c`: `gcc-16 -O2 [-DPLANT=k]` (q16), and `clang -arch x86_64 -O2 -mssse3 [-DTRUFFLE] [-DPLANT=k]` under `arch -x86_64` (w16). Base: 0 mismatches over 12,720,000 cells per level. Plants 1 and 2 SIGBUS; plants 3 and 4 give 3.4M-5.1M mismatches.

Summary drift (`python3 -I scripts/summary_lint.py --drift`): 5 summaries drifted, all on anchors this lane did not move (captures_tdfa, checkers_lookaround, pred_mapping, search_kit, testing). Not this lane's to fix.

## STATE AT HANDOFF

- STATE: done. Note rev 1 committed, with the evidence and this report. No runs are owed.
- Rulings file `docs/dev/lanes/r64des2_rulings.md`: re-read before each commit and before this report. It is empty. Last entry applied: none.
- Not done: no timing (by brief), and no build. The w32 AVX2 loop is unchecked (no AVX under Rosetta) until G2 at U4.
- Next: the re-check round (ruling lens, aggregation, one readiness critic per unit, as r390 recommended); main's answers to `vector-loop-need`, `vector-loop-hold`, `vector-loop-body-line` and `vector-loop-drift-k`; then the owner's `vector-loop-placement`.
