# lc1b: R-55 unit LC-1b (the `pc` table, both renders, G2 pctx, the deny row)

## Summary

LC-1b is built as landctx_design.md rev 3.1 specifies, on lane/lc1b (cut from lane/memfn-lc0 @ c08ceec40; the
oracle branch lcg2 @ 171c87899 merged per ruling R1). Tip: see STATE AT HANDOFF.

- **The kit.** The `pc` CHOICE table (PC1 `ctx-check`, PC2 `ctx-skip`) lives in presence.c. Its rules are P1-P4 (the
  ask population; the `pres-ctx` deny; the render row; a scalar BODY with no rung). `site_rec.pc` records the
  decision. `kit_ctx_chain` writes the bound, then the chain. Both renders exist:
  - the member landmark's memchr becomes a loop;
  - the run's verify_chain gains ` && (chain)`.
- **Order and trace.** `run_comment`'s PC1 clauses come only after the decision (the run is asked in
  `ofs_fn_decide(ask=1)` before `run_comment`; the member is asked in `precheck_define`). `kit_pc_close` + the PCTX
  writer run after every define. Reach pass 5 is `pc_row_contract`.
- **The deny.** `--memfn=no-pres-ctx` is a caller-facing MF_OPT_DENY, MF_B_ANY, MF_L_SCALAR row with no flags-word
  bit (Q-4 = A).
- **No STOP fired.**
  - Corpus bytes: 0 movers on all four emit_sweep arms vs c08ceec40.
  - Corpus trace: 0 `table=pc` and 0 PCTX records over 6,229 patterns, scalar and simd.
  - `MF_SITE_ABI` stays 31; no pcrec abi event.
  - The oracle and the kit agree on every EXACT cell; no FINDING.
- **Gates:** see "Gate verdicts" below. In short:
  - G2 presence + pctx: 6,470,242 passed, 0 failed.
  - `make strict`, test-registry, test-memfn-reach, rows, arms, finder, manifest and the other kit checks: green.
  - test-codegen: the base's Mac reds only.
  - d27frame: the base's three Mac SIMD floors, and no other.
  - mech: 13/13 DETECTED (S4670-S4679, S4651, S800, S801).

## What changed

Kit (memfn/src, commit 2b2a70a8e):
- kit.h: `kit_pc_rec`, `site_rec.pc`, `fn_in.ctx`, `ofs_fn_decide(..., int ask, ...)`, `kit_ctx_chain`,
  `kit_pc_asks` / `kit_pc_ask` / `kit_pc_close`, `pc_row_contract`.
- presence.c: the `pc` table and its contracts. `kit_pc_ask` walks it once (a second ask is refused), records the row
  and its inputs, records PC2's `why` (deny > render > body > rung), and copies the context into the arena for PC1.
- ofsskip.c:
  - `kit_ctx_chain`;
  - verify_chain's PC1 tail;
  - `ofs_fn_decide`'s ask half, with a P4 assertion (a context handed to a FUNC with a rung or a non-scalar BODY is
    refused);
  - three floor comments (F4).
- precheck.c:
  - the member landmark's PC1 loop (`landmark()`);
  - `run_comment`'s three PC1 clauses (five branches);
  - `precheck_define` asks the member before the parts, and the run part asks in `ofs_fn_decide` before
    `run_comment`;
  - the fourth floor comment (F4).
- compose.c: `kit_pc_close` (asks an undecided population site after `row->define`) and `pc_trace` (one PCTX line
  per entry with w >= 1; roles landmark/test/presence/lead/rest).
- gate.c: `reach_print` pass 5.
- options.def: the `pres-ctx` row.

Tests and checks:
- G2's landmark-context family, NEW. It is a sub-lane's work, reviewed and finished here:
  - memfn/tests/run_g2_pctx.sh;
  - g2/g2_pctx_gen.c, g2_pctx_join.py, g2_pctx_run.c, g2_pctx.h.
  It has its own stream and seed 20261220. run_g2_pres.sh calls it and adds its counts.
- The D27 oracle (memfn/tests/g2/pctx_oracle/, merged from lcg2, unedited) gains its own CLAUDE.md. Its self-test
  runs first in run_g2_pres.sh (run_selftest.sh where gcc-16 exists, else the same build with $CC).
- run_g2_pres.sh / g2_pres_gen.c:
  - the LC-1a twin states `no-pres-ctx` where its widened LANDMARK would be PC1 (the identity gate's deny cause);
  - every other twin keeps no deny (the role cause);
  - `twindeny` is counted and floored (149 measured; floor 134);
  - r256 F6: the twin has a run-less guard (`has_run`; it never widens a member as the run);
  - FIXIND-2: `d3_pass` takes LEVER/DENY and runs on the lever passes and the deny pass.
- The kit card: memfn/tests/run_pctx_card.sh + g2/g2_pctx_card.c (144 cells).
- Checks (a)-(f) and the joined lists:
  - (a) memfn_arm.py ASSERT_ZERO;
  - (c) the spec hunks;
  - (d) the reach pass + rows.tsv/row_floors.tsv `pc` rows (pending-site) with fixtures pctx-member /
    pctx-member-deny (pinned in pins/arms.tsv) and rows_check reading `pc` signatures from PCTX;
  - (e) IDENT_MEMFN;
  - decider_census (kit_pc_ask a member; MEMBER_COUNT 84, HITS 79);
  - (b) the cloud mech/axes reweight;
  - (f) "Gate verdicts".
- Mech: S4670-S4679 (new); S4651, S800 and S801 re-anchored. The S800/S801 anchors now name the PC2 statement,
  because the PC1 loop holds a second memchr line of that shape.
- The plant pass pins the new runner (PLANT_PINS 10; selftest 99/49).
- Docs:
  - trace_format.md PCTX (the writer, roles, `why` order);
  - integration.md §14 (the `pc` decision);
  - memfn/tests/CLAUDE.md lines.

## Byte identity

- emit_sweep, base `c08ceec40` (`scratch/lc1b/base/build/pcrec`) vs the lane's kit (2b2a70a8e; memfn/src has not
  changed since). All four arms are SELF-CHECK PASSED with REAL RUN movers=0 and asymmetric=0 on every stream:

| arm | streams |
|---|---|
| plain byte | c-default/c-vm 7,421 reach, emit-ir 7,445, composition 40 |
| plain utf8 | c-default 7,526, c-vm 7,477, emit-ir 7,501, composition 40 |
| `-fcomments` byte | c-default/c-vm 7,421, composition 40 |
| `-fcomments -fmemfn-simd=x86-64` | c-default/c-vm 7,421 |

- Corpus trace (THE ASK POPULATION):
  - Method: a `-DMF_TRACE -DPCREC_CAND_TRACE` build compiled every `--list-source` pattern of tests/**/*.rxt
    (6,229 distinct; 5,651 compiled, 75,206 kit defines).
  - Records: `table_pc_records=0 pctx_records=0` at SIMD off AND at `-fmemfn-simd=x86-64`. A REACH line
    `table=pc ... chosen=0 asked=0` is the only `pc` text.
  - Script: scratch/lc1b/corpus_pc.py.
- No stamp or comment moved. MF_SITE_ABI is 31.

## The exact check and the oracle

- The oracle is the lcg2 interface, unchanged. The driver (g2_pctx_run.c) never links the kit. It reads every kit
  pick (head, verified extent, verified member set) from the generator's record of the kit's REPLIES.
  - Sets convert to `uint8_t[32]`, bit b&7 of byte b>>3.
  - `cfloor` is lo for a member and max(0, lo + omin) for the run.
  - The expected reading is PC1 with the stated w and sets, or PC2 with w = 0, as derived by the join from stated
    facts + the BODY/RUNG picks.
- Cells per executed pass, at entry and at re-entry (lo = c - 1 included), over layouts U and L and the ASan build A:

| class | member | run |
|---|---|---|
| firstfail | 561 | 819 |
| single (each d alone) | 2,259 | 3,393 |
| c < w | 837 | 1,011 |
| belowlo | 699 | 915 |
| reentry_c1 | 679 | 894 |
| restfail | 276 | 408 |
| random | 2,796 | 3,660 |
| ominbelow | - | 471 |

  - Each class's cells and "disc" (cells where the two readings differ) are floored.
  - 75,566 driver checks per pass and 37,783 ASan checks. 0 disagreements on every executed pass (generic and
    armv8-a, default and mfind; deny pres-ctx; deny pab; oml0).
- The oracle self-test passes: SELFTEST OK.
- No FINDING. Every design case was expressible through the interface. The member landmark's ominbelow class is 0/0
  by construction (a member has no omin).
- UNREACHED on this host, printed by the runner: the EXACT check on a run landmark whose FUNC carries a SIMD rung
  (P4 `why=rung`).
  - Rungs exist only at the x86 targets, which are text-only passes on the Mac. Those passes still run the join and
    the identity gate: c_rung 29, prefix_rung 29-182.
  - Linux executes them (leg below).

## Firewall

- Done by g2_pctx_gen.c in fresh arts.
- `mf_ask`'s class and `mf_pres_ports`' picks must be identical with and without the stated context, and again with
  every `ctx_exact` mark flipped. This is checked as exact equality on all 600 sites of every pass.
- The floor `g.firewall:600` holds on every pass, with 0 FAIL lines.

## Deny row and spec hunks

- Spec hunks (Q-4 = A; Q-3 caller-facing):
  - registry.md §6¶8a: the prose class list gains `pres-ctx` (layer `scalar`, budget `any`), and a new table row.
  - §6¶8b: the floor goes 16 -> 17 (the `--list-axes` memfn floor literal, read by axes_registry_check.sh).
  - tuning.md §2.43¶3c: the row half.
- No cli.md hunk.
- Check results for the deny:
  - test-registry: green.
  - IDENT_MEMFN: gains `pres-ctx` (a REF predating it skips the arm).
  - memfn_arm.py: `(pres-ctx, default|simd)` are ASSERT_ZERO.
  - The cloud axes table has been regenerated.
- The deny restores today's text on every G2 widened site:
  - the deny pass's `twin_eq` is 600/600;
  - `c_deny` is 466 (= asked);
  - the comments-open PC2 text equals the twin's in every branch (masked 57, nterm 25, scanless 56, stretch 11,
    whole 126).
- EFFECT hunks (unit 4, main's): kit-side wording. Once pcrec states a landmark context, `precheck-assign-byte`'s
  "one `memchr` behind the empty test finds it" becomes "one `memchr` behind the empty test, or a memchr loop testing
  the landmark's stated context, finds it". `pres-ctx`'s row then reads "moves the artifact at every site whose
  landmark states a context and renders through a pre-check ASSIGN row with a scalar body". tuning.md §2.43¶3c's
  `pres-ctx` sentence "moves no artifact" becomes the same.

## Plants and mech

The runner's plants are on tests/lib/plants.py, dialect `win`, with a `--plant-check` mode; the plant pass pins it at
10. Each of the ten is the twin of its mech row: S4670 no-bound, S4671 chain-short, S4672 origin-scan, S4673 floor-lo,
S4674 wrong-entry, S4675 deny-ignored, S4676 generic-pc1, S4677 comment-before-decide, S4678 pc-reask, S4679
rung-checked. REACH: `run_g2_pctx.sh --reach` prints REACH-G2PC-MEMBER-PC1 / RUN-PC1 / EVERY-POS / COMMENT-PC1 / DENY
on the clean tip.

The lane measured 26 plants RED by their named detectors on the Mac (`--plants`, before the ids were assigned). The
16 without an id are in "Charter vs committed".

Mech, all 13 rows (`PCREC_BOXLOCK=0 PROCS=4 bash tests/mech/run_sabotage_matrix.sh S4670 .. S4679 S4651 S800 S801`, log
scratch/lc1b/logs/mech.log, at a357c77df): `COMPLETE: 13 rows (unexpected: 0, undetected: 0, unreached: 0, anomalies: 0)`.

| row | detector | result |
|---|---|---|
| S4670 no-bound | g2pres | 14201 fail: DETECTED |
| S4671 chain-short | g2pres | 31840 fail: DETECTED |
| S4672 origin-scan | g2pres | 53724 fail: DETECTED |
| S4673 floor-lo | g2pres | 16984 fail: DETECTED |
| S4674 wrong-entry | g2pres | 125897 fail: DETECTED |
| S4675 deny-ignored | g2pres | 42527 fail: DETECTED |
| S4676 generic-pc1 | g2pres | 1314 fail: DETECTED |
| S4677 comment-before-decide | g2pres | 1711 fail: DETECTED |
| S4678 pc-reask | g2pres | 5997 fail: DETECTED |
| S4679 rung-checked | g2pres | 300 fail: DETECTED (the P4 assertion half; the EXACT half is Linux-only) |
| S4651 (re-anchored) | memfnreach | 1 fail: DETECTED |
| S800 (re-anchored) | memfnarms | 3 fail: DETECTED |
| S801 (re-anchored) | memfnarms | 2 fail: DETECTED |

Reach is ok on every row. The plant pass (`m6read_check_sab_anchors.py`) reports all anchors resolve, 99 runner plants
and 49 twins. Its selftest is re-pinned to 99/49 and passes 74/0. `synall.py` reports 255 rows, 0 failing.

## Gate verdicts

Mac, gcc-16. The battery ran at 48f8ab1af..a357c77df (kit and tests unchanged since); the merge of origin/main
(f742bb66d, docs only) was re-checked with `make strict` and the doc lints.

| gate | verdict |
|---|---|
| make strict | rc 0 (also on the merged tip) |
| test-registry | rc 0 |
| test-codegen | rc 2. Its 37 FAIL lines equal the base's Mac list (scratch/lc1a/logs/base.test-codegen.log: K100's python, empty .text cells) except one line. The base's SABANCHOR line was "printed no population" (red there). Here the SABANCHOR selftest went red: its clean-copy pins were 89/39 and `--plant-check` left work dirs. Both were fixed in ce7c9f817 and the selftest now passes 74/0. |
| test-memfn-d27frame | rc 2. passed 8,519,319, failed 0. The only floors crossed are the base's three Mac SIMD floors (framed_simd_target, simd_bracketed_text, layer_pairs). Base and lane (with `pres-ctx` withheld from the deny draw), seed 1: identical output, the same three crossed. Nothing to re-measure on the Mac; Linux leg 3. |
| test-memfn-arch | red at first: the word "x86" was in S4679's comment. Reworded in a357c77df; rc 0 (32/0). |
| test-memfn-reach, link, stamps, targets, manifest, forms, arms, rows, finder, deleg, guarded, simdfloor, rank | rc 0 |
| test-memfn-d27region | rc 2, a Mac host issue: Mach-O `_` symbols in the libc census. Not in this unit's list. |
| test-plan-lint | rc 0 (merged tip) |
| test-doc-lint | rc 2 on the Mac. The one FAIL is pred_doc_lint.py's planted-fault test: BSD `sed` refuses the GNU `-i` form ("undefined label"). That is a host issue in a file this lane does not touch. |
| run_g2_pres.sh (presence + pctx) | 6,470,242 passed, 0 failed. pctx alone: 846,407/0. Oracle SELFTEST OK. |
| emit_sweep (4 arms) | 0 movers |
| corpus `table=pc` | 0 |
| cloud_population | PASS after the reweight |

G2 failure list: the presence and pctx families have 0 failures. The lane changed no other G2 family's code, so the
other families' Mac reds (SIMD x5, window x2, any, mfind, rows (b)) are the base's list by construction. The quick tier
`make test-memfn-g2` was NOT re-run in full on this lane (about 45 min); its pres/pctx section was. It is Linux leg 1.

## Kit card

- memfn/tests/run_pctx_card.sh (+ g2/g2_pctx_card.c). INFORMATION ONLY.
- Cells: 144 = member/run x w {1,2,4,8} x bits {0, low (a 2^7 cube), high (one member)} x hold {0,25,50,75,90,100} %,
  at landmark spacing 16, over 64 KB subjects.
- Driver loop: find-all.
- Arms: 0 baseline, 1 PC1, 2 PC2 (`no-pres-ctx`), 3 per-call (CALLS calls returning at once).
- Columns: calls1/calls2, reject_rate (the oracle's count mode), dins_hit and dins_check (raw), percall,
  dins_hit_net, breakeven.
- Mac run: all 144 cells' arms agree with the reference loop (PC1 accepted = hits - rejected, PC2 = hits), and the
  calls/reject columns are filled (e.g. member w8 high 90 %: hits 4095, rejected 401, calls 3695 vs 4096).
  instructions:u is UNAVAILABLE on the Mac (no perf), so the numbers are the Linux leg below.

## Linux legs for main

All at the lane tip, on the Linux dev box, in a lane worktree, with `export TMPDIR=$PCREC_TMPDIR/scratch/lc1b`:

1. `make -j12 && make test-memfn-g2`
   - The pctx x86 passes EXECUTE there, reaching the rung EXACT cells and the PREFIX rung.
   - Expected: run_g2_pctx.sh's `d.`/`a.` floors are OWED for x86-64-v3/x86-64 (none are pinned).
   - Re-measure with `bash memfn/tests/run_g2_pctx.sh` and pin the floors in FLOORS (comment: Linux, date).
   - armv8-a becomes text-only there; its `d.`/`a.` floors skip.
   - The FLOORS literals already pinned were measured on the Mac with NO margin. Re-measure them on Linux and
     re-pin them with the house margin (least over runs, less ~10%).
2. `bash memfn/tests/run_pctx_card.sh $PCREC_TMPDIR/scratch/lc1b/card_linux.tsv`
   - This produces the kit card's instructions:u columns (REPS 50, CALLS 1000000).
   - Report it with (b)1's verdict.
3. `make test-memfn-d27frame`
   - Adding the 16th deny option shifts the generator's deny draw, the neonk5 precedent.
   - On the Mac, with `pres-ctx` withheld from the draw, the lane reproduces the base's output byte for byte (seed 1),
     and the lane crosses no floor the base does not (the base's three Mac SIMD floors).
   - On Linux, re-measure any crossed floor and record the cause in floors.tsv's header.
4. `PCREC_BOXLOCK=0 bash tests/mech/run_sabotage_matrix.sh S4670 S4671 S4672 S4673 S4674 S4675 S4676 S4677 S4678
   S4679 S4651 S800 S801` (S4679's EXACT detector half executes only there).
5. `make test-axes` (or the cloud axes kind): the two `pres-ctx` ASSERT_ZERO cells.

## Charter vs committed

- All LC-1b row items are committed:
  - the table and order, `site_rec.pc`, `kit_ctx_chain` and both renders, `run_comment`'s PC1 form;
  - the deny, the firewall control, THE EXACT CHECK, the PC2 identity gate;
  - G2 space (member layout, BODY axis incl. fn-every-pos 56 sites and fn-mfind under the lever);
  - the kit card, F4's four floor comments, checks (a)-(f), the row hunks, the `ask` half;
  - the comments-open render, the RUNG join, the mfind lever state;
  - PCTX PC1, FIXIND-2, r256 F6.
- r256 F6:
  - the twin's run-less guard is in g2_pres_gen.c;
  - the run-less ARM with its floor is the pctx family's member sites with the run ABSENT (`g.member_runabsent:146`
    floored);
  - `widen_run` runs only where `has_run`.
- r255 F4's order check (check_run_comment_order.sh) stays green: test-memfn-reach passes 20/0. LC-1b's own
  comment-before-decide check is the join's COMMENT check (S4677).
- Not committed: 16 measured plants wait for sabotage ids (only S4670-S4679 were allocated). Each went RED by its
  named detector in the lane's `--plants` run (scratch/lc1b/pctxg2/plants1.log; spec table in
  scratch/lc1b/run_g2_pctx.full_plants.sh):
  - bound-member-only, bound-run-only;
  - off-by-one, skip-inner;
  - floor-run, rest-leak;
  - trace-lies, never-pc1;
  - ask-everywhere, rung-by-target;
  - loop-under-deny, comment-pc2;
  - cmt-closed, no-member-sites, no-every-pos;
  - the join's control-on-the-control (`--drop oml` reds the oml0 pass).

  ASK: 16 ids. They re-enter as runner plants, and as mech rows where the design wants them.
- Register row 46 (Q-9): ANSWERED, NOT TAKEN, as ruled. The fifth pass was added to gate.c `reach_print` (check (d)).
  Re-counted cells for main's edit:
  - "where" = the 5 `*_row_contract`s (`pc_row_contract` added at LC-1b);
  - "deletes" = 5 enumerators PLUS the four unwalked declared tables (`wf_atable`, `wf_etable`, `wf_mtable`,
    `wf_spantable`).
  The trigger is kept, and the TAKEN condition is as in the design.
- test-memfn-d27region is red on the Mac (Mach-O `_`-prefixed symbols in the libc census). It is a host issue outside
  this unit's gate list and is unchanged by it.
- The abi rewording (M) is the manager's.

## STATE AT HANDOFF

- Branch `lane/lc1b`. Its tip is the commit that adds this report: the commit after the merge of origin/main
  f742bb66d. Kit/test commits: 2b2a70a8e, fb93b57fd, 48f8ab1af, ce7c9f817, a357c77df. History index: the commit
  before the merge. The oracle is merge 5a0496e74 (lcg2 171c87899).
- Rulings file docs/dev/lanes/lc1b_rulings.md, re-read before this report:
  - R1 (oracle: merge, sets, CLAUDE.md lines, self-test wiring): applied.
  - R2 (merge origin/main before final validation): applied after mech. The merge is docs only (9 files, no code), so
    `make strict` and the doc lints were re-run, and the code gates were not re-run.
OWED: none (the Linux legs are main's, as exact commands in "Linux legs for main").

- No run of mine is live.
- The Mac suite lock is released.
- Scratch is /var/tmp/pcrec-claude/scratch/lc1b/: logs/, the base build, the trace build, the full 26-plant table,
  and card_mac.tsv. Nothing in it is committed.
- No STOP fired.
- OPEN for main:
  - Q-9 / row 46 edit (counts above);
  - the 16 sabotage ids;
  - the EFFECT wording for unit 4;
  - Linux legs 1-5. Leg 1 also settles the G2 failure-list comparison for the families this lane did not run.
